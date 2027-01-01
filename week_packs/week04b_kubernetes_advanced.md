# WEEK PACK — Week 4b: Advanced Kubernetes

Infra layer: control plane failures, admission webhooks, Service networking, zone spreading, storage and StatefulSets, node failure, upgrades, multi-cluster · Design: a 30-cluster fleet · Story: when the control layer failed

**Rule for this file:** answer everything cold first. All answers are in the **ANSWER KEY** at the bottom.

**Do Week 4 first.** This pack doesn't repeat it. Related topics live elsewhere: CRDs, controllers and finalizers in Week 10 · RBAC, network policy and pod security in Week 11 · etcd and Raft in Week 7 · cloud identity for pods in Week 9.

There's no lab: everything here is questions and drills, and nothing needs installing.

---

## 0. Plan

| Session | Do |
| --- | --- |
| 1 | §1 starred questions cold, then K1 only for what you missed |
| 2 | §1 the rest · §2 failure modes |
| 3 | §3 drills 1–2 · §5 teach-backs, recorded |
| 4 | §3 drills 3–4 · §4 flashcards |
| 5 | §6 design, your drawing first · §7 story |

**Short on time?** Do the 8 starred questions and Drills 1 and 2.

---

## 1. Interview questions (60 seconds each, aloud)

★ = the 8 to learn first.

### Control plane

1. ★ The API server is down for 10 minutes. What keeps working, and what stops?
2. A 3-node etcd cluster loses 2 nodes. What happens to the cluster, and how do you recover? What is *not* in an etcd snapshot?
3. ★ An admission webhook can take down a whole cluster. How, and how do you run one safely?
4. Two controllers update the same object at once. What stops them overwriting each other? What does server-side apply add?
5. What happens inside a controller between "an object changed" and "the fix is applied"? Why run two replicas if only one works?
6. ★ How do you upgrade a cluster by one minor version with no downtime? Give the order.
7. One badly written client is slowing down the API server for everyone. How do you find it and contain it?

### Networking

8. ★ Trace a packet from pod A to a Service to pod B on another node.
9. kube-proxy modes: iptables, IPVS, nftables. Which would you pick today? What changes with eBPF?
10. `externalTrafficPolicy: Cluster` vs `Local`. What do you gain and lose?
11. Gateway API vs Ingress. Your company still runs Ingress NGINX: what do you say?

### Scheduling and scaling

12. ★ How do you keep 6 replicas spread across 3 zones? Why might they still end up uneven a week later?
13. What is preemption? Does a PodDisruptionBudget stop it?
14. ★ Traffic triples in one minute. The HPA reacts, but users see errors for 4 minutes. Where does the time go, and how do you shorten it?
15. Can you use an HPA and a VPA on the same Deployment? Can you resize a pod without restarting it?

### State, nodes and fleets

16. ★ A node loses power. Give the timeline for its Deployment pods. What's different for a StatefulSet pod?
17. A pod with a volume is `Pending` even though other zones have room. Why, and which StorageClass setting helps?
18. A node is `NotReady`. What are your first five checks?
19. ★ Would you run MongoDB on Kubernetes or on VMs? Defend it.
20. One big cluster or many small ones?

---

## 2. Failure modes: fill in cause and first check

| Symptom | Cause? | First check? |
| --- | --- | --- |
| `failed calling webhook … context deadline exceeded` | | |
| `Multi-Attach error for volume` | | |
| `volume node affinity conflict` | | |
| `etcdserver: mvcc: database space exceeded` | | |
| `the object has been modified; please apply your changes to the latest version` | | |
| Node flips between Ready and NotReady, `PLEG is not healthy` | | |
| The load balancer marks most nodes unhealthy, but the service works | | |
| All 6 replicas are in one zone | | |

---

## 3. Troubleshooting drills (symptoms only)

Say **Cause, Check, Fix, Prevent** for each. 8 minutes, aloud.

**Drill 1: nothing new will start**
> At 14:05 someone drains one node for maintenance. At 14:10, every deploy in every namespace is stuck. No new pods appear at all: they aren't `Pending`, they don't exist. Pods that were already running are fine.

