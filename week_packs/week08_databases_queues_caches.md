# WEEK PACK — Week 8: Databases, queues and caches

Infra layer: replication and failover, isolation, locks and migrations, pooling, backups, Kafka-style logs, caching · Script: an idempotent consumer · Design: job scheduler and workflow engine · Story: running a large database fleet

**Rule for this file:** do every section cold first. Every answer, note, hint and reference is in the **ANSWER KEY** at the bottom. Don't scroll down until you've attempted the section.

Lab files: `week_packs/week08_lab/`. The lab needs Docker. It was **not** run on the machine this pack was written on, so K3 is expected output, not observed.

---

## 0. This week's plan

Reviews first every morning, then the day's row. Days are a sequence, not calendar dates.

| Day | Do |
| --- | --- |
| **Mon** | §2 questions cold, then K2 only for what you missed (45) · lab Step 0 (10) |
| **Tue** | §3 Labs 1–3 (50) |
| **Wed** | §5 teach-backs, recorded, no notes (25) · §6 Drill 1 (30) |
| **Thu** | §1 scripting exercise (35) · §3 Labs 4–5 (30) · §8 story (20) |
| **Fri** | §7 design, your drawing first (45), then K7 · §6 Drill 2 (30) |
| **Sat** | 75-minute mock: intro (5), unseen script (30), one drill from Weeks 5–7 (20), a 15-minute design from this week, your questions (5) · debrief (45) |
| **Sun** | Cheat sheet from memory, compared with K2 (30) |

---

## 1. Practical scripting: an idempotent consumer

**Exercise:** `scripting/ex08_idempotent.py` · tests: `scripting/tests/test_ex08.py` · 35 minutes, standard library only.

**Why it's in this week:** every queue you'll be asked about delivers at least once. This is the consumer side of that sentence.

Answer aloud afterwards:
- Why must the dedupe row and the effect be in the same transaction?
- The effect is a call to a payment API, not a row. What now?
- When can you delete old dedupe rows?

---

## 2. Infra brief (questions cold, then K2)

1. Async vs semi-sync vs sync replication: what can you lose on failover, and what do you pay?
2. A replica is lagging. Name four causes and the check for each.
3. Read committed, repeatable read, serializable: which anomaly does each still allow in Postgres?
4. Why can adding one nullable column take down a busy table?
5. How do you rename a column with zero downtime?
6. Why put a pooler in front of Postgres, and what breaks in transaction pooling mode?
7. A MongoDB primary dies. What happens, how long are writes down, and which writes can be rolled back?
8. What makes a good shard key? Name two bad ones.
9. A Kafka topic has 12 partitions and 20 consumers in one group. What happens? How do you keep the order for one customer?
10. A hot cache key expires while 5,000 requests a second want it. What happens, and what are two fixes?
11. RPO vs RTO: define both, then say how you'd *prove* yours.
12. When is Postgres a good enough queue, and what does `SKIP LOCKED` do?

**Failure modes: fill in cause and first check**

| Symptom | Cause? | First check? |
| --- | --- | --- |
| `FATAL: sorry, too many clients already` after scaling the app out | | |
| Every query on one table hangs right after a deploy started | | |
| Replica lag grows every night at 02:00 | | |
| Table is 10× the size of its live rows, queries slowly get worse | | |
| Consumer lag grows on one partition only | | |
| Consumers keep rebalancing and messages repeat | | |
| Database CPU jumps to 100% right after a cache restart | | |
| Backups are green for a year; the restore fails | | |

---

## 3. Hands-on lab (Docker, about 80 min in total)

**Rule:** write a one-line prediction before each step.

### Step 0: start Postgres with a tiny connection limit

```bash
cd ~/"Platform Prep"/week_packs/week08_lab
docker run -d --name pg -e POSTGRES_PASSWORD=pw postgres:17 -c max_connections=10
until docker exec pg pg_isready -U postgres; do sleep 1; done
docker exec -i pg psql -U postgres < setup.sql
alias pq='docker exec -it pg psql -U postgres'
```

### Lab 1: the harmless migration that isn't (15 min)

Use four terminals, each running `pq`.

