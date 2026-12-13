"""Check business answers and plausible wrong answers on the same inputs."""
from collections import Counter, defaultdict
from multiprocessing import get_context

from lab import ROOT, check, laboratory

used = set()


def example(owner, name):
    path = ROOT / "skills" / ("clickhouse-" + owner) / "references" / (name + ".sql")
    used.add(path)
    return path.read_text()


A = "'2026-02-28 21:15:00.001'"
B = "'2026-03-01 10:00:00.000'"
EVENTS = [f"(1,'A',1,{A},100,0)", f"(2,'B',1,{B},40,0)", f"(3,'A',1,{A},100,0)",
          f"(4,'A',2,{A},70,0)", f"(5,'A',1,{A},100,0)"]


def report(db, original=False):
    # No concurrent writers in this fixture. On a stream pin one certified cut.
    if db.sql("SELECT * FROM conflicts LIMIT 1"):
        return "conflicting images"
    if original and db.sql("SELECT * FROM missing_creations LIMIT 1"):
        return "missing creation"
    return db.sql("SELECT * FROM booked" if original else "SELECT * FROM daily")


def revenue(db):
    db.sql(example("query", "orders"))
    for split in (False, True):
        for i, batch in enumerate([EVENTS[:2], *[[e] for e in EVENTS[2:]]]):
            for group in ([[x] for x in batch] if split else [batch]):
                db.sql("INSERT INTO deliveries VALUES " + ",".join(group))
            expected = (140, 140, 110, 110)[i]
            check(report(db), f"2026-03-01\t{expected}")
            check(report(db, original=True), "2026-03-01\t140")
            wrong = db.sql("SELECT sum(total) FROM contributions")
            check(wrong, ("140", "240", "310", "410")[i])
            parts = db.sql("""SELECT count() FROM system.parts WHERE active
                              AND database='default' AND table='deliveries'""")
            check(int(parts), i + 1 + int(split))
            print("active parts", parts, "latest", expected, "initial", 140, "additive", wrong)
        db.sql("TRUNCATE TABLE deliveries; TRUNCATE TABLE contributions")
    for indices in [(0,1,2,3,4), (3,1,0,4,2)]:
        db.sql("INSERT INTO deliveries VALUES " + ",".join(EVENTS[i] for i in indices))
        check(db.sql("SELECT total FROM daily"), "110")
        check(db.sql("SELECT total FROM booked"), "140")
        db.sql("TRUNCATE TABLE deliveries")
    db.sql("INSERT INTO deliveries VALUES " + ",".join([EVENTS[3], EVENTS[1]]))
    check(db.sql("SELECT total FROM booked"), "40")
    check(report(db), "2026-03-01\t110")
    print("withheld incomplete 40", check(report(db, original=True), "missing creation"))
    db.sql(f"INSERT INTO deliveries VALUES (8,'A',2,{A},71,0)")
    check(report(db), "conflicting images")
    check(report(db, original=True), "conflicting images")
    print("conflicting winning revision blocks both reports")
    db.sql("TRUNCATE TABLE deliveries")
    db.sql("INSERT INTO deliveries VALUES " + ",".join(EVENTS))
    db.sql(f"INSERT INTO deliveries VALUES (6,'A',3,{A},0,1),(7,'A',2,{A},70,0)")
    check(db.sql("SELECT total FROM daily"), "40")
    check(db.sql("SELECT total FROM booked"), "140")
    db.sql(f"INSERT INTO deliveries VALUES (8,'A',2,{A},71,0)")
    check(db.sql("SELECT * FROM conflicts"), "A\t2")
    print("one block, reordered, cancellation, stale image and conflicting revision detected")


def chunk(db, batch):
    body = example("change", "restart").split("-- CHUNK")[1]
    db.sql(body.format(lo=2*batch+1, hi=2*batch+2, batch=batch))


def reconcile(db):
    source = db.sql("SELECT * FROM ledger").splitlines()
    shadow = db.sql("SELECT * FROM shadow").splitlines()
    check(Counter(shadow), Counter(source))
    totals = defaultdict(int)
    for row in source:
        _, day, account, cents = row.split("\t")
        totals[day, account] += int(cents)
    expected = sorted(f"{d}\t{k}\t{v}" for (d,k), v in totals.items())
    check(sorted(db.sql("SELECT * FROM report_v2").splitlines()), expected)
    print("reconciled", len(source), expected)
    return expected


