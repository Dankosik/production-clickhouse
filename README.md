# Production ClickHouse

Seven English Agent Skills for building, changing and reviewing ClickHouse analytics. They work with any application language. Start with the decision a report supports. A useful answer explains how one source fact becomes a number, which changes it reflects, what error is acceptable and what it costs to reproduce.

| Question | Entry |
|---|---|
| Should these readings be events, revisions or aggregate states? How should we sort them? | [clickhouse-model](skills/clickhouse-model/SKILL.md) |
| Did this write commit? Can we retry, advance Kafka or rely on isolation? | [clickhouse-ingest](skills/clickhouse-ingest/SKILL.md) |
| Why is revenue inflated? Can we resume the export or join across shards? | [clickhouse-query](skills/clickhouse-query/SKILL.md) |
| Should we store a summary? Which scheduled periods are still missing? | [clickhouse-views](skills/clickhouse-views/SKILL.md) |
| Is a cache hiding a correction? Can reports and replay share capacity? | [clickhouse-performance](skills/clickhouse-performance/SKILL.md) |
| Can we replay older formats, repair a backfill or restore a working service? | [clickhouse-change](skills/clickhouse-change/SKILL.md) |
| Can we accept this particular query, benchmark or rollout as written? | [clickhouse-analytics-review](skills/clickhouse-analytics-review/SKILL.md) |

## Install for Codex, OpenCode and Antigravity

Clone the repository and keep all seven skills together. They work without credentials or a running database.

```sh
git clone https://github.com/Dankosik/production-clickhouse.git
cd production-clickhouse
```

For a global installation on macOS or Linux, the following block copies the skills to the user directory shared by Codex and OpenCode and links them into Antigravity. It checks every destination before copying. Start a fresh session after installation.

```sh
(
  set -eu
  shared="$HOME/.agents/skills"
  agy="$HOME/.gemini/config/skills"
  mkdir -p "$shared" "$agy"
  for src in skills/clickhouse-*; do
    for dest in "$shared" "$agy" "${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills"; do
      target="$dest/${src##*/}"
      if test -e "$target" || test -L "$target"; then
        printf 'Already present %s\n' "$target" >&2
        exit 1
      fi
    done
  done
  cp -R skills/clickhouse-* "$shared/"
  for src in skills/clickhouse-*; do
    ln -s "$shared/${src##*/}" "$agy/${src##*/}"
  done
)
```

Try `$clickhouse-query` in Codex or select `clickhouse-query` from the host's skills. For a read-only verdict use `clickhouse-analytics-review`. The distinct name lets an existing review package coexist with this one. Check for local overrides if a project resolves a different skill. To update, compare with the new release and replace only the folders you installed, keeping the seven versions together.

## Use in a single project

For one session point the agent to the relevant SKILL.md and ask it to follow applicable links. For project discovery copy all seven sibling folders together. Only [skills](skills) belongs on the discovery path. They share a [decision guide](skills/clickhouse-query/references/decision.md). No server or profile installation is required to read them.

For a host that discovers `.agents/skills`, run this from the distribution root after setting `project` to an existing checkout. It checks every name before copying. Start a fresh session in that project.

```sh
(
  set -eu
  test -d "${project:?Set project to your existing checkout first}"
  dest="$project/.agents/skills"
  mkdir -p "$dest"
  for src in skills/clickhouse-*; do
    target="$dest/${src##*/}"
    if test -e "$target" || test -L "$target"; then
      printf 'Already present %s\n' "$target" >&2
      exit 1
    fi
  done
  cp -R skills/clickhouse-* "$dest/"
)
```

With production-postgres, follow the source transaction and logical decoding contract on the PostgreSQL side. With production-system-design, settle cross-service authority and what a reply permits there. Use this pack for transport evidence, table semantics and the published analytical answer. Both neighboring packs are optional.

A starting request might be “Revenue rose after we added a daily summary. Trace the first wrong contribution, compare current and original bookings, then explain how to repair history while orders keep arriving. Analysis only.” Give the agent the available contract, anonymized rows, DDL, version, settings, topology and service targets. It should flag unknown business choices and preserve a working design when the evidence supports it.