```sql
-- T1: a forgotten transaction
BEGIN; SELECT count(*) FROM orders;
-- T2: the migration
ALTER TABLE orders ADD COLUMN note text;
-- T3: a normal read
SELECT * FROM orders LIMIT 1;
-- T4: who is blocking whom?
SELECT pid, state, wait_event_type, pg_blocking_pids(pid) AS blocked_by, left(query, 50) AS query
FROM pg_stat_activity WHERE datname = 'postgres' AND pid <> pg_backend_pid();
```
Predict: does T3 return? T1 only *read* the table, so why does anything wait? Then `COMMIT` in T1, watch, and repeat with `SET lock_timeout = '2s';` first in T2.

### Lab 2: write skew (15 min)

The rule is "at least one doctor on call". Two terminals, interleaved line by line.

```sql
-- both: BEGIN ISOLATION LEVEL REPEATABLE READ;
-- both: SELECT count(*) FROM doctors WHERE on_call;      -- each sees 2
-- T1:   UPDATE doctors SET on_call = false WHERE name = 'ann';
-- T2:   UPDATE doctors SET on_call = false WHERE name = 'bob';
-- both: COMMIT;
SELECT * FROM doctors;
```
Reset with `UPDATE doctors SET on_call = true;` and repeat with `SERIALIZABLE`. Predict what the second commit does, and what the app must do about it.

### Lab 3: run out of connections (10 min)

```bash
for i in $(seq 1 12); do docker exec -d pg psql -U postgres -c 'SELECT pg_sleep(60)'; done
sleep 2; docker exec pg psql -U postgres -c 'SELECT 1'
```
Predict the exact error. Then do the arithmetic: 40 pods × a pool of 20 against `max_connections = 500`. What happens during a rolling update?

### Lab 4: read a query plan (15 min)

```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM orders WHERE customer_id = 4242;
CREATE INDEX CONCURRENTLY orders_customer ON orders (customer_id);
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM orders WHERE customer_id = 4242;
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM orders WHERE status = 'done';
```
Predict: which scan does each one use? Why might the last one ignore an index even if you added one on `status`?

### Lab 5: a restore drill with a stopwatch (15 min)

```bash
docker exec pg pg_dump -U postgres -Fc -f /tmp/orders.dump postgres
docker exec pg psql -U postgres -c 'DROP TABLE orders'
docker exec pg createdb -U postgres restored
time docker exec pg pg_restore -U postgres -d restored /tmp/orders.dump
docker exec pg psql -U postgres -d restored -c 'SELECT count(*) FROM orders'
```
That time is a measured RTO for this size. Say what the RPO of a nightly dump is, and what you'd need to get it down to a minute.

**Cleanup:** `docker rm -f pg`

---

## 4. Flashcards

| # | Type | Front |
| --- | --- | --- |
| 1 | Explain | Replication lag: what users see, and three ways to give one user read-your-writes |
| 2 | Explain | Why does a waiting `ALTER TABLE` block plain reads behind it? |
| 3 | Explain | Expand/contract: list the steps for renaming a column |
| 4 | Explain | MongoDB: write concern `majority` vs `w: 1` when the primary dies |
| 5 | Explain | Kafka: what decides the maximum parallelism of a consumer group? |
| 6 | Explain | Cache stampede: cause, and three fixes |
| 7 | Command | Postgres: find the blocking session and end it, gently first |
| 8 | Command | Postgres: how far behind is a replica, in bytes and in seconds? |
| 9 | Command | MongoDB: who is primary, how far behind are the secondaries, how long is the oplog window? |
| 10 | Command | Kafka: show the lag per partition for one consumer group |

---

## 5. Teach-back prompts (2 minutes each, recorded)

1. **Replication and failover.** What is acknowledged when, what is lost, how a new primary is chosen, how split brain is prevented.
2. **Locks and online migrations.** Why DDL queues, `lock_timeout`, expand/contract, batched backfills.
3. **Queues.** At least once, idempotency, ordering by key, dead-letter queues, what lag tells you.
4. **Caching.** Cache-aside, invalidation, TTL, stampede, and what happens to the database when the cache dies.

---

## 6. Troubleshooting drills (symptoms only)

**Drill 1: the secondary is 10 minutes behind**
> A three-node MongoDB replica set. Since 09:40, one secondary's replication lag has grown steadily to 10 minutes. The other secondary is at 1 second. Reads with `secondaryPreferred` return old data for some users. A teammate suggests restarting the lagging node.

