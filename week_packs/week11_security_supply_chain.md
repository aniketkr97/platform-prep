# WEEK PACK — Week 11: Platform security and the software supply chain

Infra layer: least privilege, Kubernetes RBAC and pod security, network policy, secrets, image signing and SBOMs, CI/CD security, policy as code, leak response · Script: secret scanner and redactor · Design: a secure path from commit to production · Story: a security fix at scale

**Rule for this file:** do every section cold first. Every answer, note, hint and reference is in the **ANSWER KEY** at the bottom. Don't scroll down until you've attempted the section.

Everything here is defensive: run it only on your own throwaway cluster.

Lab files: `week_packs/week11_lab/`. The lab needs Docker, kind and kubectl; Lab 4 also needs trivy, syft and cosign. It was **not** run on the machine this pack was written on, so K3 is expected output, not observed.

---

## 0. This week's plan

Reviews first every morning, then the day's row. Days are a sequence, not calendar dates.

| Day | Do |
| --- | --- |
| **Mon** | §2 questions cold, then K2 only for what you missed (45) · lab Step 0 (10) |
| **Tue** | §3 Labs 1–3 (50) |
| **Wed** | §5 teach-backs, recorded, no notes (25) · §6 Drill 1 (30) |
| **Thu** | §1 scripting exercise (35) · §3 Lab 4 (25) · §8 story (20) |
| **Fri** | §7 design, your drawing first (45), then K7 · §6 Drill 2 (30) |
| **Sat** | 75-minute mock: intro (5), unseen script (30), Drill 1 or 2 replayed with a twist (20), a 15-minute design, your questions (5) · debrief (45) |
| **Sun** | Cheat sheet from memory, compared with K2 (30) |

---

## 1. Practical scripting: secret scanner and redactor

**Exercise:** `scripting/ex11_secretscan.py` · tests: `scripting/tests/test_ex11.py` · 35 minutes, standard library only.

**Why it's in this week:** leaked credentials are the most common platform security incident you'll handle, and half of them leak through logs.

Answer aloud afterwards:
- Where do you run this: laptop, CI, or the Git server? What does each miss?
- What does a false positive cost you? How do you keep people from switching it off?
- It found a real key in a commit from last year. What are your first three steps?

---

## 2. Infra brief (questions cold, then K2)

1. Authentication, authorization, admission: what does each stage of the Kubernetes API decide?
2. Role vs ClusterRole, RoleBinding vs ClusterRoleBinding. What does a RoleBinding to a ClusterRole give?
3. Name four RBAC permissions that amount to cluster admin.
4. Is a Kubernetes Secret encrypted? What do you add?
5. What do the three Pod Security Standards mean, and how do you roll out `restricted`?
6. You apply your first NetworkPolicy to a namespace. What changes for pods it selects, and for pods it doesn't? What do people forget?
7. What do an SBOM, a signature and a provenance attestation each prove?
8. Where do you *enforce* that only signed images run?
9. Name four ways a CI pipeline gets attacked, and the control for each.
10. Why pin a third-party action to a commit hash, not a tag?
11. Static keys vs short-lived credentials: what changes when one leaks?
12. A scanner reports 4,000 CVEs. How do you decide what gets fixed this week?
13. What is policy as code, and why start in audit mode?

**Failure modes: fill in cause and first check**

| Symptom | Cause? | First check? |
| --- | --- | --- |
| `forbidden: User "system:serviceaccount:..." cannot list` | | |
| After a default-deny policy, everything times out, even by name | | |
| Deployment created, zero pods, no error from `kubectl apply` | | |
| Secret rotated, the app still uses the old one | | |
| API server rejects every create after a policy engine crash | | |
| Signature check passes in CI, unsigned image runs in the cluster | | |

---

## 3. Hands-on lab

**Rule:** write a one-line prediction before each step.

### Step 0

```bash
cd ~/"Platform Prep"/week_packs/week11_lab
kind create cluster --name sec          # needs kind 0.24 or later: its default network plugin enforces NetworkPolicy
kubectl create namespace shop
```

