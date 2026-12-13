"""Two disposable servers sharing only an isolated loopback namespace."""
from pathlib import Path
from tempfile import TemporaryDirectory

from lab import check, docker, laboratory


def config(port):
    return f"""<clickhouse>
        <tcp_port>{port}</tcp_port>
        <http_port>{port+200}</http_port>
        <interserver_http_port>{port+300}</interserver_http_port>
        <backups><allowed_path>/tmp</allowed_path></backups>
        <remote_servers>
            <study>
                <shard><replica><host>127.0.0.1</host><port>9000</port></replica></shard>
                <shard><replica><host>127.0.0.1</host><port>9001</port></replica></shard>
            </study>
        </remote_servers>
    </clickhouse>"""


def joins(first, second):
    ddl = """CREATE TABLE sales(id UInt64, units UInt32) ENGINE=MergeTree ORDER BY id;
             CREATE TABLE prices(id UInt64, price UInt32) ENGINE=MergeTree ORDER BY id;
             CREATE TABLE all_sales AS sales ENGINE=Distributed(study,default,sales,rand());
             CREATE TABLE all_prices AS prices ENGINE=Distributed(study,default,prices,rand());"""
    for db in first, second:
        db.sql(ddl)
    first.sql("INSERT INTO sales VALUES (1,2),(2,3); INSERT INTO prices VALUES (1,10)")
    second.sql("INSERT INTO sales VALUES (3,1); INSERT INTO prices VALUES (2,20),(3,7)")
    # Price 2 lives on the other shard. All three prices are unique globally.
    local = """SELECT count(), sum(s.units*p.price) FROM all_sales AS s
               INNER JOIN prices AS p ON s.id=p.id SETTINGS prefer_localhost_replica=0"""
    broadcast = """SELECT count(), sum(s.units*p.price) FROM all_sales AS s
                   GLOBAL INNER JOIN all_prices AS p ON s.id=p.id
                   SETTINGS prefer_localhost_replica=0"""
    print("local dimension", check(first.sql(local), "2\t27"))
    print("global dimension", check(first.sql(broadcast), "3\t87"))
    second.sql("INSERT INTO prices VALUES (2,20)")
    print("broadcast with duplicate", check(first.sql(broadcast), "4\t147"))
    second.sql("ALTER TABLE sales ADD COLUMN source UInt8 DEFAULT 1")
    versions = first.sql("""SELECT _shard_num, countIf(name='source')
        FROM cluster('study',system.columns) WHERE database='default' AND table='sales'
        GROUP BY _shard_num ORDER BY _shard_num SETTINGS prefer_localhost_replica=0""")
    print("schema mismatch", repr(check(versions, "1\t0\n2\t1")))
    first.sql("ALTER TABLE sales ADD COLUMN source UInt8 DEFAULT 1")
    check(first.sql("""SELECT count() FROM cluster('study',system.columns)
                       WHERE database='default' AND table='sales' AND name='source'
                       SETTINGS prefer_localhost_replica=0"""), "2")


def restore(first, second, folder):
    first.sql("""CREATE TABLE journal(pos UInt64, cents Int64) ENGINE=MergeTree ORDER BY pos;
                 INSERT INTO journal VALUES (1,100),(2,40);
                 BACKUP TABLE journal TO File('/tmp/cut.zip')""")
    first.sql("INSERT INTO journal VALUES (3,-30)")
    archive = str(folder / "cut.zip")
    docker("cp", f"{first.cid}:/tmp/cut.zip", archive)
    Path(archive).chmod(0o644)
    docker("cp", archive, f"{second.cid}:/tmp/cut.zip")
    second.sql("RESTORE TABLE journal FROM File('/tmp/cut.zip')")
    read = "SELECT pos,cents FROM journal ORDER BY pos"
    check(second.sql(read), "1\t100\n2\t40")
    print("restored prefix", check(second.sql("SELECT sum(cents) FROM journal"), "140"))
    tail = first.sql("SELECT pos,cents FROM journal WHERE pos>2 ORDER BY pos")
    second.sql("INSERT INTO journal FORMAT TSV\n" + tail + "\n")
    check(second.sql(read), first.sql(read))
    print("recovered through 3", check(second.sql("SELECT sum(cents) FROM journal"), "110"))


def outage(first, second):
    statement = "SELECT count(), sum(units) FROM all_sales SETTINGS prefer_localhost_replica=0"
    check(first.sql(statement), "3\t6")
    docker("stop", "-t", "5", second.cid)
    try:
        first.sql(statement + ",skip_unavailable_shards=0")
    except RuntimeError as err:
        if not any(t in str(err) for t in ("ALL_CONNECTION_TRIES_FAILED", "Connection refused", "NETWORK_ERROR")):
            raise
        print("strict read failed with shard 2 unavailable")
    else:
        raise AssertionError("query unexpectedly succeeded")
    print("permissive read", check(first.sql(statement + ",skip_unavailable_shards=1"), "2\t5"))


if __name__ == "__main__":
    with laboratory(config(9000)) as a, laboratory(config(9001), peer=a) as b:
        joins(a, b)
        with TemporaryDirectory() as tmp:
            restore(a, b, Path(tmp))
        outage(a, b)