**Drill 2: connection storm**
> 14:05, a deploy of the API (60 pods) starts. At 14:06 the database rejects connections, health checks fail, and Kubernetes restarts pods, which makes it worse. Database CPU is 35%. Rolling back the deploy doesn't help. The new version changed nothing about the database.

---

## 7. Design prompt: job scheduler and workflow engine

> Design a system that runs **200,000 workflow executions a month** for 40 environments. Workflows are DAGs of tasks that run on Kubernetes or on VMs. Tasks take between 5 seconds and 6 hours. Schedules must not be missed, and a task must not run twice at the same time. Teams see logs and can retry from a failed task.

45 minutes on paper with the six steps, "Real Apps Deserve Deep Failure Tests". Your page must show: a back-of-envelope (executions per minute at peak, not on average), the state machine of a task, how a worker claims a task and how it loses it, and what happens when the scheduler, the database or a worker dies.

---

## 8. Story scaffold: running a large database fleet (your facts only; blanks stay blank)

| Beat | Fill in |
| --- | --- |
| Situation: engine, size, clouds, who depended on it | ______ |
| My decision: the one change you drove (upgrades, failover, backups, automation) | ______ |
| Tradeoff: what you gave up | ______ |
| Number: servers, time saved, incidents before and after | ______ |
| Lesson | ______ |

Probes: How do you patch a replica set without downtime? How do you know the backups work? What was your worst data incident? How did you find the servers that had drifted?

---
---

# ANSWER KEY

## K2. Infra brief