**Drill 2: the database pod that won't come back**
> A node died at 03:00. By 03:06, the Deployment pods that were on it were running elsewhere. At 03:40, `mongo-1` from a StatefulSet still shows `Terminating`, and no replacement exists.

**Drill 3: more pods, no relief**
> A gRPC service is overloaded. The HPA scales it from 4 pods to 12. All 12 are Ready. An hour later, the original 4 are still at 95% CPU, and the 8 new ones are almost idle.

**Drill 4: the slow cluster**
> `kubectl get pods` takes 20 seconds, and some calls return `429 Too Many Requests`. Deploys are slow in every namespace. It began an hour ago, just after a team rolled out a new monitoring agent to all 400 nodes.

---

## 4. Flashcards

| # | Type | Front |
| --- | --- | --- |
| 1 | Explain | API server down: what still works |
| 2 | Explain | Webhook `failurePolicy`: `Fail` vs `Ignore` |
| 3 | Explain | Upgrade order and allowed version skew |
| 4 | Explain | The dead node timeline, with numbers |
| 5 | Explain | Why a StatefulSet pod isn't replaced when its node dies |
| 6 | Explain | `externalTrafficPolicy`: `Cluster` vs `Local` |
| 7 | Explain | Why gRPC doesn't balance through a ClusterIP Service |
| 8 | Command | List every admission webhook in the cluster |
| 9 | Command | Tell Kubernetes that a dead node really is off, so its volumes detach |
| 10 | Template | A topology spread constraint across zones |

---

## 5. Teach-back prompts (2 minutes each, recorded)

1. **A packet's trip** from pod A, through a Service, to pod B on another node.
2. **A node dies at 3 a.m.:** the next 10 minutes, for a stateless app and for a database.
3. **How one webhook can stop a cluster,** and the four settings that prevent it.

---

## 6. Design prompt: a fleet of clusters

> Your company runs 30 Kubernetes clusters in 3 regions for 40 teams. Each was built by hand, they're on four different versions, and an upgrade takes a quarter. Design how you build, upgrade and fail over this fleet. Losing one region must not take down customer-facing services. Your team has 6 people.

45 minutes, six steps (**R**eal **A**pps **D**eserve **D**eep **F**ailure **T**ests). Your page must show: how a cluster is created, where its configuration lives, how an upgrade moves through the fleet and what stops it, how traffic leaves a failed region, and where the data is.

Draw yours first, then open K6.

---

## 7. Story scaffold: when the control layer failed (your facts only; blanks stay blank)

A time when the system that *manages* your servers or jobs broke, rather than the workload itself.

| Beat | Fill in |
| --- | --- |
| Situation: what failed, and what kept running without it | ______ |
| My decision | ______ |
| Tradeoff | ______ |
| Number: duration, servers or jobs affected | ______ |
| Lesson | ______ |

Probes: How did you know what was still safe? What did you stop people from doing? What did you change so it can't happen again?

---
---

# ANSWER KEY

## K1. Interview questions

### Control plane

1. **Running pods keep running.** The kubelet still restarts crashed containers, and existing Service routing still works. **Everything that changes stops:** deploys, autoscaling, rescheduling, endpoint updates, `kubectl`. So a pod that dies can keep receiving traffic.
2. 1 of 3 has no majority, so **no writes**: the same effect as the API server being down. Bring one member back, or stop the API servers and restore a snapshot into a new cluster. A snapshot holds Kubernetes **objects only**: no volume data, no images, and nothing created after it was taken.
3. The API server calls the webhook before it saves an object. With `failurePolicy: Fail` (the default), a dead webhook means **every matching request is rejected**. Run it safely: 2+ replicas with a PodDisruptionBudget, skip its own namespace and `kube-system`, a short timeout (the default is 10 s), and `Ignore` unless it's a security rule.
4. Every object has a `resourceVersion`. Writing with an old one returns **409 Conflict**: read again and retry. **Server-side apply** also records which manager owns each **field**, so an HPA can own `replicas` while Git owns the rest.
5. Watch → local cache → queue → **reconcile**: compare desired with actual, then fix the difference. It must be safe to run twice, because the same object can be queued again. Two replicas with **leader election** (a Lease object): one works, and the other takes over if it dies.
6. **Control plane first, then nodes. One minor version at a time.**
   1. Check for removed APIs and that add-ons support the new version.
   2. Back up etcd if you run it yourself.
   3. API server → controller manager and scheduler → nodes. Kubelets may be up to **3 minor versions older** than the API server, never newer.
   4. Nodes: add new ones, then cordon and drain the old ones. PodDisruptionBudgets keep apps up.
   - **Trap:** you can't roll the control plane back easily, so test on a staging cluster first.
