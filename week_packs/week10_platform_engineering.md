# WEEK PACK — Week 10: Platform engineering: self-service, GitOps, controllers

Infra layer: internal developer platforms, golden paths, platform as a product, GitOps, CRDs and controllers, templating, DORA metrics, adoption · Script: the core of a reconcile loop · Design: an internal developer platform · Story: a tool other teams chose to use

**Rule for this file:** do every section cold first. Every answer, note, hint and reference is in the **ANSWER KEY** at the bottom. Don't scroll down until you've attempted the section.

This is the week that separates "platform engineer" from "SRE" or "DevOps engineer" in an interview: your users are developers, and your product is how they ship.

Lab files: `week_packs/week10_lab/`. The lab needs Docker, kind and kubectl. It was **not** run on the machine this pack was written on, so K3 is expected output, not observed.

---

## 0. This week's plan

Reviews first every morning, then the day's row. Days are a sequence, not calendar dates.

| Day | Do |
| --- | --- |
| **Mon** | §2 questions cold, then K2 only for what you missed (45) · lab Step 0 (15) |
| **Tue** | §3 Labs 1–2 (50) |
| **Wed** | §5 teach-backs, recorded, no notes (25) · §6 Drill 1 (30) |
| **Thu** | §1 scripting exercise (35) · §3 Lab 3 (20) · §8 story (20) |
| **Fri** | §7 design, your drawing first (45), then K7 · §6 Drill 2 (30) |
| **Sat** | 75-minute mock: intro (5), unseen script (30), the platform design (30), stakeholder questions from §2b (10) · debrief (45) |
| **Sun** | Cheat sheet from memory, compared with K2 (30) |

---

## 1. Practical scripting: the core of a reconcile loop

**Exercise:** `scripting/ex10_reconcile.py` · tests: `scripting/tests/test_ex10.py` · 35 minutes, standard library only.

**Why it's in this week:** Kubernetes controllers, Argo CD and Terraform are all this function with better error handling.

Answer aloud afterwards:
- Why is a level-triggered loop (look at the state) safer than an edge-triggered one (react to the event)?
- Two controllers both want to set `replicas`. What happens, and how do you fix it?
- What stops this loop from deleting everything if `desired` comes back empty by mistake?

---

## 2. Infra brief (questions cold, then K2)

1. What is an internal developer platform, in two sentences, without naming a tool?
2. What is a golden path, and what makes it different from a mandate?
3. How do you decide what the platform team builds next?
4. Name the DORA metrics. How could a team look good on them and still be in trouble?
5. How do you measure whether a platform is working?
6. What are the four GitOps principles, in your own words?
7. How do you handle secrets in GitOps?
8. How does a change get from dev to prod in GitOps? Folders or branches per environment?
9. Someone runs `kubectl edit` in production during an incident. What happens with self-heal on, and what should the process be?
10. Helm vs Kustomize: when do you pick each?
11. What are a CRD and a controller, and when should you *not* write one?
12. Finalizers and owner references: what is each for, and what does a stuck finalizer look like?
13. How do you change an API that 200 services use?

### 2b. Stakeholder questions (one minute each)

1. A senior team refuses to use your platform. What do you do?
2. Your director asks for the platform's return on investment. What do you show?
3. Two teams need opposite things this quarter, and you can do one. How do you decide?
4. A team wants an exception to the security baseline to hit a launch date. What do you say?

**Failure modes: fill in cause and first check**

| Symptom | Cause? | First check? |
| --- | --- | --- |
| Argo CD app flips between Synced and OutOfSync all day | | |
| App is Synced but Degraded | | |
| Namespace stuck in `Terminating` | | |
| A deleted manifest is still running in the cluster | | |
| One bad commit to a shared base broke every environment | | |
| Developers open tickets for things that are self-service | | |
| The portal has 90% registered services and nobody opens it | | |

---

## 3. Hands-on lab

**Rule:** write a one-line prediction before each step.

### Step 0: cluster and Argo CD (15 min)

```bash
cd ~/"Platform Prep"/week_packs/week10_lab
kind create cluster --name idp
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl -n argocd wait --for=condition=Available deploy --all --timeout=300s
```

### Lab 1: drift, self-heal, prune (30 min)

