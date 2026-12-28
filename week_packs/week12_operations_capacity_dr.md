# WEEK PACK — Week 12: Running it: incidents, capacity, disaster recovery, final mocks

Infra layer: incident command, on-call, postmortems, capacity planning, load testing, disaster recovery, toil, safe change · Script: turn an alert storm into a few pages · Design: disaster recovery for a payments platform · Story: failure, conflict and influence · Ends with: the **final gate**

**Rule for this file:** do every section cold first. Every answer, note, hint and reference is in the **ANSWER KEY** at the bottom. Don't scroll down until you've attempted the section.

Lab files: `week_packs/week12_lab/`. Labs 1 and 2 need only Python 3 and were run on macOS with Python 3.13: the numbers in K3 are what I saw. Lab 3 is a tabletop exercise.

---

## 0. This week's plan

Reviews first every morning, then the day's row. Days are a sequence, not calendar dates.

| Day | Do |
| --- | --- |
| **Mon** | §2 questions cold, then K2 only for what you missed (45) · §3 Labs 1–2 (30) |
| **Tue** | §3 Lab 3 game day (45) · §5 teach-backs, recorded (25) |
| **Wed** | §1 scripting exercise (35) · §6 Drills 1–2 (60) |
| **Thu** | §7 design, your drawing first (45), then K7 · §8 stories (30) |
| **Fri** | Full mock 1 (75) · debrief (45) |
| **Sat** | Full mock 2, ideally with a person (75) · **final gate** (below) |
| **Sun** | All twelve cheat sheets, one pass, no notes · rest |

**Final gate.** Pass every line:

| # | Line | Result |
| --- | --- | --- |
| 1 | Any three scripting exercises, from the stub, 35 minutes each, tests green | ☐ |
| 2 | One unseen design in 45 minutes: all six steps, numbers, three failure modes | ☐ |
| 3 | Three unseen drills, one each from Kubernetes, network, database: ≥ 3 on the six-step routine | ☐ |
| 4 | Five random "explain" cards from five different weeks, 2 minutes each | ☐ |
| 5 | Six stories, 2 minutes each, every number defensible | ☐ |
| 6 | Mock average ≥ 3.0 over the last two mocks | ☐ |

---

## 1. Practical scripting: turn an alert storm into a few pages

**Exercise:** `scripting/ex12_alertgroup.py` · tests: `scripting/tests/test_ex12.py` · 35 minutes, standard library only.

**Why it's in this week:** grouping, repeat intervals and inhibition are how on-call stays survivable. Write it once and you can explain any Alertmanager config.

Answer aloud afterwards:
- What do you lose if this process restarts in the middle of an incident?
- Two copies run for availability. How do you avoid sending every page twice?
- Which alert would you delete rather than group?

---

## 2. Infra brief (questions cold, then K2)

1. You're paged for a major outage. What are your first five minutes?
2. What does an incident commander do, and what must they not do?
3. Mitigate or find the root cause: which comes first, and what are the usual quick mitigations?
4. What makes a postmortem useful? What makes one useless?
5. State Little's law and use it: 200 requests a second, 300 ms each. How many are in flight?
6. Why does latency explode near full utilisation instead of growing evenly?
7. How do you plan capacity for a launch that will bring 3× the traffic?
8. Open-loop vs closed-loop load tests: why does the difference hide outages?
9. Why is a replica not a backup? Why is a backup not a recovery plan?
10. How do you run a DR test that means something?
11. What is toil, and how do you argue for time to remove it?
12. What makes a change safe? Name five properties.
13. What is a healthy on-call rotation, in numbers?

**Failure modes: fill in cause and first action**

| Symptom | Cause? | First action? |
| --- | --- | --- |
| Six people debug, nobody decides | | |
| The fix worked, then the site fell over again as traffic came back | | |
| The status page is green while customers complain | | |
| The same incident for the third time this quarter | | |
| Failover worked, but the service in the second region can't start | | |
| Autoscaling is on, and it's still overloaded for 6 minutes | | |