### Lab 1: least privilege (15 min)

```bash
kubectl apply -f rbac.yaml
SA=system:serviceaccount:shop:deployer
kubectl auth can-i --list --as=$SA -n shop
kubectl auth can-i update deployments --as=$SA -n shop
kubectl auth can-i get secrets        --as=$SA -n shop
kubectl auth can-i update deployments --as=$SA -n default
```
Then the real question: this account can't read Secrets. It *can* create Deployments. Describe how it gets a Secret's value anyway, and what limits that.

### Lab 2: default deny (20 min)

```bash
kubectl -n shop run web --image=nginx:1.27 --labels=app=web --port=80 --expose
kubectl -n shop run client --image=busybox:1.36 --labels=app=client -- sleep 3600
kubectl -n shop wait --for=condition=Ready pod --all --timeout=120s
t() { kubectl -n shop exec client -- wget -qO- -T 3 "$1" >/dev/null && echo OK || echo BLOCKED; }
t http://web                                       # 1
kubectl apply -f netpol-deny.yaml;      t http://web   # 2
kubectl apply -f netpol-allow-web.yaml; t http://web   # 3: still fails? why?
kubectl apply -f netpol-allow-dns.yaml; t http://web   # 4
```
Predict 1 to 4. For step 3, prove your explanation with one more command.

### Lab 3: pod security (15 min)

```bash
kubectl label ns shop pod-security.kubernetes.io/warn=restricted
kubectl -n shop create deployment bad --image=nginx:1.27            # a warning, and it runs
kubectl label ns shop pod-security.kubernetes.io/enforce=restricted
kubectl -n shop rollout restart deployment bad; sleep 5
kubectl -n shop get rs -l app=bad; kubectl -n shop get events --field-selector reason=FailedCreate
kubectl apply -f pod-restricted.yaml                                # passes: read why
```
Why did `rollout restart` succeed while no new pod appeared? What happened to the pods that were already running?

### Lab 4: scan, list, sign, verify (25 min)

```bash
docker run -d -p 5001:5000 --name reg registry:2
docker pull nginx:1.27 && docker tag nginx:1.27 localhost:5001/app:1 && docker push localhost:5001/app:1
IMG=$(docker inspect --format '{{range .RepoDigests}}{{println .}}{{end}}' localhost:5001/app:1 | grep localhost:5001)
trivy image --severity HIGH,CRITICAL --ignore-unfixed "$IMG"
syft "$IMG" -o spdx-json > sbom.json && jq '.packages | length' sbom.json
cosign generate-key-pair
cosign sign --key cosign.key --tlog-upload=false "$IMG"
cosign verify --key cosign.pub --insecure-ignore-tlog=true "$IMG"
```
`--tlog-upload=false` keeps your test out of the public transparency log; newer cosign versions may want a different option, so check `cosign sign --help`. Why sign the digest and not the tag? What stops someone from running an unsigned image *now*?

**Cleanup:** `kind delete cluster --name sec; docker rm -f reg; rm -f cosign.key cosign.pub sbom.json`

---

## 4. Flashcards

| # | Type | Front |
| --- | --- | --- |
| 1 | Explain | The path of a request through the Kubernetes API server |
| 2 | Explain | RBAC permissions that equal cluster admin |
| 3 | Explain | NetworkPolicy: how policies combine, and the DNS trap |
| 4 | Explain | SBOM vs signature vs provenance |
| 5 | Explain | Pod Security: the levels, the modes, a safe rollout |
| 6 | Explain | A credential leaked in Git: the first hour |
| 7 | Explain | How do you prioritise 4,000 CVEs? |
| 8 | Explain | CI hardening: five controls |
| 9 | Command | What can this service account do? |
| 10 | Command | Which pods run privileged or as root right now? |

---

## 5. Teach-back prompts (2 minutes each, recorded)

1. **From commit to running, securely.** What is proved at each step, and who checks it.
2. **A pod is compromised.** What can the attacker reach, and which five controls shrink that?
3. **Secrets, end to end.** Where it lives, how the app gets it, how it rotates, who can read it.
4. **Why "just add a policy" breaks production**, and how you roll one out.