1. **Async:** the primary acks before replicas have the write; fast, but failover loses the last moments. **Semi-sync / quorum:** at least one (or a majority) has it; a round trip per commit. **Sync to all:** nothing lost, but one slow replica stalls every write. Name your RPO first, then pick.
2. Long transaction or query on the replica (`pg_stat_activity`, `currentOp`) · a write burst or bulk job on the primary (write rate) · slow disk or a smaller instance on the replica (`iostat -x`) · network (throughput, retransmits). For MongoDB, also a missing index that makes applying updates slow, or a secondary busy building an index.
3. **Read committed** (default): non-repeatable reads, lost updates in read-modify-write code. **Repeatable read** (snapshot isolation): write skew. **Serializable**: none, but transactions fail with SQLSTATE `40001` and the app must retry.
4. The `ALTER` itself is instant, but it needs an `ACCESS EXCLUSIVE` lock. If any transaction is open on the table, the `ALTER` waits, and every later query queues **behind the waiting `ALTER`**. Fix: `lock_timeout` and retry, and no idle transactions.
5. Expand/contract: add the new column → write both → backfill in small batches → read the new one → stop writing the old one → drop it in a later release. Each step can be rolled back.
6. Each Postgres connection is a process with its own memory, so thousands hurt. A pooler (PgBouncer) shares a few server connections. In **transaction** mode, session state doesn't survive between transactions: session `SET`, advisory session locks, `LISTEN`, and SQL-level `PREPARE` (protocol-level prepared statements work from PgBouncer 1.21 when enabled).
7. Secondaries miss heartbeats (10 s election timeout by default), then vote. The median failover is around 12 s with default settings. Drivers with retryable writes hide most of it. Writes acknowledged with `w: 1` that never reached a majority are **rolled back** when the old primary rejoins; `w: "majority"` writes are safe.
8. High cardinality, even distribution, and present in most queries. Bad: a timestamp or an increasing ID (all inserts hit one shard), a low-cardinality field such as country (chunks that can't be split).
9. A partition goes to one consumer in a group, so 12 work and 8 sit idle. Use the customer ID as the message key: the same key goes to the same partition, and order holds within a partition. Adding partitions later changes the mapping.
10. A **stampede**: all of them miss together and hit the database. Fixes: one request recomputes while the others wait or get the stale value; TTLs with jitter; refresh before expiry.
11. **RPO:** how much data you can lose, in time. **RTO:** how long until service is back. Prove them with a scheduled restore into a clean environment, timed, with a row count or checksum at the end.
12. When the jobs live next to the data and volume is modest (roughly up to thousands a second, measure it). `SELECT ... FOR UPDATE SKIP LOCKED LIMIT n` lets workers claim different rows without waiting for each other. Costs: vacuum pressure from churn, and polling.

**Failure modes**

| Symptom | Cause | First check |
| --- | --- | --- |
| `too many clients already` | pods × pool size > `max_connections`; doubled by the surge in a rolling update | `SELECT state, count(*) FROM pg_stat_activity GROUP BY 1` |
| Every query on one table hangs | DDL waiting behind an open transaction | `pg_blocking_pids()` |
| Lag at 02:00 | nightly batch or a dump running on the replica | write rate and long queries at 02:00 |
| Table bloat | autovacuum can't keep up, or an old transaction holds back cleanup | `n_dead_tup` in `pg_stat_user_tables`; oldest `xact_start` |
| Lag on one partition | hot key, or a poison message that keeps failing | lag per partition; the consumer's error log at that offset |
| Endless rebalancing | processing takes longer than `max.poll.interval.ms`, so the consumer is kicked out before committing | consumer logs; batch size and time per batch |
| CPU 100% after a cache restart | cold cache; the database never had the capacity on its own | cache hit ratio; database QPS |
| Restore fails | nobody tested it: missing roles or extensions, wrong version, missing keys | run the restore |

## K3. Lab: expected output

- **Lab 1.** T3 hangs. T1's `SELECT` holds `ACCESS SHARE` until its transaction ends. T2 wants `ACCESS EXCLUSIVE`, which conflicts, so it waits; T3's `ACCESS SHARE` conflicts with T2's *pending* request, so it queues too. T4 shows T2 `blocked_by` T1, and T3 `blocked_by` T2. T1's state is `idle in transaction`. With `lock_timeout`, T2 fails after 2 s with `canceling statement due to lock timeout` and T3 returns. Also set `idle_in_transaction_session_timeout`.
- **Lab 2.** Repeatable read: both commit, and nobody is on call. The two transactions wrote *different* rows, so there was no write conflict to detect. Serializable: one of them fails with `could not serialize access due to read/write dependencies among transactions`. The app retries the **whole** transaction, and the retry sees a count of 1.
- **Lab 3.** `FATAL: sorry, too many clients already`. 40 × 20 = 800 possible connections against 500. It works until the pools fill, and a rolling update adds surge pods on top. Fix with a pooler or smaller pools, not only a bigger `max_connections`.
- **Lab 4.** First a sequential scan (parallel if the planner likes), then an index or bitmap scan with far fewer buffers. `status = 'done'` matches most of the table, so reading everything is cheaper than jumping through an index. `CONCURRENTLY` avoids blocking writes; if it fails, it leaves an `INVALID` index that you must drop.
- **Lab 5.** The count matches `setup.sql` (500,000). RPO of a nightly dump = up to 24 hours. For about a minute, use a base backup plus continuous WAL archiving, which gives point-in-time recovery; a replica alone isn't a backup, because it copies your `DROP TABLE` immediately.

## K4. Flashcard backs

1. Users write, reload and don't see it. Read from the primary for that user for a few seconds after a write · wait until the replica has reached the write's LSN or cluster time (MongoDB causal sessions) · pin the session to the primary.
2. Lock requests queue in order. The `ALTER` asks for `ACCESS EXCLUSIVE`, and everything that arrives after it conflicts with it, so it waits, even though it would be compatible with the lock held right now.
3. Add → dual-write → backfill in batches → switch reads → stop old writes → drop later.
4. `w: 1`: acknowledged by the primary only, so it can be rolled back after failover. `majority`: on most data-bearing voters, so it survives any normal election.
5. The number of partitions. More consumers than partitions sit idle.
6. Many requests miss the same key at once. Single-flight lock or stale-while-revalidate · TTL jitter · early refresh. Also cap concurrency to the database.
7. `SELECT pid, pg_blocking_pids(pid), state, query FROM pg_stat_activity WHERE cardinality(pg_blocking_pids(pid)) > 0;` then `pg_cancel_backend(pid)` (ends the query), and only then `pg_terminate_backend(pid)` (ends the session; needed for `idle in transaction`).
8. On the primary: `SELECT application_name, pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) AS bytes, replay_lag FROM pg_stat_replication;` · on the replica: `SELECT now() - pg_last_xact_replay_timestamp();` (grows on an idle primary too, so read both).
9. `rs.status()` or `db.hello().primary` · `rs.printSecondaryReplicationInfo()` · `rs.printReplicationInfo()` (the oplog window).
10. `kafka-consumer-groups.sh --bootstrap-server B --describe --group G` → the LAG column.

## K5. Teach-back must-hit points

1. When the ack is sent · what is lost in each mode · majority vote · fencing or demoting the old primary · read-your-writes.
2. `ACCESS EXCLUSIVE` · the lock queue · `lock_timeout` + retry · expand/contract · backfill in batches with pauses, watching lag · `CREATE INDEX CONCURRENTLY`.
3. Ack after processing · dedupe key in the same transaction · key → partition → order · DLQ with an owner and an alert · lag in **seconds**, not only messages.
4. Read cache, miss, read database, fill · delete the key on write rather than updating it · TTL as a safety net · stampede fixes · load test the database with the cache off.

## K6. Drills: interviewer sheets

**Drill 1. Facts if asked:** `rs.printSecondaryReplicationInfo()` shows only this node behind. `iostat -x` on it: `%util` 99, `await` 80 ms (the other secondary: 3 ms). `db.currentOp()` shows an analytics aggregation running since 09:38, reading from this node. The oplog window is 26 hours.
**Strong answer:** *Clarify* who is affected and since when. *Stabilise:* stop sending reads there (`maxStalenessSeconds`, or set the node hidden or in maintenance), which fixes users before you know the cause. *Hypotheses:* a heavy query, a failing disk, an index build. *Check* each. *Fix:* kill the aggregation; lag drains. *Why not restart:* it empties the cache, makes catching up slower, and fixes nothing. *Watch the oplog window:* past 26 hours the node would need a full resync. *Prevent:* a dedicated hidden analytics node; alert on lag relative to the oplog window.

**Drill 2. Facts if asked:** `max_connections` 1,000. Pool = 15 per pod. `maxSurge` is 25%. A second service grew from 5 to 20 pods last week with a pool of 20. `pg_stat_activity`: 1,000 connections, 940 of them idle. Liveness probes include a database query.
**Strong answer:** 60 × 15 + 20 × 20 = 1,300 possible connections. It had been near the limit since last week, and the surge (15 more pods × 15) tipped it over, so rolling back (another surge) can't help. *Stabilise:* pause the rollout, scale the second service down, or terminate idle sessions. *Fix:* a pooler, and a connection budget per service. *Prevent:* liveness must not depend on the database, or one database problem restarts the whole fleet; alert at 80% of the connection limit.

## K7. Design outline: job scheduler and workflow engine

- **Numbers.** 200k a month ≈ 5 a minute on average, but schedules cluster at the top of the hour and at midnight: plan for hundreds a minute. If a run has about 10 tasks, that is 2M task rows a month, which is small for one Postgres with partitioned history.
- **API.** `POST /workflows/{id}/runs` (with an idempotency key), `GET /runs/{id}`, `POST /runs/{id}/retry?from=task`, `POST /tasks/{id}/heartbeat`.
- **Data.** `workflow_version` (immutable), `run`, `task_instance(state, attempt, lease_until, worker)`, unique on `(workflow, scheduled_time)` so a schedule can't fire twice. Logs go to object storage, not the database.
- **State machine.** `waiting → ready → claimed → running → succeeded | failed | timed_out`, with `failed → ready` while attempts remain.
- **Claiming.** `FOR UPDATE SKIP LOCKED`, set a lease, heartbeat to extend it. A lost heartbeat makes the task ready again with a higher attempt number. That attempt number is the **fencing token** (Week 7): results from an older attempt are rejected.
- **Not running twice.** The lease makes it unlikely, fencing makes it harmless. Say plainly that a paused worker can still be *executing*, so side effects need to be idempotent.
- **Missed schedules.** Two or more schedulers, with the unique constraint as the referee; on startup, compute what should have fired since the last tick and apply a catch-up policy per workflow.
- **Isolation.** Queues and concurrency limits per environment, so one team's backfill can't starve the rest.
- **Failures.** Scheduler dies → another one continues · database down → nothing new starts, running tasks finish and report later · worker dies → lease expires · poison task → attempt limit, then alert the owner · thundering midnight → jitter for schedules that allow it.
- **Tradeoffs.** Database as queue vs a broker · a pod per task (isolation, slow start) vs warm workers · build vs Airflow, Argo Workflows or Temporal. Say when you'd buy.

## K8. Story rubric

One decision that was yours, one tradeoff said aloud, one number. Mention how you handled primaries. No claims you can't defend under three follow-ups.
