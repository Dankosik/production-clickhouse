"""Run only against a fresh server inside a local Docker container."""
import contextlib
import json
import os
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
IMAGE = "clickhouse/clickhouse-server@sha256:87196df3ffd59b4dc2652951cca8f7e4ba11440e5a261964603bac49d6ddccdf"


def docker(*args, stdin=None):
    process = subprocess.run(["docker", *args], input=stdin, text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if process.returncode:
        raise RuntimeError(process.stderr or process.stdout)
    return process.stdout.strip()


def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"expected {expected!r}, observed {actual!r}")
    return actual


class Server:
    def __init__(self, cid, port=9000):
        self.cid = cid
        self.port = port

    def sql(self, sql):
        return docker("exec", "-i", self.cid, "clickhouse-client", "--multiquery",
                      "--host", "127.0.0.1", "--port", str(self.port),
                      "--max_threads=4", "--max_insert_threads=1", "--async_insert=0",
                      "--use_query_cache=0", "--use_query_condition_cache=0",
                      "--use_skip_indexes_on_data_read=0", stdin=sql)

    def rows(self, sql):
        return [json.loads(line) for line in
                self.sql(sql + " FORMAT JSONEachRow").splitlines()]


def require_local():
    endpoint = docker("context", "inspect", "--format", "{{.Endpoints.docker.Host}}")
    if not endpoint.startswith("unix://") or not os.getenv("DOCKER_HOST", endpoint).startswith("unix://"):
        raise RuntimeError("Use a local Docker Unix socket")


@contextlib.contextmanager
def laboratory(config=None, *, peer=None):
    require_local()
    network = ["--network", "container:" + peer.cid] if peer else [
        "--network", "none", "--hostname", "localhost"]
    cid = docker("create", *network, "--cpus=4", "--memory=6g",
                 "--ulimit", "nofile=262144:262144", IMAGE)
    try:
        if config:
            with TemporaryDirectory() as tmp:
                xml = Path(tmp) / "study.xml"
                xml.write_text(config)
                docker("cp", str(xml), f"{cid}:/etc/clickhouse-server/config.d/study.xml")
        docker("start", cid)
        db = Server(cid, port=9001 if peer else 9000)
        for attempt in range(60):
            try:
                info = db.sql("SELECT version(), timezone(), tcpPort()")
                break
            except RuntimeError:
                if attempt == 59:
                    raise
                time.sleep(1)
        check(int(info.split()[-1]), db.port)
        print(IMAGE, info, flush=True)
        print(db.sql("""SELECT name, value FROM system.settings WHERE name IN
            ('max_threads','max_insert_threads','async_insert','wait_for_async_insert',
             'deduplicate_insert','insert_deduplicate','async_insert_deduplicate',
             'deduplicate_blocks_in_dependent_materialized_views','optimize_on_insert',
             'do_not_merge_across_partitions_select_final','join_use_nulls',
             'use_query_cache','use_query_condition_cache','use_skip_indexes_on_data_read')
            UNION ALL SELECT name, value FROM system.merge_tree_settings
            WHERE name LIKE '%deduplication_window%' ORDER BY name"""), flush=True)
        yield db
    finally:
        docker("rm", "-f", "-v", cid)