7. Look at API server request metrics by verb and resource, then the audit log for the user or user agent. It's usually repeated **LIST** calls for all pods. Contain it with **API Priority and Fairness**: put that client in its own small queue. Fix the client: **watch** instead of list, and filter to its own node.

### Networking

8. DNS gives the Service's **ClusterIP**, which no machine actually owns. On pod A's **own node**, kube-proxy's rules rewrite the destination to one ready pod's IP (DNAT). The **CNI** network carries it to pod B's node. The reply comes back, and conntrack reverses the rewrite. Backend choice happens **once per connection**.
9. **nftables** on a recent kernel (5.13+) if your CNI supports it. It's been stable since 1.33. iptables is still the default. **IPVS has been deprecated since 1.35**, so don't start with it. eBPF (such as Cilium) can replace kube-proxy completely and adds better visibility, but it's one more system to understand.
10. **`Cluster`** (default): any node accepts and forwards, so load is even, but there's an extra hop and the client IP is lost. **`Local`**: only nodes with a ready pod accept, so the client IP is kept with no extra hop, but load can be uneven.
11. Ingress covers basic host and path routing, and everything else is vendor annotations. Gateway API makes traffic splitting, header matching and gRPC standard, and splits ownership: the platform team owns the **Gateway**, app teams own their **Routes**. **Ingress NGINX was retired in March 2026 and gets no security fixes.** Say: list what uses it, pick a Gateway API implementation, run both, and move traffic service by service.

### Scheduling and scaling

12. **Topology spread constraint** on the zone label with `maxSkew: 1`. `DoNotSchedule` is strict, `ScheduleAnyway` is a preference. It's checked **only when a pod is scheduled**, so scale-downs and node failures leave it uneven. Nothing moves running pods: restart the rollout or run the descheduler.
13. A high-priority pod that doesn't fit makes the scheduler evict lower-priority pods. It tries to respect PodDisruptionBudgets, but **doesn't guarantee it**.
14. Metrics delay → HPA decision → **no room, so a new node boots (usually the longest part)** → image pull → app start → readiness. Shorten it: keep spare room with **low-priority placeholder pods** that get evicted instantly, raise `minReplicas`, lower the target, scale on requests or queue length, and use smaller images.
15. Not both on CPU or memory: they fight. Use the HPA on a custom metric and the VPA on resources, or the VPA in recommendation mode only. **In-place resize has been stable since 1.35**: CPU usually changes without a restart. Memory often needs one, because many apps can't adjust while running.

### State, nodes and fleets

16. The kubelet renews a Lease every **10 s**. After about **50 s** of silence (40 s on older versions) the node is `NotReady` and its pods leave the Services. After **5 more minutes** (the default toleration) its pods are marked for deletion, and the Deployment creates new ones. **Total: about 6 minutes.** A **StatefulSet pod stays `Terminating`**, because Kubernetes can't prove it stopped, and two copies of one database member could corrupt data.
17. A cloud disk lives in **one zone**, so the pod must run there, and that zone is full. `volumeBindingMode: WaitForFirstConsumer` creates the disk only after the pod has a zone. It helps new volumes, not existing ones.
18. `kubectl describe node` (Conditions, last heartbeat) → is the machine up and reachable → `systemctl status kubelet` and `journalctl -u kubelet` → container runtime (`crictl ps`) → disk, memory and process count. If **many** nodes fail at once, suspect the network or the control plane instead.
19. Either is defensible. What counts is the reasoning:
   - **VMs:** your automation already works, you need stable disks and little noise, and the team knows how to debug it at 3 a.m.
   - **Kubernetes:** many small databases, teams want self-service, and a **mature operator** handles failover, backups and upgrades.
   - **Needed on Kubernetes:** one member per zone, a PodDisruptionBudget, memory request = limit, and tested restores.
   - Then your own fleet's numbers: ______