---

## 6. Troubleshooting drills (symptoms only)

**Drill 1: a key on GitHub**
> 16:20: an automated email from your cloud provider says an access key was found in a public GitHub repository. The commit is 40 minutes old. The key belongs to `ci-deploy`. The developer has already deleted the file and pushed again.

**Drill 2: nothing can start**
> 03:10: a node fails. Its pods are not rescheduled. `kubectl get events` is full of `failed calling webhook "validate.policy.svc": context deadline exceeded`. Existing pods run fine. The policy engine's own pods were on the failed node.

---

## 7. Design prompt: a secure path from commit to production

> 150 repositories, 40 teams, GitHub, three Kubernetes clusters. Today: static cloud keys in CI, images from anywhere, and everybody can `kubectl apply` to production. Design the path so you can prove, for any running container, **which commit it came from, who approved it, and what's inside it**. Developers must not wait more than 5 extra minutes.

45 minutes, six steps. Start with the threats: who attacks this, and where? Your page must show: each trust boundary, what is signed by whom, where enforcement happens, how exceptions work, and the rollout order.

---

## 8. Story scaffold: a security fix at scale (your facts only; blanks stay blank)

| Beat | Fill in |
| --- | --- |
| Situation: what was exposed, how many systems, how you found out | ______ |
| My decision: what came first, and what waited | ______ |
| Tradeoff: speed vs breaking production | ______ |
| Number: systems, days, share completed | ______ |
| Lesson: what now prevents it | ______ |

Probes: How did you know the list was complete? What about systems you couldn't patch? Who accepted the risk that was left?

---
---

# ANSWER KEY

## K2. Infra brief

