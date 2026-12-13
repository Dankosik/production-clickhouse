"""Reproduce counterexamples on frozen and moving data."""
import re

from lab import ROOT, check, laboratory


def version_boundary(db):
    print("Setting availability on the test build")
    for setting in ["enable_shared_storage_snapshot_in_query",
                    "materialized_views_populate_atomically"]:
        value = db.sql(f"SELECT value FROM system.settings WHERE name='{setting}'")
        print(setting, value or "not in system.settings")
    rejected(db, "BEGIN TRANSACTION; ROLLBACK", r"NOT_IMPLEMENTED|Transactions are not supported")


def rejected(db, sql, pattern="violat"):
    try:
        db.sql(sql)
    except RuntimeError as err:
        if not re.search(pattern, str(err), re.I):
            raise
        print("expected rejection", next((x[:240] for x in str(err).splitlines()
                                         if "Code:" in x), pattern))
    else:
        raise AssertionError("unexpected success " + sql)


def publication(db):
    db.sql((ROOT / "skills/clickhouse-query/references/orders.sql").read_text())
    db.sql("""INSERT INTO deliveries VALUES
              (1,'A',1,'2026-03-01 03:00:00',100,0),
              (2,'B',1,'2026-03-01 04:00:00',40,0)""")
    # Each call uses a separate client. One SELECT completes before the next write.
    before = db.sql("SELECT * FROM conflicts")
    check(before, "")
    total = db.sql("SELECT total FROM daily")
    check(total, "140")
    db.sql("INSERT INTO deliveries VALUES (3,'A',2,'2026-03-01 03:00:00',70,0)")
    changed = db.sql("SELECT total FROM daily")
    check(changed, "110")
    db.sql("INSERT INTO deliveries VALUES (4,'B',1,'2026-03-01 04:00:00',41,0)")
    conflict = db.sql("SELECT * FROM conflicts")
    check(conflict, "B\t1")
    guarded = db.sql("""SELECT id, rev FROM deliveries WHERE pos<=2
                        GROUP BY id, rev HAVING uniqExact(tuple(booked_at,cents,removed))>1""")
    frozen = db.sql("""SELECT sum(image.1) FROM (
                       SELECT id, argMax(tuple(cents,removed),rev) AS image FROM deliveries
                       WHERE pos<=2 GROUP BY id) WHERE image.2=0""")
    check((guarded, frozen), ("", "140"))
    print("separate reads", total, changed, "later conflict", repr(conflict),
          "frozen prefix through 2", frozen, "conflicts", repr(guarded))


def export(db):
    db.sql("""CREATE TABLE items (pos UInt64, id UInt64) ENGINE=MergeTree ORDER BY id;
              INSERT INTO items VALUES (1,10),(2,20),(3,30),(4,40)""")
    first = db.sql("SELECT id FROM items ORDER BY id LIMIT 2").splitlines()
    db.sql("INSERT INTO items VALUES (5,15),(6,25)")
    offset = db.sql("SELECT id FROM items ORDER BY id LIMIT 2 OFFSET 2").splitlines()
    seek = db.sql("SELECT id FROM items WHERE id>20 ORDER BY id LIMIT 2").splitlines()
    fixed = db.sql("SELECT id FROM items WHERE pos<=4 AND id>20 ORDER BY id LIMIT 2").splitlines()
    check((first, offset, seek, fixed),
          (["10","20"], ["20","25"], ["25","30"], ["30","40"]))
    print("first page", first, "next with OFFSET", offset, "seek only", seek,
          "seek and immutable cut", fixed)


def query_cache(db):
    db.sql("""CREATE TABLE revenue (cents Int64) ENGINE=MergeTree ORDER BY tuple();
              INSERT INTO revenue VALUES (140)""")
    query = "SELECT sum(cents) FROM revenue"
    cached = query + " SETTINGS use_query_cache=1, query_cache_ttl=300"
    first = db.sql(cached)
    db.sql("INSERT INTO revenue VALUES (-30)")
    hit = db.sql(cached)
    fresh = db.sql(query + " SETTINGS use_query_cache=0")
    print("query cache before", first, "after correction", hit, "bypass", fresh)
    check([first, hit, fresh], ["140","140","110"])


def constraints(db):
    db.sql("""CREATE TABLE measurements (id UInt32, units Int32)
              ENGINE=MergeTree PRIMARY KEY id ORDER BY id;
              INSERT INTO measurements VALUES (1,-5);
              ALTER TABLE measurements ADD CONSTRAINT positive CHECK units>0;
              INSERT INTO measurements VALUES (1,7)""")
    rejected(db, "INSERT INTO measurements VALUES (2,-6)")
    rows = db.sql("SELECT id,units FROM measurements ORDER BY id,units")
    check(rows, "1\t-5\n1\t7")
    print("CHECK retained old negative and duplicate primary key",repr(rows))
    db.sql("""CREATE TABLE claims (x Int32, CONSTRAINT positive ASSUME x>0)
              ENGINE=MergeTree ORDER BY tuple();
              INSERT INTO claims VALUES (-1)""")
    print("ASSUME accepted", check(db.sql("SELECT x FROM claims"), "-1"))
    rejected(db, """INSERT INTO measurements VALUES (3,10);
                    INSERT INTO measurements VALUES (4,-1)""")
    print("first statement survived the second statement's failure",
          check(db.sql("SELECT id FROM measurements WHERE id IN (3,4)"), "3"))