## Reproduce the checks

Use Python 3.10+ and mikefarah/yq v4 on PATH for the package check. The database checks use Python's standard library and a local Linux-container Docker daemon with a Unix socket, four CPUs and 6 GiB available to the container plus host headroom. Run them sequentially from this directory.

```sh
python3 tests/package.py
python3 tests/examples.py
python3 tests/performance.py
```

The [lab](tests/lab.py) pins the official 26.3 image by digest. Docker may need network access for the first pull. It starts a fresh server with networking disabled, no published ports and no host mounts. The optional companion containers below share only that isolated network namespace. The lab runs the client inside the server container and removes containers and anonymous volumes on normal exit or a handled failure. A hard interruption may leave a container. Verify its identity before removing it. Never run the fixture SQL against an existing database.

- [Examples](tests/examples.py) execute every installed SQL fixture. The [orders fixture](skills/clickhouse-query/references/orders.sql) tests frozen input, withheld reports, different block boundaries, stale delivery and a deliberately wrong incremental sum. The [restart fixture](skills/clickhouse-change/references/restart.sql) interrupts a worker, retries a closed partition and verifies live catch-up, an equal-total corruption, cutover and return. [Distributions](tests/distributions.sql) print codec sizes and distinct-count errors for inspection.
- [Performance](tests/performance.py) compares two sort orders on 4.8 million synthetic rows. It checks all grouped answers, records plans, individual query log entries, write work, storage and merge events, and prints medians. Both paths are warmed. The label cold means a low-volume tenant. The forced merge is a laboratory control. Timings are observations, with no speed threshold. This does not measure concurrent capacity.
- [Decision exercises](evals/README.md) keep tasks separate from assessment criteria. Use clean contexts for each answer and each judge.

The orders example starts with A1=100 and B1=40. A retry of A1, a correction to A2=70 and a late A1 distinguish the three calculations.

| Contract | First two | Retry | Correction | Late retry |
|---|---:|---:|---:|---:|
| Current order amounts | 140 | 140 | 110 | 110 |
| Original booking amounts | 140 | 140 | 140 | 140 |
| Incorrect sum over deliveries | 140 | 240 | 310 | 410 |

## Focused experiments

Each command starts its own synthetic lab. Run one at a time. Keep stdout for observed versions, settings, measurements and exceptions expected by the examples.

| From this directory | Decision under test |
|---|---|
| [`python3 tests/decisions.py`](tests/decisions.py) | Are an export, a stale cache hit, constraints and the result of a failed view insert safe to use? Includes JSON, a SQL UDF, schema versions and incompatible policies |
| [`python3 tests/access.py`](tests/access.py) | When does a skipping index miss every opportunity to prune? Compare a projection, table order and materialization on old parts |
| [`python3 tests/mixed.py`](tests/mixed.py) | Compare a finite schedule of reads and writes with deferred or concurrent catch-up. Client time includes Docker overhead. Inspect actual overlap |
| [`python3 tests/shards.py`](tests/shards.py) | Two ClickHouse servers, up to 6 GiB each. Compare joins, mixed schemas, a shard outage and BACKUP/RESTORE across instances |
| [`python3 tests/broker.py`](tests/broker.py) | ClickHouse plus a 2 GiB Apache Kafka 4.1.2 container. Compare two consumer groups against a known bad message at offset 2 |

On the pinned arm64 26.3.77.6 build the broker check observed a mismatch between the actual offset and system.dead_letter_queue.kafka_offset. The experiment requires the intended record to be present and reports whether the coordinates agree. A mismatch blocks replay by that field. Verify it on your own build.

These are local self-managed fixtures. The shard experiment uses two independent servers with no replicas or Keeper. The broker exercise uses one partition. Verify source contracts, Cloud settings, recovery resources and the actual workload separately. Reading a skill authorizes no live operations.

## License

Copyright © 2026 Dankosik. You may use this project under either the [MIT License](LICENSE-MIT) or the [Apache License 2.0](LICENSE-APACHE).