1. **Authentication:** who are you (certificate, OIDC, service account token)? **Authorization:** may you do this verb on this resource (RBAC)? **Admission:** is *this object* acceptable? Mutating plugins first, then schema validation, then validating ones. Reads skip admission.
2. Role: one namespace. ClusterRole: cluster-wide or reusable. A **RoleBinding** to a ClusterRole grants those rules **only inside the binding's namespace**, which is the usual pattern.
3. `create pods` in a namespace with powerful service accounts or no pod security · `get secrets` cluster-wide · `escalate` or `bind` on roles · `impersonate` · `*` on `*` · writing to webhook configurations · `nodes/proxy`.
4. By default it's base64 in etcd, not encrypted. Many managed services encrypt the disk. Add encryption at rest with a KMS provider, narrow RBAC, and preferably keep the source in a secret manager.
5. **Privileged:** no limits. **Baseline:** blocks the known escalations (host namespaces, privileged). **Restricted:** non-root, no privilege escalation, all capabilities dropped, a seccomp profile. Rollout: `warn` and `audit` first, fix what shows up, then `enforce` per namespace.
6. Selected pods become default deny for the directions the policy lists; pods that aren't selected stay open. Policies are **additive**: there is no deny rule, only more allows. People forget **DNS egress**, and that a network plugin that doesn't implement policies ignores them silently.
7. SBOM: what's inside. Signature: who vouches for exactly this digest. Provenance: how it was built (source, commit, builder). None of them says the code is safe.
8. At **admission** in the cluster (Kyverno, Sigstore policy-controller, or the cloud's own), because that's the only place every path goes through. A check in CI only covers CI.
9. Untrusted pull request code running with secrets → no secrets for forks, and care with `pull_request_target` · a compromised third-party action → pin to a hash, use an allowlist · stolen static keys → OIDC · a poisoned cache or shared runner → ephemeral runners, separate trusted from untrusted builds · script injection through a branch name or PR title → pass it as an environment variable, never inside the script text.
10. A tag can be moved to malicious code, and a commit hash can't. This has happened to widely used actions. Let a bot propose the updates.
11. A static key works until somebody notices. A short-lived one expires on its own, is tied to an identity, and there's nothing in the repository to leak.
12. Known exploited (the CISA KEV list) and a high EPSS score first → internet-facing → loaded at run time, not merely installed → a fix exists. Fix the **base image** once instead of 200 services. Give every severity a deadline and an owner.
13. Rules in version control, reviewed and tested like code, evaluated automatically (Kyverno, OPA Gatekeeper, `ValidatingAdmissionPolicy`). Audit first, because you don't know who already breaks the rule, and enforcement would block their next restart in the middle of an incident.

**Failure modes**

| Symptom | Cause | First check |
| --- | --- | --- |
| `forbidden ... cannot list` | missing verb, wrong API group, or a binding in another namespace | `kubectl auth can-i list X --as=... -n ...` |
| Everything times out after default deny | DNS egress is blocked | `nslookup` in the pod vs a request to the pod's IP |
| Deployment exists, zero pods | the ReplicaSet can't create pods: pod security, quota or a webhook | `kubectl describe rs` |
| Rotated secret, old value in use | environment variables are read once at start; `subPath` mounts never update | how the secret is mounted; restart or reload |
| API rejects every create | a webhook with `failurePolicy: Fail` and no running backend | `kubectl get validatingwebhookconfigurations` |
| Unsigned image runs | the policy isn't enforced at admission, or that namespace is excluded | the policy's mode and scope |

## K3. Lab: expected output

- **Lab 1.** `yes`, `no`, `no` (after the list). It gets a Secret by creating a Deployment whose pod **mounts** it, or that runs as a more powerful service account, and then prints it. So "can create pods" means "can use every Secret and service account in the namespace". Limits: one namespace per trust level, admission policies, and pipelines instead of people creating workloads.
- **Lab 2.** 1 `OK`. 2 `BLOCKED`. 3 `BLOCKED`: web now accepts the client and the client may send to web, but the *name* can't be resolved, because DNS egress is denied. Prove it with `kubectl -n shop get pod web -o jsonpath='{.status.podIP}'` and `t http://<that IP>`, which prints `OK`. 4 `OK`.
- **Lab 3.** `rollout restart` only edits the Deployment. The new ReplicaSet then fails to create pods with `violates PodSecurity "restricted:latest": allowPrivilegeEscalation != false, unrestricted capabilities, runAsNonRoot != true, seccompProfile`. That's in events, not in your terminal. Running pods stay: enforcement happens at creation. That's the danger, because the next node failure is when you find out.
- **Lab 4.** A tag can be moved after signing; a digest is the content. Verification prints the checked claims as JSON. Nothing stops an unsigned image yet: you've produced evidence, and nobody checks it. That needs an admission policy.

## K4. Flashcard backs

1. TLS → authentication → authorization → mutating admission → schema validation → validating admission → etcd.
2. See K2.3. The surprising one is `create pods`.
3. Selecting a pod flips it to default deny for that direction; policies are a union of allows; both the sender's egress and the receiver's ingress must allow it; allow DNS on UDP **and** TCP 53.
4. Contents / who vouches / how it was built.
5. Privileged, baseline, restricted × `warn`, `audit`, `enforce`. Warn → fix → enforce, one namespace at a time.
6. Revoke or disable **first** → check the audit log for use → remove anything the attacker created → rotate what that identity could read → then clean Git history → postmortem.
7. Exploited in the wild → reachable → exposed → fixable, by base image.
8. OIDC instead of keys · actions pinned by hash · minimal `permissions:` for the token · no secrets for forks · ephemeral runners. Also protected environments with a reviewer.
9. `kubectl auth can-i --list --as=system:serviceaccount:NS:NAME -n NS`
10. `kubectl get pods -A -o json | jq -r '.items[] | select(any(.spec.containers[]; .securityContext.privileged==true)) | .metadata.namespace+"/"+.metadata.name'`. For root, look for pods where neither the pod nor the container sets `runAsNonRoot: true`.

## K5. Teach-back must-hit points

1. Reviewed commit → isolated build → SBOM and provenance → signature on the digest → admission verifies → audit log ties the digest to a commit.
2. Its service account token · the network · the node (if privileged) · the metadata endpoint · mounted Secrets. Controls: no automounted token, default deny, restricted pods, IMDSv2 with hop limit 1, a narrow cloud role.
3. Secret manager → workload identity → mounted file → rotation with **two valid versions** at once → an audit log of reads.
4. Unknown violators · audit → fix → enforce by namespace · exceptions with an expiry · exclude the policy engine's own namespace and `kube-system` · watch webhook latency.

## K6. Drills: interviewer sheets

**Drill 1. Facts if asked:** the key is still active. The audit log shows `GetCallerIdentity` from an unknown address 4 minutes after the push, then `RunInstances` in a region you don't use, and `CreateUser`. `ci-deploy` can write to production.
**Strong answer:** deleting the file does nothing: the commit is still in the history and was copied within minutes. *First minute:* disable the key (deactivate, don't delete, so you keep the evidence). Say that this breaks CI and that it's worth it. *Then:* revoke active sessions as well, because temporary credentials outlive the key. Audit log for everything that identity did. Remove what the attacker created: the new **user**, the instances. *Rotate* every secret `ci-deploy` could read. *Communicate:* security lead, incident channel, a legal or customer notice if data was touched. *Prevent:* OIDC for CI, so there's no key; push protection; narrower permissions. Weak answers start by rewriting Git history.

**Drill 2. Facts if asked:** `failurePolicy: Fail`. The webhook ran 1 replica. Its rule matches every pod in every namespace, including its own.
**Strong answer:** a circular dependency: its own pods can't be created, because the webhook that would approve them is down. *Stabilise:* delete or edit the `ValidatingWebhookConfiguration` (that call doesn't go through the webhook), and pods get scheduled again; then restore it. State the risk: no policy for a few minutes, so audit what was created. *Fix:* 3 replicas across nodes with a PodDisruptionBudget, exclude its own namespace and `kube-system`, a short timeout. *Tradeoff:* `Fail` is secure and couples your availability to the policy engine; `Ignore` is available and has a hole. Use `Fail` only for the critical rules. In-process `ValidatingAdmissionPolicy` avoids the webhook altogether.

## K7. Design outline: secure path from commit to production

- **Threats.** A stolen developer account · a malicious dependency or action · a compromised runner · someone bypassing the pipeline with `kubectl` · a leaked credential.
- **Commit.** SSO with hardware-backed MFA, protected branches, a reviewer who isn't the author, secret push protection.
- **Build.** Ephemeral runners, one central reusable workflow that teams call and can't edit, dependencies through a proxy with lockfiles. OIDC only. Output: image digest, SBOM, provenance signed by the **builder's identity**, not by a key a developer can read.
- **Registry.** Only the build identity can push. Immutable tags. Rescan daily, because new CVEs appear for old images.
- **Deploy.** GitOps. People have no write access to production. A pull request changes the digest, and its approval is the record of who approved.
- **Enforce.** Admission verifies the signature **and** that the provenance points to your organisation's repository and workflow. Checking only "is it signed" isn't enough.
- **Prove.** Running digest → signature → provenance → commit → pull request → approver. Build that as one query for the auditor.
- **Exceptions.** In code, with an owner, a reason and an expiry. Break-glass access: time-limited, alerts immediately, reviewed next day.
- **Rollout.** 1: OIDC and delete static keys (the biggest risk). 2: the central workflow. 3: signing everywhere, admission in audit. 4: GitOps and remove `kubectl` write access. 5: enforce, one cluster at a time.
- **Failures.** The signing service is down → builds queue, running pods stay · the admission controller is down → see Drill 2 · an urgent fix → the same pipeline with a fast lane, not a bypass.
- **Tradeoffs.** Central workflow: control vs team freedom · blocking on CVEs: safety vs a stalled release for something unreachable · 5-minute budget: scan in parallel, block only on what's exploitable.

## K8. Story rubric

You say how you knew the list was complete. You say who accepted the remaining risk. The lesson is a control, not "be more careful".
