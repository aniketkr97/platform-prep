# Week 8 cheat sheet: Databases, queues and caches

Fill from memory on Thursday. Rewrite from blank on Sunday. Compare with K2 and K4 in `week_packs/week08_databases_queues_caches.md` and mark what you missed.

Matched: ___ / ___ key points (target ≥ 80%)

## TOP: five things I'd say about databases and queues

1.
2.
3.
4.
5.

## MIDDLE: key commands

| I want to… | Command |
| --- | --- |
| Find who is blocking whom in Postgres | |
| End a blocking session, gently first | |
| Replica lag in bytes and in seconds | |
| Add an index without blocking writes | |
| Limit how long a migration waits for a lock | |
| MongoDB: primary, lag, oplog window | |
| Kafka: lag per partition | |
| Take and restore a backup, timed | |

## MIDDLE: failure modes

| Symptom | Cause | First check |
| --- | --- | --- |
| `too many clients already` after scaling out | | |
| Every query on one table hangs after a deploy started | | |
| Replica lag grows at 02:00 every night | | |
| Table is 10× its live rows | | |
| Consumer lag on one partition only | | |
| Consumers keep rebalancing | | |
| Database at 100% CPU after a cache restart | | |
| Backups are green, the restore fails | | |

## BOTTOM: three interview questions and the story that fits each

| Interview question | My story | The number I'll say |
| --- | --- | --- |
| | | |
| | | |
| | | |
