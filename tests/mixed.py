"""Finite local comparison. Run with python3 tests/mixed.py. No latency gate."""
from concurrent.futures import ThreadPoolExecutor
from time import monotonic, sleep

from lab import check, laboratory


BASE, REPLAY, LIVE = 1_048_576, 262_144, 65_536
ROUNDS, PERIOD = 6, 0.1
FRONT = BASE + ROUNDS * REPLAY
END = FRONT + ROUNDS * LIVE
TENANT = "if(number % 2 = 0, 0, 1 + intDiv(number % 32, 2))"
AMOUNT = "1 + intDiv(number, 32) % 1000"


def insert(start, size):
    return (f"INSERT INTO mixed SELECT number, {TENANT}, {AMOUNT} "
            f"FROM numbers({start}, {size})")


def certify(db, end):
    # UInt64 keys in [0, end), all distinct, no missing rows or incorrect fields.
    actual = db.sql(f"""SELECT count(), uniqExact(number),
        countIf(number >= {end} OR tenant != {TENANT} OR cents != {AMOUNT})
        FROM mixed""")
    check(actual, f"{end}\t{end}\t0")


def report(tenant, end):
    # In each 32-row group tenant 0 owns 16 rows and tenant 1 owns one.
    lo = end - 262_144
    scale = 16 if tenant == 0 else 1
    groups = range(lo // 32, end // 32)
    total = sum(1 + i % 1000 for i in groups) * scale
    query = (f"SELECT count(), sum(cents) FROM mixed WHERE tenant = {tenant} "
             f"AND number >= {lo} AND number < {end}")
    return query, f"{len(groups) * scale}\t{total}"


def run(db, mode):
    db.sql("""CREATE TABLE mixed (number UInt64, tenant UInt8, cents UInt16)
              ENGINE = MergeTree ORDER BY (tenant, number)""")
    db.sql(insert(0, BASE))
    certify(db, BASE)
    reports = {"large": report(0, BASE), "small": report(1, BASE)}
    for sql, expected in reports.values():
        check(db.sql(sql), expected)

    def lane(role):
        samples = []
        for i in range(ROUNDS):
            if role == "replay":
                sql, expected = insert(BASE + i * REPLAY, REPLAY), ""
            elif role == "live":
                sql, expected = insert(FRONT + i * LIVE, LIVE), ""
            else:
                sql, expected = reports[role]
            tag = f"mix/{mode}/{role}/{i}"
            # One request in flight per lane. Record lateness against fixed arrivals.
            due = monotonic() if role == "replay" else start + i * PERIOD
            sleep(max(0, due - monotonic()))
            sent = monotonic()
            check(db.sql(f"{sql} SETTINGS log_comment = '{tag}'"), expected)
            samples.append((tag, (sent - due) * 1000, (monotonic() - sent) * 1000))
        return samples

    with ThreadPoolExecutor(max_workers=4) as pool:
        start = monotonic()
        foreground = [pool.submit(lane, role) for role in (*reports, "live")]
        replay = pool.submit(lane, "replay") if mode == "bounded" else None
        samples = [sample for job in foreground for sample in job.result()]
        foreground_ms = (monotonic() - start) * 1000
        samples += replay.result() if replay else lane("replay")
        elapsed_ms = (monotonic() - start) * 1000

    certify(db, END)
    for tenant in (0, 1):
        sql, expected = report(tenant, END)
        check(db.sql(sql), expected)
    db.sql("SYSTEM FLUSH LOGS")
    rows = db.rows(f"""SELECT log_comment AS tag,
        toUnixTimestamp64Micro(query_start_time_microseconds) AS us,
        query_duration_ms AS ms FROM system.query_log
        WHERE type = 'QueryFinish' AND is_initial_query = 1
          AND startsWith(log_comment, 'mix/{mode}/')""")
    check(sorted(row["tag"] for row in rows), sorted(s[0] for s in samples))
    spans = {r["tag"]: (int(r["us"]), int(r["ms"])) for r in rows}
    replay_spans = [v for k, v in spans.items() if "/replay/" in k]
    print(f"{mode} prefix=[0,{BASE}) final=[0,{END}) foreground_ms={foreground_ms:.1f} "
          f"all_lanes_ms={elapsed_ms:.1f}")
    print("tag schedule_lag_ms client_ms server_ms estimated_replay_overlap")
    for tag, lag, wall in samples:
        t, ms = spans[tag]
        # Millisecond durations can hide very short overlaps.
        overlap = any(max(t, a) < min(t + ms * 1000, a + b * 1000)
                      for a, b in replay_spans)
        print(tag, f"{lag:.1f} {wall:.1f}", ms, "-" if "/replay/" in tag else overlap)
    db.sql("DROP TABLE mixed SYNC")


if __name__ == "__main__":
    with laboratory() as server:
        for variant in ("deferred", "bounded"):
            run(server, variant)
