# Week 4 quiz session: Kubernetes

Last session: 2027-01-01 · Method: Jane Street `socratic-tutor` on `week_packs/week04_kubernetes.md`

## Resume block (paste into a new session after "resume from:")

```
Topic: Kubernetes                        overall: 60% (started at 36%, rollouts not tested then)
1 Pod startup, scheduling  3/5   (started at 2)
2 Crashes and exit codes   3/5   (started at 2)
3 Probes and Services      4/5   (started at 3)
4 Requests, limits, QoS    3/5   (started at 1)
5 Rollouts and drains      3/5   (not tested at the start)
6 Autoscaling (HPA)        2/5   (started at 1)
Target: 4/5 on every row. 4 needs cold answers with no hints.

Covered: Pending and requests vs usage, OOMKilled vs free node memory, readiness and
  EndpointSlices, stuck rollout, HPA <unknown>, database in the liveness probe,
  PDB blocking a drain, taint vs toleration vs affinity, CrashLoopBackOff exit 1.
Shaky: kubectl logs --previous (could not recall it), toleration vs affinity, rollback
  first, HPA with no CPU request.
Not covered yet: QoS classes, CPU throttling in Kubernetes, pod deletion and preStop,
  DNS, StatefulSets, KEDA. Advanced pack (week04b): 7 of the 8 starred
  questions taught and quizzed on 01-01; the packet path was taught, not quizzed.
Habit to fix: leaves out the Check command.
Format: interview-style scenarios only. No HPA math. Teach new topics first, then quiz.
Next session: recall the four commands below, then the shaky list cold, then the
  advanced misses below, then the packet path.
```

## Commands to know from memory

| Question | Command |
| --- | --- |
| Why did it crash? | `kubectl logs <pod> --previous` |
| Why is it Pending, not Ready, or OOMKilled? | `kubectl describe pod <pod>` |
| Undo a bad deploy | `kubectl rollout undo deployment/<name>` |
| Metrics-server broken, or a missing CPU request? | `kubectl top pods`, then `kubectl describe hpa <name>` |

## Review list (cover the right side, answer aloud)

| Prompt | Answer |
| --- | --- |
| `Insufficient cpu`, but nodes are 20% busy | The scheduler counts **requests**, not usage. `kubectl describe node` → Allocated resources. Lower the requests that are too high, or add a node |
| Exit 137, node has 20 GB free | The container hit **its own** limit. `describe` → `OOMKilled`. Heap below the limit, or raise it. A steady climb suggests a leak |
| `Running`, `0/1`, 0 restarts | Readiness is failing, so the pod gets no traffic. `describe pod` shows why |
| Rollout stuck, users fine | New pods never became Ready. **Roll back first**, then debug |
| HPA shows `<unknown>` | `kubectl top pods` fails: metrics-server. It works: no CPU request |
| Slow database, all API pods restart | The liveness probe checks the database. Liveness should only check the app itself |
| Drain hangs on a PDB, 2 replicas, minimum 2 | No pod to spare. Scale to 3, or use `maxUnavailable: 1`. Then `uncordon` |
| Keep others off a node / allow my pod / send my pod there | Taint on the node / toleration on the pod / affinity on the pod |
| `CrashLoopBackOff`, exit 1, works in staging | Production config or secret differs. `kubectl logs <pod> --previous` |

**Memory hooks:** "Pending: no node. CrashLoop: read the previous logs. 0/1: readiness." · "Request reserves, limit restrains." · "A toleration is permission, not direction." · "Restarting my app won't fix someone else's database."

## Advanced Kubernetes (week04b), first round 2027-01-01

Quizzed right after the lesson, so no levels yet. The cold recheck sets them.

| Topic | Result | Recheck |
| --- | --- | --- |
| Dead node, Deployment vs StatefulSet | Right, missed why they differ | Fixed name and disk; two copies could corrupt data |
| Webhook blocks every new pod | Right, missed why one node did it | Its only pod was on that node, so its replacement is rejected too |
| gRPC, new pods idle | Right, missed the Check | Compare connections per pod: `ss -tn state established` |
| Upgrade 1.35 to 1.37 | Right | Control plane one minor at a time. Nodes can jump, never newer than the API server |
| Slow autoscaling | Right | Keep spare nodes with a higher minimum, or placeholder pods |
| MongoDB on Kubernetes vs VMs | Good position, weak reasons | Use my own reason and number: ______ |
| Primary's node dies, pod stuck | **Missed** | MongoDB elects a new primary in about 10 to 12 s. The risk is lost redundancy, not blocked writes |
| 5 members in 2 zones | Right | Lay out 2-2-1 across three zones |
| Zone spread drifts to 4-1-1 | **Half missed** (said affinity) | Rules are checked only at scheduling. `kubectl rollout restart deployment/<name>` |
| API server down | Mostly right | Risks: a traffic spike, or a dead pod that nothing replaces |