def obligations(db):
    # This models a manifest of known inputs. It does not run Kafka.
    db.sql("""CREATE TABLE expected (lane UInt8, pos UInt64) ENGINE=Memory;
              CREATE TABLE applied AS expected ENGINE=Memory;
              INSERT INTO expected VALUES (0,10),(0,12),(0,16),(1,3);
              INSERT INTO applied VALUES (0,10),(0,16),(1,3)""")
    maxima = db.sql("SELECT lane,max(pos) FROM applied GROUP BY lane ORDER BY lane")
    check(maxima, db.sql("SELECT lane,max(pos) FROM expected GROUP BY lane ORDER BY lane"))
    absent = db.sql("SELECT lane,pos FROM expected LEFT ANTI JOIN applied USING(lane,pos)")
    print("same maximum per lane", repr(maxima), "missing obligation", repr(check(absent, "0\t12")))
    db.sql("""CREATE TABLE runs (d Date, attempt UInt8) ENGINE=Memory;
              INSERT INTO runs VALUES ('2026-03-01',1),('2026-03-03',1),('2026-03-03',2)""")
    latest = db.sql("SELECT max(d),count() FROM runs")
    missing = db.sql("""SELECT d FROM
                        (SELECT addDays(toDate('2026-03-01'),number) AS d FROM numbers(3)) AS calendar
                        LEFT ANTI JOIN runs USING(d)""")
    print("latest and count of run outputs", repr(check(latest, "2026-03-03\t3")),
          "missing period", check(missing, "2026-03-02"))


def expressions(db):
    parsed = db.sql("""SELECT countIf(toUInt32OrZero(raw)=0),
                      countIf(toUInt32OrNull(raw)=0),countIf(isNull(toUInt32OrNull(raw)))
                      FROM (SELECT arrayJoin(['0','bad','7']) AS raw)""")
    print("zeros under OrZero, true zeros, invalid rows",repr(check(parsed, "2\t1\t1")))
    narrow = db.sql("SELECT toUInt8OrNull('256'), accurateCastOrNull(toUInt16(256),'UInt8')")
    print("narrow integer conversion vs checked", repr(check(narrow, "\\N\t\\N")))
    db.sql("""CREATE TABLE contact (x Nullable(Int32), CONSTRAINT positive CHECK x>0)
              ENGINE=MergeTree ORDER BY tuple()""")
    rejected(db, "INSERT INTO contact VALUES (NULL)")
    kinds = db.sql("""SELECT JSONHas(j,'v'),toString(JSONType(j,'v')),JSONExtractInt(j,'v')
                   FROM (SELECT arrayJoin(['{}','{"v":null}','{"v":0}']) AS j)
                   ORDER BY 1,2""")
    print("JSON absence, null and zero", repr(kinds))
    check(sorted(kinds.splitlines()), ["0\tNull\t0", "1\tInt64\t0", "1\tNull\t0"])
    db.sql("CREATE FUNCTION cents_v1 AS (raw) -> accurateCastOrNull(raw, 'Int64')")
    check(db.sql("SELECT cents_v1('bad'), cents_v1('0')"), "\\N\t0")


def view_failure(db):
    db.sql("""CREATE TABLE postings (pos UInt64, cents Int64) ENGINE=MergeTree ORDER BY pos;
              CREATE TABLE positives (pos UInt64, cents Int64, CONSTRAINT valid CHECK cents>=0)
              ENGINE=MergeTree ORDER BY pos;
              CREATE MATERIALIZED VIEW submit TO positives AS SELECT * FROM postings;
              INSERT INTO postings VALUES (1,100)""")
    rejected(db, "INSERT INTO postings SETTINGS materialized_views_ignore_errors=0 VALUES (2,-30)")
    result = db.sql("""SELECT (SELECT sum(cents) FROM postings),
                       (SELECT sum(cents) FROM positives)""")
    print("source vs target after error", repr(check(result, "70\t100")))
    check(db.sql("SELECT pos FROM postings LEFT ANTI JOIN positives USING(pos)"), "2")
    db.sql("""ALTER TABLE positives DROP CONSTRAINT valid;
              INSERT INTO positives SELECT * FROM postings WHERE pos=2;
              INSERT INTO postings VALUES (3,-10)""")
    check(db.sql("SELECT * FROM positives ORDER BY pos"), "1\t100\n2\t-30\n3\t-10")
    print("target repaired under paused writes and next insert checked")


def replay(db):
    db.sql("""CREATE TABLE history (pos UInt64, schema_v UInt8, raw Int64)
              ENGINE=MergeTree ORDER BY pos;
              INSERT INTO history VALUES (1,1,7),(2,2,700)""")
    db.sql("INSERT INTO history VALUES (3,3,7)")
    # Validate the entire certified input. Filtering out v3 would publish a partial sum.
    sql = """SELECT countIf(schema_v NOT IN (1,2)) AS unsupported,
                    if(unsupported=0, sum(if(schema_v=1,raw*100,raw)), NULL) AS total
             FROM history WHERE pos<={cut}"""
    check(db.sql("SELECT sum(raw) FROM history WHERE pos<=2"), "707")
    for cut, expected in [(2, "0\t1400"), (3, "1\t\\N")]:
        print("cut", cut, "unsupported and total", repr(check(db.sql(sql.format(cut=cut)), expected)))
    db.sql("""CREATE TABLE rollups (policy UInt8, total AggregateFunction(sum,Int64))
              ENGINE=AggregatingMergeTree ORDER BY policy;
              INSERT INTO rollups SELECT 1,sumState(toInt64(140));
              INSERT INTO rollups SELECT 2,sumState(toInt64(110))""")
    check(db.sql("SELECT sumMerge(total) FROM rollups"), "250")
    check(db.sql("SELECT sumMerge(total) FROM rollups WHERE policy=2"), "110")
    print("compatible states, incompatible meanings", 250, "vs", 110)


if __name__ == "__main__":
    with laboratory() as server:
        for probe in (version_boundary, publication, export, query_cache, constraints,
                      obligations, expressions, view_failure, replay):
            probe(server)