---

## 3. Hands-on lab

### Lab 1: find the knee (15 min, Python only)

`server.py` is a service with a hard limit: 4 workers, 50 ms each. `load.py` sends at a fixed rate, whether or not answers come back.

**First, on paper:** what is its maximum throughput? How many requests are in flight at 40 a second? What will p99 be at 60, 76 and 100 a second?

```bash
cd ~/"Platform Prep"/week_packs/week12_lab
python3 server.py                                             # terminal 1
for r in 20 40 60 76 100; do python3 load.py $r 5; done       # terminal 2, about 30 s
```
Draw latency against load. Mark where you'd alert, and where you'd want autoscaling to have *finished*.

### Lab 2: shed load, then add capacity (15 min)

```bash
QUEUE_MAX=8 python3 server.py                                 # terminal 1, after Ctrl-C
python3 load.py 100 5; python3 load.py 160 5                  # terminal 2
WORKERS=8 python3 server.py                                   # terminal 1, after Ctrl-C
python3 load.py 100 5                                         # terminal 2
```
Compare p99 at 100 a second: unbounded, bounded, doubled. Goodput is the same in the first two. So what did the bounded queue buy, and who pays for it?

### Lab 3: game day (45 min, with a friend, or aloud with me)

Pick one scenario. One person knows it (K3), and the other is on call. Use a real clock and write a timeline as you go.

- **A.** The primary database of your most important service is gone. Restore service. Say the RPO and RTO you achieved.
- **B.** A certificate expires in 40 minutes, and the automation that renews it has failed.
- **C.** A zone goes dark at peak, during a deploy.

Every 10 minutes, stop and give the status update out loud: impact, what we know, what we're doing, next update.

---

## 4. Flashcards

| # | Type | Front |
| --- | --- | --- |
| 1 | Explain | First five minutes of a major incident |
| 2 | Explain | Little's law, with an example |
| 3 | Explain | Why latency has a knee |
| 4 | Explain | Replica vs backup vs recovery plan |
| 5 | Explain | Four parts of a status update |
| 6 | Explain | Contributing factors vs "root cause" |
| 7 | Explain | Metastable failure: the trigger is gone, and it's still down. Why? |
| 8 | Explain | Toil: definition, and one honest way to measure it |
| 9 | Command | Kubernetes: undo the last deploy, take a node out, stop autoscaling from fighting you |
| 10 | Command | See what changed in the last hour: cluster, Git, cloud |

---

## 5. Teach-back prompts (2 minutes each, recorded)

1. **Your incident process**, from page to postmortem, naming the roles.
2. **Capacity plan for a 3× launch**, with numbers you make up and then defend.
3. **How you'd test disaster recovery** without scaring the business.
4. **Error budgets as a way to say no** (Week 6), told to a product manager.

---

## 6. Troubleshooting drills (symptoms only)

**Drill 1: it won't come back**
> A cache cluster was restarted at 11:00 and was healthy by 11:03. At 11:30 the site is still down. API servers show 100% of threads busy, the database is at 100% CPU, and the cache hit ratio is 4% (normally 96%). Traffic is normal. Clients retry three times.

**Drill 2: the slow leak**
> For three weeks, p99 of the search service has crept from 180 ms to 420 ms. No single deploy matches it. Restarting pods helps for about a day. No alert has fired. The team asks for double the replicas.

---

## 7. Design prompt: disaster recovery for a payments platform

> A payments platform runs in one region: 25 services on Kubernetes, one PostgreSQL primary with a standby in another zone, one Kafka cluster, a secret manager and a CI/CD system. The business wants to survive the loss of the region with **RTO 30 minutes and RPO 1 minute**. No payment may be lost or charged twice. The budget may rise by at most 40%.

