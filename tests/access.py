"""Compare existing order, minmax and full projections on the same logical rows."""
from lab import check, laboratory


N = 524288
FIRST = 262267
EXPECTED = [(k, (2654435761 * k + 1013904223) % 2**32) for k in range(FIRST, FIRST + 8)]


def create(db, table, order):
    # XOR stays within a 1024-row block. The odd multiplier permutes all N keys.
    db.sql(f"""
        CREATE TABLE {table} (k UInt32, clustered UInt32, shuffled UInt32, metric UInt32)
        ENGINE = MergeTree ORDER BY {order}
        SETTINGS index_granularity = 8192, index_granularity_bytes = 0;
        INSERT INTO {table}
        SELECT number, bitXor(number, 1023), number * 40503 % {N},
               toUInt32(number * 2654435761 + 1013904223)
        FROM numbers({N});
    """)


def probe(db, table, stage):
    tag = f"access.{table}.{stage}"
    sql = f"SELECT k, metric FROM {table} WHERE k >= {FIRST} AND k < {FIRST + len(EXPECTED)}"
    print(tag, sql)
    plan = db.sql(f"EXPLAIN indexes = 1, projections = 1 {sql}")
    print(plan)
    if stage == "built" and table.endswith("_index"):
        check("Name: mm" in plan, True)
    result = db.rows(f"{sql} SETTINGS log_comment = '{tag}'")
    print("answer", check(sorted((r["k"], r["metric"]) for r in result), EXPECTED))
    part, = db.rows(f"""
        SELECT name, rows, bytes_on_disk, secondary_indices_compressed_bytes,
               secondary_indices_marks_bytes, projections
        FROM system.parts WHERE active AND database = currentDatabase() AND table = '{table}'
    """)
    check(int(part["rows"]), N)
    print("active part", part)
    return part


def exercise(db, order, kind, definition):
    table = f"{order}_{kind.lower()}"
    create(db, table, order)
    base = probe(db, table, "base")
    db.sql(f"ALTER TABLE {table} ADD {kind} {definition}")
    check(probe(db, table, "added"), base)
    name = definition.split()[0]
    db.sql(f"ALTER TABLE {table} MATERIALIZE {kind} {name} SETTINGS mutations_sync = 1")
    built = probe(db, table, "built")
    print("active part bytes delta", int(built["bytes_on_disk"]) - int(base["bytes_on_disk"]))
    if kind == "INDEX":
        check(int(built["secondary_indices_compressed_bytes"]) > 0, True)
    else:
        p, = db.rows(f"""
            SELECT name, rows, bytes_on_disk, parent_name, parent_bytes_on_disk
            FROM system.projection_parts
            WHERE active AND database = currentDatabase() AND table = '{table}'
        """)
        print("active projection", p)
        check((p["name"], int(p["rows"]), p["parent_name"]), (name, N, built["name"]))


def validate(db):
    db.sql("SYSTEM FLUSH LOGS")
    mutations = db.rows("""
        SELECT table, command, parts_to_do, is_done, latest_fail_reason
        FROM system.mutations WHERE database = currentDatabase() ORDER BY table
    """)
    print("mutations", mutations)
    check(len(mutations), 4)
    for row in mutations:
        check((int(row["parts_to_do"]), int(row["is_done"])), (0, 1))
    logs = db.rows("""
        SELECT log_comment, read_rows, read_bytes, ProfileEvents['SelectedMarks'] AS marks,
               projections
        FROM system.query_log WHERE type = 'QueryFinish' AND is_initial_query
            AND startsWith(log_comment, 'access.') ORDER BY log_comment
    """)
    for row in logs:
        print("query_log", row)
    check(len(logs), 13)
    for row in logs:
        _, table, stage = row["log_comment"].split(".")
        projection = table.endswith("_projection") and stage == "built"
        check(row["projections"], [f"default.{table}.by_k"] if projection else [])
        pruned = table == "keyed" or projection or (table == "clustered_index" and stage == "built")
        rows, marks = int(row["read_rows"]), int(row["marks"])
        check((rows, marks), (8192, 1) if pruned else (N, N // 8192))


if __name__ == "__main__":
    with laboratory() as db:
        create(db, "keyed", "k")
        probe(db, "keyed", "base")
        for order in ["clustered", "shuffled"]:
            exercise(db, order, "INDEX", "mm k TYPE minmax GRANULARITY 1")
            exercise(db, order, "PROJECTION", "by_k (SELECT * ORDER BY k)")
        validate(db)
        print("PASS")
