"""A matched synthetic workload. Keep stdout as the experimental record."""
import json
from statistics import median

from lab import laboratory, check

LAYOUT = {"chronological": "ts, tenant, event_id", "by_tenant": "tenant, ts, event_id"}
PATHS = {"cold": "tenant=39 AND ts>=1987200", "hot": "tenant=0 AND ts>=1987200",
         "global": "ts>=2592000-3600"}


def emit(label, rows):
    print(label, json.dumps(rows, sort_keys=True), flush=True)


def storage(db, phase):
    parts = db.rows("""SELECT table, count() AS parts, sum(rows) AS n,
        sum(bytes_on_disk) AS disk, sum(data_compressed_bytes) AS compressed
        FROM system.parts WHERE active AND database='default'
        AND table IN ('chronological','by_tenant') GROUP BY table ORDER BY table""")
    emit(phase, parts)
    check([(int(p["parts"]), int(p["n"])) for p in parts],
          [(8 if phase == "before" else 1, 4800000)] * 2)


def load(db):
    for table, key in LAYOUT.items():
        db.sql(f"""CREATE TABLE {table} (event_id UInt64, ts UInt32, tenant UInt32,
                   cents Int64, region LowCardinality(String)) ENGINE=MergeTree
                   ORDER BY ({key}) SETTINGS index_granularity=8192;
                   SYSTEM STOP MERGES {table}""")
    for batch in range(8):
        for table in list(LAYOUT)[::1 if batch % 2 == 0 else -1]:
            db.sql(f"""INSERT INTO {table}
                SELECT number, intDiv(number * 2592000,4800000),
                       if(cityHash64(number)%10<3,0,1+cityHash64(number+11)%400),
                       1+cityHash64(number+7)%100000, concat('zone',toString(number%13))
                FROM numbers({batch * 600000},600000)
                SETTINGS log_comment='load/{table}/{batch}', max_block_size=600000,
                         min_insert_block_size_rows=600000""")
    storage(db, "before")
    for table in LAYOUT:
        db.sql(f"SYSTEM START MERGES {table}")
        emit("inflight/" + table, db.rows(f"""SELECT elapsed, progress, num_parts,
            memory_usage FROM system.merges WHERE database='default' AND table='{table}'"""))
        db.sql(f"OPTIMIZE TABLE {table} FINAL")
    storage(db, "after")
    db.sql("SYSTEM FLUSH LOGS")
    events = db.rows("""SELECT table, event_type, count() AS events,
            sum(duration_ms) AS ms, sum(read_bytes) AS read_bytes,
            sum(size_in_bytes) AS output_bytes, max(peak_memory_usage) AS peak
        FROM system.part_log WHERE database='default' AND table IN ('chronological','by_tenant')
        AND event_type IN ('NewPart','MergeParts') AND error=0
        GROUP BY table, event_type ORDER BY table, event_type""")
    emit("parts", events)
    check({(r["table"], r["event_type"]) for r in events},
          {(t, kind) for t in LAYOUT for kind in ("NewPart", "MergeParts")})


def report(table, predicate):
    return f"""SELECT region,count() AS n,sum(cents) AS total FROM {table}
               WHERE {predicate} GROUP BY region ORDER BY region"""


def run(db):
    load(db)
    results = {}
    for path, predicate in PATHS.items():
        for table in LAYOUT:
            sql = report(table, predicate)
            print(path, table, db.sql("EXPLAIN indexes=1 " + sql), flush=True)
            result = db.sql(sql)
            check(result, results.setdefault(path, result))
            check(len(result.splitlines()), 13)
            emit("answer/" + path, result)
        for i in range(10):
            for table in list(LAYOUT)[::1 if i % 2 == 0 else -1]:
                sql = report(table, predicate) + f" SETTINGS log_comment='read/{path}/{table}/{i}'"
                check(db.sql(sql), results[path])
    db.sql("SYSTEM FLUSH LOGS")
    records = db.rows("""SELECT log_comment,query_duration_ms,read_rows,read_bytes,
                         written_rows,written_bytes,memory_usage,
                         ProfileEvents['SelectedMarks'] AS marks,
                         ProfileEvents['UserTimeMicroseconds'] AS user_us
                  FROM system.query_log WHERE type='QueryFinish' AND is_initial_query
                  AND (startsWith(log_comment,'read/') OR startsWith(log_comment,'load/'))
                  ORDER BY log_comment""")
    emit("observations", records)
    for prefix, n in [("load", 8)] + [("read/" + p, 10) for p in PATHS]:
        for table in LAYOUT:
            name = prefix + "/" + table
            group = [r for r in records if r["log_comment"].startswith(name + "/")]
            check(sorted(r["log_comment"] for r in group),
                  sorted(name + "/" + str(i) for i in range(n)))
            times = [int(r["query_duration_ms"]) for r in group]
            emit("range_ms/" + name, [min(times), max(times)])
            emit("median/" + name, {k: median(int(r[k]) for r in group)
                                    for k in group[0] if k != "log_comment"})


if __name__ == "__main__":
    with laboratory() as server:
        run(server)