45 minutes, six steps. Your page must show: what runs in the second region before the disaster, how the data gets there, the **order** of the failover, who decides and on what signal, how you fail *back*, and how you test it every quarter.

---

## 8. Stories: the ones every loop asks for (your facts only; blanks stay blank)

| Question | Which event? | My decision | Number | Lesson |
| --- | --- | --- | --- | --- |
| An incident you led | ______ | ______ | ______ | ______ |
| A mistake you made in production | ______ | ______ | ______ | ______ |
| You disagreed with a senior person | ______ | ______ | ______ | ______ |
| You got another team to change something | ______ | ______ | ______ | ______ |
| You removed toil | ______ | ______ | ______ | ______ |
| You said no | ______ | ______ | ______ | ______ |

**Questions to ask them:** What did the last serious incident teach you? How does the platform team decide what to build? What share of on-call pages needs no action? What would you want me to have fixed after six months?

---
---

# ANSWER KEY

## K2. Infra brief

1. Acknowledge · confirm the impact yourself (which users, how bad, since when) · declare an incident and name the commander · look at **what changed** · mitigate. Say the severity out loud, and err on the high side.
2. Coordinates: sets priorities, assigns owners, decides, keeps the timeline and the updates going. Must not debug. If the commander is typing commands, nobody is commanding.
3. Mitigation. Roll back, turn off the flag, shift traffic, scale out, shed load, fail over. Save evidence first if that takes seconds (a heap dump, logs of one bad pod).
4. Useful: a timeline, impact in numbers, several contributing factors, why detection took as long as it did, and a few actions with owners and dates that actually ship. Useless: "human error", 25 action items, blame, written six weeks later.
5. In flight = arrival rate × time in the system. 200 × 0.3 = **60**. With 10 workers per pod, that's 6 pods with no headroom at all.
6. Requests arrive in bursts. Near 100% there's no idle time to absorb a burst, so queues form and don't drain. For a simple queue, waiting grows with ρ / (1 − ρ): at 50% it's 1×, at 90% it's 9×, at 99% it's 99×.
7. Find the real bottleneck with a load test at today's scale → multiply per tier (the database rarely scales like the pods do) → add N+1 and burst headroom → check quotas, IP addresses, connection limits and partners' rate limits → pre-scale → rehearse at 3× → a plan for shedding load if it's 5×.
8. Closed loop: each simulated user waits for the answer before sending again, so a slow server *lowers* the load. Real users arrive anyway. Closed-loop tests hide the knee.
9. A replica copies your mistake within a second. A backup says nothing about how long a restore takes, in what order, with which credentials, or whether the restored system works.
10. Real failover of a real service, on a planned date, by people who didn't write the runbook, with RTO and RPO measured, and then failing back. Start small: restore one database every week, automatically.
11. Manual, repetitive, automatable work that grows with the service and leaves nothing lasting behind. Argue with hours per month × people, and with the incidents it causes. Google's SRE book suggests a ceiling of 50% of time.
12. Small · reversible · gradual, with a health gate · observable (you know within minutes) · announced and recorded. Also: tested where it matters, and not before a weekend.
13. At least 6–8 people for one site, no more than about 2 incidents per shift, nearly every page needs action, handover in writing, time back after a bad night. If you don't get those, fix the alerts before hiring.

**Failure modes**

| Symptom | Cause | First action |
| --- | --- | --- |
| Nobody decides | no commander | name one, now, out loud |
| It falls over again | cold caches, retries and queued work hit at once | let traffic back in steps; cap retries |
| Green status page | internal checks don't measure what users do | probe from outside, along the user's journey |
| Third time | actions from the postmortem never shipped | make them compete in the normal backlog, with an owner and a date |
| Second region can't start | a hidden dependency on the first: secrets, images, DNS, identity | list and test start-up dependencies |
| Overloaded despite autoscaling | metric delay + scale-up time + node start + warm-up | headroom for those minutes; scale on a leading signal |

