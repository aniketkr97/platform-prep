# Week 1 quiz session: Linux and processes

Last session: 2026-12-31 · Method: Jane Street `socratic-tutor` on `week_packs/week01_linux_processes.md`

## Resume block (paste into a new session after "resume from:")

```
Topic: Linux and processes               overall: 63% (started at 33%)
1 Load average and CPU    3/5   (started at 2)
2 Memory and OOM killer   3/5   (started at 2)
3 Files, inodes, disk     3/5   (started at 2)
4 Signals and PID 1       4/5   (started at 1, up on 12-31)
5 Namespaces and cgroups  3/5   (started at 2)
6 Live troubleshooting    3/5   (started at 1)
Target: 4/5 on every row. 4 needs cold answers with no hints.

Covered: r vs b, D state, hung NFS, EBS checks, OOM victim vs culprit, exit codes,
  SIGTERM vs SIGKILL, PID 1, tini, deleted-but-open files, inodes, logrotate,
  zombies and PPID, CPU throttling, memory limits.
Not covered yet: namespaces; how the 1/5/15 min averages move after load changes;
  oom_score details; Too many open files (F8); systemd restart loops (C10).
12-31: PID 1 recheck passed cold. Inodes clean. Shaky: the /proc/<PID>/fd/<FD> path,
  zombies (needed a hint for the parent and the check).
Not tested on 12-31: load, memory and OOM, throttling, namespaces.
Habit to fix: stops at the cause; Check or Fix still gets left out on some questions.
Next session: write the truncate path and the zombie check from memory, then cold
  questions on load, OOM and throttling, then teach namespaces.
```

## Review list (cover the right side, answer aloud)

| Prompt | Answer |
| --- | --- |
| What is load? | `r` + `b`: running + queued for CPU + blocked (`D`). Windows are 1, 5, 15 min |
| High load, idle CPU, local disks idle, `df` hangs | Hung NFS. Check: `ps -eo state,pid,wchan:32,cmd \| awk '$1=="D"'`. Fix: stop the cron job, `umount -f -l`, restore the NFS server |
| Prove it was the OOM killer | `dmesg -T \| grep -i 'killed process'` |
| OOM killed `mongod`, who caused it? | Maybe not `mongod`: the biggest is killed, so look for what was growing. Cap the leaker with `MemoryMax=` |
| `df` 100%, `du` small | A **deleted** file still open. `lsof +L1`, then `truncate -s 0 /proc/<PID>/fd/<FD>`. Permanent: logrotate `postrotate` or `copytruncate` |
| No space left, but `df -h` has room | Out of inodes. `df -i`. Find them: `sudo du --inodes -x / \| sort -n \| tail`. Delete the small files, then expire them automatically |
| 400 zombies | Already dead, so `kill -9` does nothing. `ps -eo pid,ppid,state,cmd \| awk '$3=="Z"'`, read `PPID`, restart the parent. PID 1 then reaps them. For good: the parent must call `wait()` |
| p99 spikes, low average CPU | Throttling. `nr_throttled` in `cpu.stat`. Raise or remove the CPU limit, or run fewer threads |

## Signals and kills

Exit code = 128 + signal. SIGTERM is 15 (143). SIGKILL is 9 (137).

| Your app is | Handler? | On SIGTERM | Usual exit code |
| --- | --- | --- | --- |
| Normal process | Yes | Cleans up, exits | 0 (the app chooses) |
| Normal process | No | Dies immediately, no cleanup | 143 |
| PID 1 | Yes | Cleans up, exits | 0 (the app chooses) |
| PID 1 | **No** | **Nothing**, then SIGKILL after the grace period | 137 |
| Child of `tini` | Yes | `tini` passes it on, app cleans up | 0 (the app chooses) |
| Child of `tini` | No | `tini` passes it on, app dies immediately | 143 |

- Grace period: Docker 10 s, Kubernetes 30 s. Cleanup that takes longer still ends in SIGKILL.
- SIGKILL can't be caught, so there is no cleanup and no last log line.
- `CMD python app.py` can make `/bin/sh` PID 1, and it doesn't pass SIGTERM on. Use `CMD ["python", "app.py"]` or `exec`.
- A start script whose last line is `python app.py` keeps `sh` as PID 1. `exec python app.py` replaces `sh`, so python is PID 1. Check: `docker exec <container> ps -ef`.
- When PID 1 exits, everything else in the container is killed.
- `Z` is already dead: deal with the parent. `D` is stuck on I/O: fix the I/O.

**Say it:** "SIGTERM asks and SIGKILL forces. With a handler, the app exits cleanly. Without one, a normal process dies immediately, but PID 1 ignores it, so Docker waits 10 seconds and sends SIGKILL, which gives 137. The fix is a SIGTERM handler, plus `tini` if the app shouldn't be PID 1."