def publish_and_wait(db, pipe):
    chunk(db, 0)
    pipe.send("published")
    pipe.recv()


def migration(db):
    db.sql(example("change", "restart").split("-- CHUNK")[0])
    # Stop an actual worker after publication, before persisting its checkpoint.
    context = get_context("spawn")
    parent, child = context.Pipe()
    worker = context.Process(target=publish_and_wait, args=(db, child))
    worker.start()
    child.close()
    try:
        check(parent.poll(45), True)
        check(parent.recv(), "published")
    finally:
        worker.kill()
        worker.join()
        parent.close()
    check(worker.exitcode < 0, True)
    check(db.sql("SELECT count() FROM shadow"), "2")
    db.sql("INSERT INTO ledger VALUES (5,'2026-03-01','A',7)")
    # A lost checkpoint makes us repeat the first closed chunk.
    chunk(db, 0)
    db.sql("INSERT INTO ledger VALUES (6,'2026-03-03','B',11)")
    lost = db.sql("SELECT pos FROM ledger WHERE pos>4 AND day <= '2026-03-02'")
    print("event-day fence would miss", check(lost, "5"))
    chunk(db, 1)
    expected = reconcile(db)
    corrupt = db.sql("""SELECT * FROM shadow WHERE pos != 2
                        UNION ALL SELECT * FROM shadow WHERE pos=1""").splitlines()
    check(len(corrupt), 6)
    check(sum(int(r.split()[-1]) for r in corrupt), 112)
    check(db.sql("SELECT sum(cents) FROM ledger"), "112")
    delta = Counter(corrupt)
    delta.subtract(db.sql("SELECT * FROM ledger").splitlines())
    check(sorted((int(r.split()[0]), n) for r,n in delta.items() if n), [(1,1),(2,-1)])
    print("same count and total 112, extra pos=1 and missing pos=2")
    db.sql("CREATE OR REPLACE VIEW reader AS SELECT * FROM report_v2")
    check(sorted(db.sql("SELECT * FROM reader").splitlines()), expected)
    db.sql("INSERT INTO ledger VALUES (7,'2026-03-01','B',3)")
    expected = reconcile(db)
    check(sorted(db.sql("SELECT * FROM reader").splitlines()), expected)
    db.sql("CREATE OR REPLACE VIEW reader AS SELECT * FROM report_v1")
    check(sorted(db.sql("SELECT * FROM reader").splitlines()), expected)
    print("reader switch, live insert and switch back verified")


def trace_request(db):
    # Execute the parameterized diagnostic in the installed reference.
    page = ROOT / "skills/clickhouse-performance/references/diagnosis.md"
    query = page.read_text().split("```sql\n")[1].split("```")[0]
    db.sql("""SELECT count() FROM deliveries SETTINGS log_comment='report-sample';
              SYSTEM FLUSH LOGS""")
    request = db.sql("""SELECT initial_query_id FROM system.query_log
                       WHERE type='QueryFinish' AND log_comment='report-sample'
                       AND is_initial_query""")
    check(len(request.splitlines()), 1)
    record = db.sql(f"SET param_request='{request}';\n" + query).split("\t")
    check(record[1:5], ["QueryFinish", request, request, "1"])
    print("diagnostic matched initial query", record[1], "read rows", record[6])


def probes(db):
    for owner, name, expected in [
        ("model", "versions", ["170", "70", "170", "70", "170"]),
        ("ingest", "retry", ["2", "4", "8\t3", "1"]),
        ("views", "refresh", ["20\t20\t20", "20\t30\t20", "20\t45\t45"]),
        ("views", "coverage", ["west", "0", "west"]),
        ("query", "grain", ["3\t60\t2", "2\t20", "3\t60", "0\t\\N",
                            "1\t50\t10", "2\t50\t50", "4\t50", "3\t30", "5\t\\N"]),
    ]:
        observed = db.sql(example(owner, name)).splitlines()
        print(owner, name, observed)
        check(observed, expected)
    print(db.sql((ROOT / "tests/distributions.sql").read_text()))


if __name__ == "__main__":
    with laboratory() as server:
        probes(server)
        revenue(server)
        trace_request(server)
        migration(server)
    check(used, set((ROOT / "skills").rglob("*.sql")))