## K3. Lab: what I saw

**Lab 1** (4 workers × 50 ms = 80 a second in theory; about 74 measured, because each `sleep` takes a little longer and there's HTTP overhead):

| Offered | Goodput | p50 | p99 | In flight |
| --- | --- | --- | --- | --- |
| 20/s | 20 | 55 ms | 57 ms | 1.1 |
| 40/s | 40 | 55 ms | 57 ms | 2.2 |
| 60/s | 60 | 55 ms | 57 ms | 3.3 |
| 76/s | 74 | 102 ms | 160 ms | 7.8 |
| 100/s | 74 | 903 ms | 1,752 ms | 67 |

Flat, and then a wall: 60 a second looks perfect at about 80% of what it can do. Above capacity, latency has no steady value; it grows for as long as the test runs. In flight = goodput × latency in every row: that's Little's law. This load is evenly spaced. Real traffic is bursty, so the knee comes earlier. Alert on saturation around 60–70%, not on latency.

**Lab 2.** Bounded at 8 waiting, 100 a second: goodput 74, p99 **255 ms**, 121 instant 503s out of 500. At 160: still 74 and p99 261 ms. With 8 workers: p99 57 ms, no errors. The bounded queue doesn't add capacity. It keeps the answers you *do* give fast, so they're still useful, and it tells the rest immediately. The clients that got a 503 pay, and they must back off (Week 6), or their retries become the new load.

**Lab 3, scenario cards (only for the person running it):**
- **A.** The standby is 40 seconds behind. The newest backup is 9 hours old, and the restore runbook names a bucket that was renamed. *Look for:* promote the standby, state the 40-second loss, fence off the old primary, tell the business which transactions to check.
- **B.** The renewal fails because a DNS credential was rotated yesterday. *Look for:* two tracks at once (fix automation, issue by hand), a clear decision time at 15 minutes left, checking *every* place that serves the certificate, and an expiry alert at 21 days afterwards.
- **C.** The rollout has replaced half of the pods. The remaining zones have 20% headroom, and they need 50%. *Look for:* freeze the deploy, shed the least important traffic, scale out, and don't roll back in the middle of a capacity shortage without thinking.

## K4. Flashcard backs

1. Acknowledge, confirm impact, declare and name a commander, what changed, mitigate.
2. In flight = rate × time. 200/s × 0.3 s = 60.
3. Bursts have no idle time to be absorbed in; waiting grows with ρ / (1 − ρ).
4. A replica protects against losing hardware. A backup protects against mistakes and corruption. A plan, rehearsed, gives you the time.
5. Impact · what we know · what we're doing · when the next update comes.
6. Several things had to line up: the trigger, the missing guard, the slow detection. Fixing only the trigger leaves the other two.
7. A feedback loop keeps the overload going without the trigger: retries, cold caches, queues full of work whose clients have left. Break the loop: cut the load well below normal, then ramp up.
8. Manual, repetitive, no lasting value. Log it for two weeks: task, minutes, how often.
9. `kubectl rollout undo deploy/X` · `kubectl drain NODE --ignore-daemonsets --delete-emptydir-data` · `kubectl patch hpa X -p '{"spec":{"minReplicas":N}}'` (raise the floor).
10. `kubectl get events -A --sort-by=.lastTimestamp` · `kubectl rollout history deploy/X` · `git log --since='1 hour ago' --all --oneline` · CloudTrail event history filtered to write events · the feature flag tool's audit log.

## K5. Teach-back must-hit points

1. Severity levels · commander, operations, communications · mitigate first · updates on a fixed rhythm · a blameless review within a week.
2. Today's peak → bottleneck per tier → ×3 → headroom → limits outside your control → rehearsal → load shedding.
3. Restore one thing every week → fail over a small service → a full exercise once or twice a year · announced · with a stop rule · measured.
4. The budget is agreed in advance, so it isn't my opinion against yours · what happens when it's spent · what's still allowed.

## K6. Drills: interviewer sheets

**Drill 1. Facts if asked:** each cache miss costs a 200 ms database query. The API times out after 1 s and then retries 3×. Queries keep running in the database after the client gives up. Results are written to the cache only when the request succeeds in time.
**Strong answer:** a **metastable failure**: the trigger is gone, and the loop keeps itself alive. Misses overload the database → queries time out → the cache is never filled → everything keeps missing, and retries multiply it. *Stabilise:* cut the load hard at the edge (let 10–20% through), turn retries off, kill the running queries, watch the hit ratio climb, and then let traffic back in steps. Scaling the API makes it **worse**. *Prevent:* single-flight per key, a statement timeout in the database, a retry budget, a concurrency limit in front of the database, warming the cache before it takes traffic, restarting one cache node at a time.

**Drill 2. Facts if asked:** memory per pod climbs steadily, and garbage collection pauses go from 5 to 90 ms. The search index grew by 8% in that time. Traffic grew by 3%. A cache in the app has no size limit. The alert threshold is 500 ms.
**Strong answer:** "helps for a day after a restart" means state that builds up inside the process: a leak or an unbounded cache. Compare p99 with pod **age**, not with deploys. *Check:* memory by uptime, GC time, a heap comparison between a young and an old pod. *Stabilise:* a rolling restart on a schedule buys time; say that it's a crutch. *Fix:* bound the cache. *Doubling the replicas* costs money and slows the leak, nothing more. *Prevent:* alert on the trend (SLO burn over days), not only on a fixed line.

## K7. Design outline: disaster recovery

- **Requirements.** RTO 30 min, RPO 1 min, no lost or doubled payment, at most +40% cost. The first question: "RPO 1 minute" and "no payment lost" contradict each other. Resolve it: up to a minute of *database* state may be missing, and it gets rebuilt from another source, namely the payment provider's records and idempotency keys.
- **Choice.** Warm standby. Backup and restore can't make 30 minutes for the whole platform, and active-active breaks the budget and needs multi-region writes.
- **Running in region B before the disaster.** Network, a small cluster with all services at minimal size, a database replica, a Kafka mirror, replicated secrets and images, monitoring. Capacity reservations or known quotas: everybody else will fail over to region B at the same moment.
- **Data.** Asynchronous Postgres replication, with an alert when lag exceeds 30 s. WAL archive and backups in region B, in a **separate account** that production credentials can't delete. Kafka mirrored; consumers are idempotent (Week 8), because offsets won't match exactly.
- **Failover order.** 1 decide → 2 **fence** region A (block writes, revoke the database role), so it can't come back and take payments → 3 promote the replica and record the last position → 4 scale services up, database first → 5 smoke-test one real payment → 6 move DNS or the global load balancer (short TTL set in advance) → 7 reconcile the gap against the provider.
- **Who decides.** One named role, with a rule written in advance, for example "region impaired for 10 minutes and no provider estimate". The machinery is automated and the decision is human, because a false failover costs data.
- **Failing back.** It's a planned migration, not an emergency: rebuild A as a replica of B, let it catch up, switch in a quiet hour.
- **Testing.** Weekly: automatic restore with a checksum. Quarterly: a real failover with production traffic for a few hours. Measure RTO from the *decision* and from the *outage*, since both matter.
- **Hidden dependencies.** CI/CD, the identity provider, DNS control, the container registry, the runbook itself (a wiki that's hosted in region A).
- **Tradeoffs.** Asynchronous (fast, small loss) vs synchronous across regions (no loss, every payment slower, and coupled to the link) · standby size vs time to scale · automatic vs human decision.

## K8. Story rubric

The mistake story has a real mistake in it. The disagreement story gives the other side's best argument. "We" for the team, "I" for your decision. Two minutes, then stop.