```bash
kubectl apply -f app.yaml                                   # manual sync policy: nothing deploys yet
kubectl -n argocd get application guestbook                 # SYNC STATUS? HEALTH?
kubectl -n argocd patch application guestbook --type merge \
  -p '{"operation":{"sync":{"revision":"HEAD","syncOptions":["CreateNamespace=true"]}}}'
kubectl -n guestbook get deploy -w                          # Ctrl-C when ready

kubectl -n guestbook scale deploy guestbook-ui --replicas=4 # drift by hand
kubectl -n argocd get application guestbook                 # what changed? did anything revert?

kubectl -n argocd patch application guestbook --type merge \
  -p '{"spec":{"syncPolicy":{"automated":{"selfHeal":true,"prune":true}}}}'
kubectl -n guestbook get deploy -w                          # now what?
kubectl -n guestbook scale deploy guestbook-ui --replicas=4 # try to win
```
Then answer: how would you let an HPA own `replicas` without fighting Argo CD?

### Lab 2: an API for your developers (20 min)

`crd.yaml` defines a `WebApp`: a team states an image, a size and an owner, and nothing else.

```bash
kubectl apply -f crd.yaml
kubectl wait --for=condition=Established crd/webapps.platform.example.com
kubectl explain webapp.spec
kubectl apply -f webapp-good.yaml
kubectl apply -f webapp-bad.yaml                            # read every error
kubectl get webapps
```
Predict which fields of `webapp-bad.yaml` are rejected, and by what. Then: is anything running? Why not? Name the missing half, and list what it should create for one `WebApp`.

### Lab 3: a finalizer that never finishes (10 min)

```bash
kubectl patch webapp shop --type merge -p '{"metadata":{"finalizers":["platform.example.com/cleanup"]}}'
kubectl delete webapp shop --wait=false
kubectl get webapp shop -o jsonpath='{.metadata.deletionTimestamp} {.metadata.finalizers}{"\n"}'
```
Why doesn't it go away? What are you risking when you remove the finalizer by hand?

**Cleanup:** `kind delete cluster --name idp`

---

## 4. Flashcards

| # | Type | Front |
| --- | --- | --- |
| 1 | Explain | Golden path vs mandate |
| 2 | Explain | DORA metrics, and how to misuse them |
| 3 | Explain | GitOps: the principles, and what a rollback is |
| 4 | Explain | Level-triggered vs edge-triggered |
| 5 | Explain | Owner reference vs finalizer |
| 6 | Explain | Three ways to handle secrets in GitOps |
| 7 | Explain | Helm vs Kustomize |
| 8 | Explain | Platform success metrics that aren't vanity metrics |
| 9 | Command | A namespace is stuck in Terminating. Find what holds it |
| 10 | Command | See what a GitOps sync would change before it does |

---

## 5. Teach-back prompts (2 minutes each, recorded)

1. **What a platform team does**, explained to a finance director.
2. **From `git push` to running in production** on a platform you'd build, naming each owner.
3. **How a controller works:** watch, queue, reconcile, status, and why it's safe to run twice.
4. **Rolling out a breaking platform change** to 200 services.

---

## 6. Troubleshooting drills (symptoms only)

**Drill 1: the platform change that broke 30 teams**
> 10:00: the platform team merges a change to the shared Helm chart: "tighten default security context". By 10:20, 30 services show failing pods in staging, and 4 in production. Product teams are asking in five channels. The chart's own tests passed.

**Drill 2: nobody uses it**
> The self-service portal launched four months ago. 180 of 200 services are registered. Weekly active users: 11. Tickets to the platform team are up 15%. Leadership asks whether to stop the project.

---

## 7. Design prompt: internal developer platform

> 300 developers, 40 teams, 200 services on Kubernetes in two regions. A new service takes **3 weeks** to reach production: seven tickets across four teams. Design the platform that gets it to **one day**, with security and cost controls built in. Your team has 6 people.

45 minutes, six steps. Your page must show: the developer's view (what they write, what they see), the layers beneath it, who owns what at 3 a.m., what you build vs buy, what you ship in the first 90 days, and the numbers that prove it worked.

---

## 8. Story scaffold: a tool other teams chose to use (your facts only; blanks stay blank)

| Beat | Fill in |
| --- | --- |
| Situation: who the users were, what hurt | ______ |
| How you learned what they needed | ______ |
| My decision, and what I left out on purpose | ______ |
| Tradeoff | ______ |
| Number: adoption, time saved, tickets avoided | ______ |
| Lesson | ______ |

Probes: Who didn't adopt it, and why? How did you migrate people off the old way? What did support cost you? What would you delete from it today?

---
---

# ANSWER KEY

## K2. Infra brief