20. **Few big:** cheaper, less to upgrade, but one mistake hits everyone. **Many small:** small blast radius, but more cost and work. **Answer:** a few per region, split by environment and risk, built from one template. Add clusters for blast radius, not one per team.

## K2. Failure modes

| Symptom | Cause | First check |
| --- | --- | --- |
| `failed calling webhook` | webhook pods down or unreachable, `failurePolicy: Fail` | the pods and endpoints behind the webhook's Service |
| `Multi-Attach error` | the disk is still attached to the old node | `kubectl get volumeattachments` |
| `volume node affinity conflict` | the disk is in a different zone from the free nodes | the volume's zone: `kubectl describe pv` |
| `database space exceeded` | etcd hit its size limit (2 GB by default) and refuses writes | `etcdctl endpoint status -w table`, then compact, defragment, clear the alarm |
| `the object has been modified` | someone else wrote first (409) | normal if rare: read again and retry |
| `PLEG is not healthy` | the container runtime is too slow: too many containers, or a slow disk | `journalctl -u kubelet`, `crictl ps` timing, disk I/O |
| Most nodes unhealthy in the load balancer | `externalTrafficPolicy: Local`: nodes with no pod fail on purpose | which nodes run the pods |
| All replicas in one zone | no spread rule, or it was `ScheduleAnyway` | `kubectl get pods -o wide`, then the pod spec |

## K3. Drills

**Drill 1**
- **Cause:** the policy webhook's only pod was on the drained node. With `failurePolicy: Fail`, every new pod is rejected, **including the webhook's own replacement**. That's a deadlock.
- **Check:** `kubectl describe rs <rs>` shows `failed calling webhook`. That explains why the pods don't exist at all. Then list the webhooks: `kubectl get validatingwebhookconfigurations,mutatingwebhookconfigurations`.
- **Fix:** save the configuration, then set its `failurePolicy` to `Ignore` or delete it. Wait for the webhook pod to start, then restore it. Say aloud that policy checks are **off** during this window.
- **Prevent:** 2+ replicas on different nodes, a PodDisruptionBudget, and exclude its own namespace.

**Drill 2**
- **Cause:** the kubelet is dead, so nobody can confirm that `mongo-1` stopped. A StatefulSet never runs two pods with the same name, and the disk is still attached to the dead node.
- **Check:** `kubectl get node`, `kubectl get volumeattachments`, and the **cloud console: is the VM really off?**
- **Fix:** only once it's confirmed off: `kubectl taint nodes <node> node.kubernetes.io/out-of-service=nodeshutdown:NoExecute`. That removes the pod and detaches the disk. Remove the taint when the node returns. If the VM is gone for good, delete the Node object.
- **Never** force-delete first: if the node is only cut off from the network, you get two copies writing.
- **Prevent:** replica set members in different zones, so losing one doesn't stop the database.

**Drill 3**
- **Cause:** a ClusterIP Service picks a pod **once per connection**. gRPC keeps one long-lived HTTP/2 connection, so clients stay on the original 4.
- **Check:** request rate per pod, and how long the connections have been open.
- **Fix:** client-side round-robin with a **headless** Service, or an L7 proxy or service mesh that balances each request.
- **Quick relief:** set a maximum connection age on the server, so clients reconnect and spread out.

**Drill 4**
- **Cause:** 400 agents each LIST every pod in the cluster every few seconds.
- **Check:** API server request metrics by verb and resource, then the audit log for the agent's service account.
- **Fix:** roll the agent back first (stabilize). Then give its service account a small API Priority and Fairness queue.
- **Prevent:** agents use a **watch** filtered to their own node (`spec.nodeName`), and anything that runs on every node is tested at scale and rolled out gradually.

