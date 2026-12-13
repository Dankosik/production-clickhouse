"""One Kafka broker and one ClickHouse server sharing a private loopback."""
import time

from lab import check, docker, laboratory

KAFKA = "apache/kafka@sha256:5cc2a2fd93fa2687b44015eee04fb2c3edd9e526bd64bf8bec5ff1e268772e0e"
MESSAGES = ['{"id":1,"cents":100}', '{"id":2,"cents":40}', '{"id":"bad","cents":9}',
            '{"id":1,"cents":100}', '{"id":3,"cents":-30}']


def seed(cid):
    tools = "/opt/kafka/bin/"
    endpoint = ["--bootstrap-server", "localhost:9092"]
    for attempt in range(10):
        try:
            docker("exec", cid, tools + "kafka-topics.sh", *endpoint, "--create",
                   "--if-not-exists", "--topic", "receipts", "--partitions", "1",
                   "--replication-factor", "1")
            break
        except RuntimeError:
            if attempt == 9:
                raise
            time.sleep(2)
    docker("exec", "-i", cid, tools + "kafka-console-producer.sh", *endpoint,
           "--topic", "receipts", stdin="\n".join(MESSAGES) + "\n")
    print("producer sent 5 records on one partition")
    value = docker("exec", cid, tools + "kafka-console-consumer.sh", *endpoint,
                   "--topic", "receipts", "--partition", "0", "--offset", "2",
                   "--max-messages", "1", "--timeout-ms", "12000")
    print("Kafka partition 0 offset 2", check(value, MESSAGES[2]))


def capture(db, name, mode):
    db.sql(f"""CREATE TABLE pipe_{name}(id UInt64, cents Int64)
               ENGINE=Kafka SETTINGS kafka_broker_list='127.0.0.1:9092',
               kafka_topic_list='receipts',kafka_group_name='reader_{name}',
               kafka_format='JSONEachRow',kafka_handle_error_mode='{mode}',
               kafka_flush_interval_ms=500;
               CREATE TABLE seen_{name} (part UInt64, pos UInt64, id UInt64, cents Int64, bad UInt8)
               ENGINE=MergeTree ORDER BY (part,pos);
               CREATE MATERIALIZED VIEW collect_{name} TO seen_{name} AS
               SELECT _partition AS part,_offset AS pos,id,cents,
                      {"notEmpty(_error)" if mode == "stream" else "toUInt8(0)"} AS bad
               FROM pipe_{name}""")
    for attempt in range(45):
        if db.sql(f"SELECT countIf(pos=4) FROM seen_{name}") != "0":
            break
        time.sleep(1)
    result = db.sql(f"SELECT part,pos,bad FROM seen_{name} ORDER BY pos")
    print(name, "partition, offset, rejected", repr(result))
    return result


def run(db, cid):
    seed(cid)
    stream = capture(db, "primary", "stream")
    check(stream, "0\t0\t0\n0\t1\t0\n0\t2\t1\n0\t3\t0\n0\t4\t0")
    totals = db.sql("""SELECT sum(cents),sumIf(cents,pos<2) FROM seen_primary WHERE bad=0""")
    print("sum of accepted deliveries vs closed prefix", repr(check(totals, "210\t140")))
    check(db.sql("""SELECT id FROM seen_primary WHERE bad=0 GROUP BY id
                    HAVING uniqExact(cents)>1"""), "")
    # Here id is a unique posting, including a signed adjustment.
    dedup = db.sql("SELECT sum(cents) FROM (SELECT DISTINCT id,cents FROM seen_primary WHERE bad=0)")
    print("known posting sum", check(dedup, "110"), "incomplete until position 2 is resolved")
    dlq = capture(db, "audit", "dead_letter_queue")
    check(dlq, "0\t0\t0\n0\t1\t0\n0\t3\t0\n0\t4\t0")
    db.sql("SYSTEM FLUSH LOGS")
    logged = db.sql("""SELECT kafka_partition,kafka_offset,raw_message FROM system.dead_letter_queue
                       WHERE table='pipe_audit'""")
    part, offset, raw = logged.split("\t")
    check((part, raw), ("0", MESSAGES[2]))
    print("DLQ partition and offset", part, offset, "expected 0 2", "match", offset == "2")
    if offset != "2":
        print("Withhold replay by logged offset. Use the verified broker record.")


if __name__ == "__main__":
    config = """<clickhouse><dead_letter_queue>
        <database>system</database><table>dead_letter_queue</table>
        <partition_by>toYYYYMM(event_date)</partition_by>
        <flush_interval_milliseconds>500</flush_interval_milliseconds>
        </dead_letter_queue></clickhouse>"""
    with laboratory(config) as server:
        print(KAFKA)
        kafka = docker("run", "-d", "--network", "container:" + server.cid,
                       "--cpus=2", "--memory=2g", KAFKA)
        try:
            run(server, kafka)
        finally:
            docker("rm", "-f", "-v", kafka)