1. A set of self-service capabilities that lets product teams build, ship and run services without waiting for another team, with the organisation's standards built in. It's treated as a product: it has users, a roadmap and support.
2. The supported, easy way to do a common thing: template, pipeline, dashboards, alerts, on-call docs. People *choose* it because it's faster. Leaving it is allowed, but then you carry the extra work. Mandates are for the few rules that really aren't optional, such as security baselines.
3. Watch users work, read the tickets, measure where time goes from idea to production, then fix the biggest wait that affects the most teams. Ship a thin version to one willing team first.
4. **Deployment frequency, lead time for changes, change failure rate, time to restore a failed deployment**; newer reports add **rework rate**. A team can deploy tiny no-op changes often, or not record failures. Use them for trends within a team, never to rank people or teams.
5. Outcomes: time to first production deploy for a new service, lead time, share of deploys on the golden path **by choice**, tickets per team, developer satisfaction. Registered services and page views are vanity metrics.
6. The desired state is declarative · it's versioned and immutable · agents **pull** it automatically · agents **continuously reconcile** the actual state to it.
7. Never plain in Git. Store a *reference* (External Secrets Operator reading a cloud secret manager or Vault), or encrypt it (SOPS, Sealed Secrets). References rotate without a commit.
8. One folder or overlay per environment on one branch; promotion is a pull request that changes the image digest in the next folder. Long-lived branches per environment drift apart, and merges carry unrelated changes.
9. Self-heal reverts it, usually within seconds. Process: pause auto-sync for that one app, fix, then commit the fix and turn sync on again. Make the pause visible and time-limited.
10. Helm: packaging for others, many parameters, releases. Kustomize: your own manifests with small differences per environment, no templating. Combining them is common: render the chart, then patch it.
11. A CRD adds a type to the API, and a controller makes it real. Don't write one if a Helm chart, a Terraform module or an existing operator does it: a controller is software that you run, upgrade and get paged for.
12. **Owner reference:** when the parent goes, garbage collection removes the children. **Finalizer:** blocks deletion until a controller has cleaned up something outside, such as a cloud database. Stuck: `deletionTimestamp` is set and the object is still there, because the controller that should remove the finalizer is gone or failing.
13. Version it, add before you remove, run both, measure who still uses the old one, migrate them with automated pull requests, announce dates, then remove. The platform team does most of the migration work, not 40 product teams.

### K2b. Stakeholder answers: what a strong one contains

1. Ask what they need that's missing; they may be right. Keep the security baseline fixed and the rest optional. Win them with one painful thing you make easy. Don't escalate first.
2. Time to production before and after × number of teams, tickets avoided, incidents avoided, infrastructure saved, minus what the team costs. Say which numbers are estimates.
3. Impact × number of teams × urgency, against effort. Write the decision down, tell the losing team directly, and give them a workaround and a date.
4. Name the risk in plain words, offer a safe smaller option, and if the business accepts the risk, record an owner and an expiry date. Not a flat no, and not a silent yes.

**Failure modes**

| Symptom | Cause | First check |
| --- | --- | --- |
| Synced/OutOfSync flapping | another controller (HPA, a mutating webhook) changes a field that Git also sets | the diff in Argo CD; then remove the field or use `ignoreDifferences` |
| Synced but Degraded | Git was applied, and the app itself is unhealthy | pod events and logs: sync is not health |
| Namespace `Terminating` | a finalizer whose controller is gone, or a broken aggregated API | the namespace's `status.conditions` |
| Deleted manifest still runs | prune is off | the app's sync policy |
| One commit broke every environment | a shared base with no promotion between environments | pin the base version per environment |
| Tickets despite self-service | hard to find, or it fails without a useful message | watch three people try it |
| Full portal, no users | it lists things but does nothing people need | see Drill 2 |

## K3. Lab: expected output

- **Lab 1.** After `apply`: `OutOfSync`, `Missing`. After the sync: `Synced`, `Healthy`. After scaling by hand: `OutOfSync`, and nothing reverts, because detecting drift and fixing it are separate settings. With `selfHeal`, replicas go back within seconds, and your second attempt loses too. For an HPA: leave `replicas` out of Git, or list it under `ignoreDifferences` together with the `RespectIgnoreDifferences=true` sync option.
- **Lab 2.** The API server rejects the bad file against the CRD's schema: `size` isn't in the enum, `owner` is required, and `image` fails the validation rule about `:latest`. You wrote no code for that. Depending on the version, you may see the rule error only after the structural errors are fixed. Nothing runs: a CRD is only storage and validation. The missing controller should create a Deployment (with probes, resources and security context from `size`), a Service, an HPA, a PodDisruptionBudget, a NetworkPolicy, dashboards and alerts routed to `owner`.
- **Lab 3.** `deletionTimestamp` is set and the finalizer is still listed. Nobody runs the cleanup, so it stays forever. Removing it by hand (`--type merge -p '{"metadata":{"finalizers":null}}'`) deletes the object and may orphan whatever the cleanup was for, such as a database you keep paying for.

## K4. Flashcard backs