## K4. Flashcard backs

1. Running pods, container restarts and existing routing. Nothing that needs a change.
2. `Fail`: webhook down = requests rejected (safe policy, risky uptime). `Ignore`: webhook down = requests allowed, unchecked.
3. API server → controller manager and scheduler → kubelets. One minor version at a time. Kubelets up to 3 older, never newer.
4. 10 s heartbeats → ~50 s to `NotReady` → 5 min → pods replaced. About 6 minutes in total.
5. Kubernetes can't prove the old pod stopped, and two copies could corrupt data.
6. `Cluster`: even load, client IP lost. `Local`: client IP kept, load can be uneven.
7. The Service balances connections, and gRPC keeps one open.
8. `kubectl get validatingwebhookconfigurations,mutatingwebhookconfigurations`
9. `kubectl taint nodes <node> node.kubernetes.io/out-of-service=nodeshutdown:NoExecute`, only after confirming it's off.
10. In the pod spec:

```yaml
topologySpreadConstraints:
- maxSkew: 1
  topologyKey: topology.kubernetes.io/zone
  whenUnsatisfiable: DoNotSchedule
  labelSelector:
    matchLabels: {app: web}
```

## K5. Teach-back must-hit points

1. DNS → ClusterIP is virtual → rewritten on the **source** node → CNI carries it → conntrack reverses it → chosen once per connection.
2. 10 s, 50 s, 5 min · Services drop the pods at ~50 s, replacements come at ~6 min · a StatefulSet waits for a human or for the node to be deleted · confirm it's off before you force anything.
3. It sits in front of every write · dead + `Fail` = nothing new starts · 2+ replicas, skip its own namespace, short timeout, `Ignore` where you can.

## K6. Design outline: a fleet of clusters

- **Requirements.** What does "survive losing a region" mean per service: seconds or hours, and how much data can be lost? Most internal services don't need it. Target: every cluster upgraded within weeks, not a quarter.
- **API.** One small record per cluster in Git: region, environment, version, size, owner. Teams deploy to an **environment**, not to a named cluster.
- **Data.** Git is the source of truth. Terraform or Cluster API builds the cluster, and a GitOps agent installs the add-ons. Clusters are **replaceable**: customer data lives in databases with cross-region replication, not only inside a cluster.
- **Deep dive: upgrades.** Waves: staging → one low-risk production cluster → one region at a time. Between waves, wait and check SLOs, pending pods and API errors. A failed check stops the rollout automatically. For risky upgrades, build a new cluster beside the old one and move traffic.
- **Failures.** Region lost → health-checked DNS or a global load balancer moves traffic, and the other regions need **spare capacity already running**: with 3 regions, each stays below about 65% so two can carry everything. Bad add-on → the waves limit it. Git or the GitOps agent down → running clusters carry on.
- **Tradeoffs.** Fewer, bigger clusters vs blast radius · in-place upgrades (cheap) vs new clusters (safe, easy to go back) · active-active (fast failover, harder data) vs standby (simpler, slower). With 6 people, standardize on one template before adding anything clever.

## K7. Story rubric

Strong: you separate "can't make changes" from "customers are down" · you name what you froze · one number · a prevention step that exists today. Weak: a list of commands, or no decision of your own.

## Sources for the version-specific facts (checked Dec 31, 2026)

[Version skew policy](https://kubernetes.io/releases/version-skew-policy/) · [kube-proxy modes](https://kubernetes.io/docs/reference/networking/virtual-ips/) · [Ingress NGINX retirement](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/) · [Node status and heartbeats](https://kubernetes.io/docs/reference/node/node-status/) · [Node shutdowns and the out-of-service taint](https://kubernetes.io/docs/concepts/cluster-administration/node-shutdown/) · [In-place pod resize](https://kubernetes.io/blog/2025/12/19/kubernetes-v1-35-in-place-pod-resize-ga/) · [Webhook good practices](https://kubernetes.io/docs/concepts/cluster-administration/admission-webhooks-good-practices/)