1. Easy and supported by choice, vs required. Keep mandates few.
2. Frequency, lead time, change failure rate, time to restore (plus rework rate). Misuse: ranking teams, targets that people game.
3. Declarative, versioned, pulled, continuously reconciled. A rollback is a `git revert`, which doesn't undo a database migration.
4. Level: compare the whole current state each time, so a missed event does no harm. Edge: act on each event, so a lost one means permanent drift.
5. Cascading deletion inside the cluster, vs a hook for cleanup before deletion.
6. External Secrets, SOPS, Sealed Secrets.
7. Package with parameters vs patch your own YAML.
8. Time to first deploy, lead time, voluntary adoption, tickets per team, satisfaction.
9. `kubectl get ns X -o jsonpath='{.status.conditions}'`, then `kubectl api-resources --verbs=list --namespaced -o name | xargs -n1 kubectl get -n X --ignore-not-found --show-kind`, then fix the controller that owns the finalizer.
10. `argocd app diff APP` · `helm diff upgrade` (plugin) · `kubectl diff -k overlay/`.

## K5. Teach-back must-hit points

1. No tool names · "40 teams were each building the same road" · one number · what happens without it.
2. Template → CI (build once, scan, sign) → pull request changes the digest → GitOps agent → canary → SLO alert goes to the *owning* team.
3. Watch and cache → work queue with retries and backoff → read the current state → make one small change → write `status` → requeue. Idempotent, so running twice is harmless.
4. Find the users with data → support both → automated pull requests → canary teams → waves → deadline → a policy that blocks new use of the old way.

## K6. Drills: interviewer sheets

**Drill 1. Facts if asked:** the change set `readOnlyRootFilesystem: true` by default. The services write to `/tmp` or a cache directory. Every service tracks the chart with a version range (`^2`), so it rolled out everywhere at once. Four services deploy to production automatically.
**Strong answer:** *Stabilise first:* publish the previous default as a new patch version, or revert, so all 30 recover without each team acting. *Communicate:* one channel, one owner, a status every 20 minutes. *Cause:* a breaking change released as a minor version to everybody at once. *Prevent:* semantic versioning, pinned versions with automated update pull requests, canary teams, test the chart against the real values of the top 20 services, an audit mode first (report who *would* break). *Then* bring the security change back with a migration. Weak answers blame the teams for writing to `/tmp`.

**Drill 2. Facts if asked:** the portal shows a catalogue and links. Creating a service still needs three tickets. The most frequent tickets: "give me a database", "why did my deploy fail", "add a DNS name". Nobody spoke to developers before building it. Registration was mandatory.
**Strong answer:** separate the question "is the *portal* working?" from "is self-service needed?". The tickets say the need is real. The catalogue solved the platform team's problem, not the developers'. Take the top ticket, make it self-service end to end for two teams in a few weeks, measure tickets and time, and then decide. Name a stop condition. Don't defend the sunk cost.

## K7. Design outline: internal developer platform

- **Requirements.** Follow one service through the three weeks first: where are the *waits*? Usually access, network, database and security review. Target: 1 day, with 80% of cases on the golden path.
- **Developer's view.** One small file in their repository (name, owner, size, needs a database, public or not), plus their code. They see one page: status, deploys, logs, dashboard, cost, who's on call.
- **Layers.** Interface (template, CLI, portal later) → platform API (CRDs, or a module catalogue) → orchestration (GitOps agent, Terraform or Crossplane) → runtime (clusters, cloud) → cross-cutting: identity, policy, secrets, observability, cost labels.
- **Built-in controls.** Signed images, a default-deny network policy, resource limits, SLO alerts, an owner label. Policies start in audit mode.
- **Ownership at 3 a.m.** Product team: their service. Platform team: the clusters, pipelines and the API, with their own SLOs (for example, 99.9% of deploys start within a minute). Write it down.
- **Build vs buy.** Buy or adopt: CI, GitOps, secrets, observability, policy. Build only the thin API that joins them. Six people can't maintain a custom portal and 40 clusters.
- **First 90 days.** Days 0–30: shadow two teams, remove the worst ticket. 30–60: the golden path for one stateless service type, with those two teams. 60–90: databases as self-service, five teams, measure. The portal comes last.
- **Proof.** Time to first production deploy (3 weeks → 1 day), lead time, tickets per team, voluntary adoption, change failure rate not getting worse.
- **Failures.** The platform is down → running services keep running, and deploys pause: it must never be in the request path. A bad template → versioned, with canary teams. The platform team becomes the ticket queue again → track it.
- **Tradeoffs.** Abstraction vs escape hatches · one cluster per team vs shared · a portal early (visible) vs APIs first (useful).

## K8. Story rubric

The users have a name (a team, a role). You say how you *knew* what they needed. Adoption is a number. You admit who didn't adopt it.
