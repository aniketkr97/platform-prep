# WEEK PACK — Week 9: Cloud foundations: network, identity, resilience, cost

Infra layer: VPC design, routing, private access, load balancers, IAM and workload identity, multi-AZ and multi-region, disaster recovery, cost · Script: IAM policy evaluator · Design: a landing zone for 40 teams · Story: a cloud cost or migration decision

**Rule for this file:** do every section cold first. Every answer, note, hint and reference is in the **ANSWER KEY** at the bottom. Don't scroll down until you've attempted the section.

Names below are AWS. The mapping to Google Cloud and Azure is in K2b, because interviewers often accept any cloud if you know what the piece is *for*.

---

## 0. This week's plan

Reviews first every morning, then the day's row. Days are a sequence, not calendar dates.

| Day | Do |
| --- | --- |
| **Mon** | §2 questions cold, then K2 only for what you missed (45) |
| **Tue** | §3 Labs 1–2 (40, no cloud account needed) |
| **Wed** | §5 teach-backs, recorded, no notes (25) · §6 Drill 1 (30) |
| **Thu** | §1 scripting exercise (35) · §3 Lab 3 (20) · §8 story (20) |
| **Fri** | §7 design, your drawing first (45), then K7 · §6 Drill 2 (30) |
| **Sat** | 75-minute mock: intro (5), unseen script (30), troubleshooting (20), a 15-minute design, your questions (5) · **Gate 3** (below) |
| **Sun** | Cheat sheet from memory, compared with K2 (30) |

**Gate 3 (closes Weeks 7–9).** Pass every line: explain leases and fencing tokens (2 min) · explain write skew, or why DDL queues (2 min) · explain how a pod gets cloud credentials without a stored key (2 min) · draw the lock service with its tradeoffs (45 min) · two unseen drills scored ≥ 3 · ex07–ex09 pass from the stub.

---

## 1. Practical scripting: IAM policy evaluator

**Exercise:** `scripting/ex09_iam.py` · tests: `scripting/tests/test_ex09.py` · 35 minutes, standard library only.

**Why it's in this week:** once you've written the evaluation order, "why is this AccessDenied?" stops being guesswork.

Answer aloud afterwards:
- Which other policy types did this leave out, and where do they fit in the order?
- How would you find permissions that a role has but never uses?
- Why is `iam:PassRole` dangerous?

---

## 2. Infra brief (questions cold, then K2)

1. What makes a subnet "public"?
2. Walk a packet from a private pod to the internet and back. Name every hop that can drop it.
3. Two VPCs both use `10.0.0.0/16`. Why does that hurt, and what are your options?
4. Peering vs transit gateway vs PrivateLink: when do you use each?
5. How do you reach S3 from a private subnet without NAT, and why bother?
6. Security group vs network ACL?
7. In which order does IAM decide? What can an explicit deny in an SCP do to an admin?
8. A pod needs to read one bucket. How does it get credentials without a stored key?
9. How does a CI job in GitHub deploy to the cloud without a long-lived secret, and which condition must the trust policy have?
10. Multi-AZ vs multi-region: what does each protect you from, and what does each cost?
11. Name the four DR strategies, cheapest first, with a rough RTO.
12. Your bill went up 30% in a month. How do you find out why?
13. Name three network costs that surprise people.

**Failure modes: fill in cause and first check**

| Symptom | Cause? | First check? |
| --- | --- | --- |
| Pods stuck in `ContainerCreating`: `failed to assign an IP address` | | |
| `AccessDenied`, although the role has an Allow for that action | | |
| The connection times out from one subnet and works from another | | |
| Outbound calls to one API fail under load from behind NAT | | |
| The NAT gateway is the third-largest line on the bill | | |
| One zone failed, and the "multi-AZ" service went down anyway | | |
| Works from a laptop, fails in the VPC: the name resolves to a public IP | | |

---

## 3. Hands-on lab

### Lab 1: plan an address space (20 min, Python only)

You get `10.20.0.0/16` for one region with three zones. The cluster gives every pod a VPC address and must reach 6,000 pods **per zone**. On paper first: private, public and data subnets per zone, and one spare block. Then check yourself:

```bash
python3 - <<'PY'
import ipaddress as ip
vpc = ip.ip_network("10.20.0.0/16")
zones = list(vpc.subnets(new_prefix=18))
for az, block in zip("abc", zones):
    private, rest = block.subnets(new_prefix=19)
    public, data, *_ = rest.subnets(new_prefix=22)
    print(az, "private", private, private.num_addresses - 5, "| public", public, "| data", data)
print("spare", zones[3])
print("overlaps the office range?", vpc.overlaps(ip.ip_network("10.20.128.0/20")))
PY
```
Then answer: what is the `- 5`? What breaks if you gave each zone a `/24`? What do you do if the VPC is already full?

### Lab 2: be the router (10 min, on paper)

Route table: `10.20.0.0/16 → local` · `10.0.0.0/8 → transit gateway` · `10.99.0.0/16 → peering` · `0.0.0.0/0 → NAT gateway`. Where does each packet go: `10.20.9.9`, `10.99.1.1`, `10.98.1.1`, `1.1.1.1`? State the rule.

### Lab 3: a read-only look at a real account (20 min, needs an AWS account you may use)

Only `get`, `describe`, `list` and `simulate`: nothing here changes anything.

```bash
aws sts get-caller-identity
aws ec2 describe-route-tables --query 'RouteTables[].{id:RouteTableId,routes:Routes[].[DestinationCidrBlock,GatewayId,NatGatewayId]}'
aws iam simulate-principal-policy --policy-source-arn <role arn> --action-names s3:GetObject --resource-arns arn:aws:s3:::<bucket>/x
aws ce get-cost-and-usage --time-period Start=<YYYY-MM-01>,End=<YYYY-MM-DD> --granularity MONTHLY --metrics UnblendedCost --group-by Type=DIMENSION,Key=SERVICE
```
From the output: which subnets are public? What are the top three services by cost? (Each Cost Explorer API call costs about one cent.)

---

## 4. Flashcards

| # | Type | Front |
| --- | --- | --- |
| 1 | Explain | The IAM evaluation order, including SCPs and permission boundaries |
| 2 | Explain | Workload identity: the exchange, step by step |
| 3 | Explain | Peering vs transit gateway vs PrivateLink |
| 4 | Explain | RTO, RPO and the four DR strategies |
| 5 | Explain | Why does "multi-AZ" still fail when a zone goes down? |
| 6 | Explain | Three ways to cut compute cost, and the risk of each |
| 7 | Explain | ALB vs NLB: when do you pick each? |
| 8 | Command | AccessDenied: which identity am I, and which policy denied it? |
| 9 | Command | A connection times out inside a VPC. What do you check, in order? |
| 10 | Command | Find idle or oversized resources in a Kubernetes cluster |

---

## 5. Teach-back prompts (2 minutes each, recorded)

1. **A packet leaves a private subnet** and the reply comes back: route table, NAT, security group, NACL, DNS.
2. **Keyless access.** A pod and a CI job each get cloud credentials: who signs what, who trusts whom, what expires.
3. **Surviving a zone failure.** Load balancer, capacity, data, dependencies, and how you test it.
4. **Explaining a bill to a team.** Allocation, unit cost, the first three things you'd change.

---

## 6. Troubleshooting drills (symptoms only)

**Drill 1: AccessDenied**
> A service on Kubernetes has read from an S3 bucket for months. After a "security hardening" change last night, it gets `AccessDenied` on `GetObject`. The role's policy still allows `s3:GetObject` on that bucket. The same role works from an engineer's laptop.

**Drill 2: intermittent failures to one partner API**
> Since a traffic increase on Monday, about 2% of calls from the private subnets to `api.partner.com` fail to connect at peak times. Other destinations are fine. The partner says they see no errors. Retrying usually works.

---

## 7. Design prompt: a landing zone for 40 teams

> A company with 40 engineering teams has one shared cloud account, long-lived access keys and no idea who spends what. Design the target: accounts, network, identity, guardrails and cost. Teams must get a new environment in **under an hour, without a ticket**. An auditor will ask who can touch production.

45 minutes, six steps. Your page must show: the account structure, the network with address allocation, how a human and how a pipeline gets access, which rules are preventive and which are detective, and a migration plan that doesn't stop delivery.

---

## 8. Story scaffold: a cloud cost or migration decision (your facts only; blanks stay blank)

| Beat | Fill in |
| --- | --- |
| Situation: what ran where, what it cost or what hurt | ______ |
| My decision, and the option I rejected | ______ |
| Tradeoff | ______ |
| Number: before and after, per month or per request | ______ |
| Lesson | ______ |

Probes: How did you prove the saving? Who pushed back? What got slower or riskier? How did you stop the cost from coming back?

---
---

# ANSWER KEY

## K2. Infra brief

1. Its route table sends `0.0.0.0/0` to an **internet gateway**. Instances also need a public IP. Nothing else makes it public.
2. Pod → node → route table (`0.0.0.0/0 → NAT`) → NAT gateway in a public subnet → internet gateway → back the same way. It can be dropped by a network policy, the security group's egress, NACLs in **both** directions on both subnets, a missing route, or the partner's allowlist (they see the NAT's IP).
3. Peering and transit gateways need non-overlapping ranges to route. Options: re-address one (right, slow), expose only services through PrivateLink (no routing between the networks), or NAT between them. Prevent it with a central IPAM.
4. **Peering:** two VPCs, cheap, not transitive. **Transit gateway:** hub and spoke for many VPCs and on-premises, with route tables for segmentation; priced per attachment and per GB. **PrivateLink:** expose one *service*, one way, and overlapping ranges don't matter.
5. A **gateway VPC endpoint** for S3 (and DynamoDB): free, and it avoids NAT's per-GB charge. You also get endpoint policies. Most other services use interface endpoints, which cost per hour and per GB.
6. Security group: per network interface, stateful, allow rules only. NACL: per subnet, stateless, ordered allow and deny rules; you must allow the return traffic on ephemeral ports.
7. An explicit deny anywhere wins. Then every applicable limit must allow: SCP, permission boundary, session policy. Then an identity or resource policy must allow. Otherwise it's an implicit deny. Within one account, a resource policy can grant access on its own; across accounts, both sides must allow. An SCP deny stops even an account administrator. It doesn't affect the organisation's management account.
8. The cluster issues the pod a signed, short-lived service account token (OIDC). The SDK exchanges it at STS for temporary credentials of one role, whose trust policy names that exact namespace and service account (IRSA). EKS Pod Identity does the same through an agent on the node. Google Cloud: Workload Identity Federation. Azure: Workload Identity.
9. GitHub's OIDC provider signs a token for the job, and STS exchanges it for a short-lived role session. The trust policy must check `aud` **and** `sub` (the exact repository plus branch or environment). Without the `sub` condition, any repository on GitHub could assume the role.
10. Multi-AZ: losing a data centre; costs cross-zone traffic and spare capacity, and synchronous replication is practical. Multi-region: losing a region or meeting latency and legal needs; costs roughly double, plus asynchronous data, failover that needs practice, and conflict handling if both sides take writes. Most services need the first and not the second.
11. **Backup and restore** (hours) → **pilot light:** data replicated, compute off (tens of minutes) → **warm standby:** a small running copy (minutes) → **active-active** (near zero).
12. Compare by service, then by account or tag, then by usage type, and find the *day* it changed. Match that to deploys and traffic. Usual suspects: data transfer, NAT, logging volume, forgotten environments, an expired discount commitment.
13. Cross-AZ traffic (charged in both directions), NAT data processing, internet egress. Also: interface endpoints per zone, and logs you ingest but never read.

**Failure modes**

| Symptom | Cause | First check |
| --- | --- | --- |
| `failed to assign an IP address` | the subnet is out of addresses, because every pod uses one | free addresses per subnet; prefix delegation or a secondary CIDR |
| `AccessDenied` despite an Allow | explicit deny, SCP, boundary, bucket policy, or no permission on the KMS key | the error text and the audit log entry |
| Timeout from one subnet only | that subnet's route table or NACL | compare the two route tables |
| Fails to one API under load | NAT port exhaustion for that single destination | `ErrorPortAllocation` on the NAT gateway |
| NAT is a big cost | S3, image pulls or cross-zone traffic going through it | flow logs by destination; add endpoints and a NAT per zone |
| Multi-AZ service died with a zone | the other zones had no spare capacity, or one zonal dependency (a database, one NAT) | per-zone capacity; the dependency list |
| Private service resolves to a public IP | the private DNS zone isn't associated with that VPC | `dig` from inside; the zone's associations |

## K2b. The same pieces in three clouds

| Purpose | AWS | Google Cloud | Azure |
| --- | --- | --- | --- |
| Isolation boundary | Account in an Organization | Project in a folder | Subscription in a management group |
| Network | VPC (regional, zonal subnets) | VPC (**global**, regional subnets) | VNet (regional) |
| Hub | Transit Gateway | Network Connectivity Center | Virtual WAN or hub VNet |
| Private service access | PrivateLink | Private Service Connect | Private Link |
| Outbound NAT | NAT gateway | Cloud NAT | NAT Gateway |
| Preventive guardrail | SCP | Organization Policy | Azure Policy |
| Pod identity | IRSA, Pod Identity | Workload Identity Federation for GKE | Workload Identity |
| Managed Kubernetes | EKS | GKE | AKS |
| Audit log | CloudTrail | Cloud Audit Logs | Activity Log |

## K3. Lab

- **Lab 1** (run, exact output for zone a): `a private 10.20.0.0/19 8187 | public 10.20.32.0/22 | data 10.20.36.0/22`, then `spare 10.20.192.0/18`, and the overlap check prints `True`. AWS reserves 5 addresses in every subnet. A `/24` has 251 usable, so the cluster stops scheduling at about 250 pods per zone. A full VPC: add a secondary CIDR (often from `100.64.0.0/10`) for pods only.
- **Lab 2.** `10.20.9.9` → local. `10.99.1.1` → peering. `10.98.1.1` → transit gateway. `1.1.1.1` → NAT. The **longest matching prefix** wins, not the order of the rows.
- **Lab 3.** A subnet is public if its route table has a route to an `igw-…`. Subnets without their own table use the VPC's main one.

## K4. Flashcard backs

1. Explicit deny → SCP must allow → boundary and session policy must allow → identity or resource policy must allow → otherwise denied.
2. The pod gets a projected OIDC token → SDK calls `AssumeRoleWithWebIdentity` → STS checks the signature, `aud` and `sub` against the trust policy → temporary credentials → refreshed automatically.
3. Two networks / many networks / one service, one direction.
4. RTO: time to recover. RPO: data you may lose. Backup and restore, pilot light, warm standby, active-active.
5. No spare capacity in the surviving zones, so they overload · a zonal dependency · sticky or slow failover · scaling needs a control plane that is itself struggling. Run N+1 per zone, and test by draining one.
6. Rightsize requests (risk: throttling or OOM) · spot for stateless work (interruption with about 2 minutes' notice on AWS) · commitments (locked in if usage drops). Rightsize **before** you commit.
7. ALB: HTTP, routing by host and path, TLS and auth at the edge. NLB: TCP/UDP, static IPs, very high throughput, passes the client's IP through.
8. `aws sts get-caller-identity`, then read the error: it usually says which policy type denied. Find the event in CloudTrail; confirm with `aws iam simulate-principal-policy`. Remember KMS.
9. DNS answer → route table of the source subnet → source SG egress → NACLs both ways → destination SG → is it listening → the return route. A timeout means a drop; a refusal means you reached it.
10. `kubectl top pods -A` against requests · `kubectl describe node` (allocated vs usage) · `kubectl get pv` in `Released` · load balancers without endpoints. Tools: VPA in recommendation mode, OpenCost.

## K5. Teach-back must-hit points

1. Route lookup · NAT rewrites the source and remembers it · stateful SG vs stateless NACL · the partner sees the NAT IP · DNS first.
2. OIDC issuer · signed short-lived token · trust policy with `sub` · STS · no secret to rotate or leak · CI needs the repository and environment in the condition.
3. Health checks move traffic · N+1 capacity already running · synchronous standby for data · every dependency is multi-AZ too · a scheduled drill.
4. Showback by tag or namespace · cost **per unit** (per request, per customer) · idle first, then rightsizing, then commitments · who decides.

## K6. Drills: interviewer sheets

**Drill 1. Facts if asked:** the audit log says the denial is on `s3:GetObject`, "with an explicit deny in a resource-based policy". The bucket policy now has a `Deny` unless `aws:SourceVpce` equals `vpce-A`. The cluster's subnets route through a *different* endpoint, `vpce-B`. The engineer is on a VPN that goes through `vpce-A`.
**Strong answer:** the identity is the same and the path is different, so look for a condition on the *network*. Read the denial reason first. *Stabilise:* roll back the policy change, or add `vpce-B` to the condition; say who approves that. *Prevent:* generate the endpoint list from code, and test policy changes against real access logs before enforcing. A weak answer adds more Allows to the role, which can never beat an explicit deny.

**Drill 2. Facts if asked:** `ErrorPortAllocation` on the NAT gateway is above zero at peak. The client opens a new connection per request. All traffic goes through one NAT gateway with one IP. The partner's API has a single IP.
**Strong answer:** a NAT gateway supports about 55,000 simultaneous connections per IP to each unique destination (address, port, protocol). One destination plus no connection reuse exhausts that. *Check:* the metric, and connections by destination. *Stabilise:* more IPs on the NAT gateway, or split traffic across one NAT per zone; tell the partner about new IPs if they use an allowlist. *Fix:* keep-alive and a connection pool. Link to Week 2: it's the same limit as ephemeral ports on a host. "Retrying works" is what hid it.

## K7. Design outline: landing zone

- **Requirements.** 40 teams, self-service in under an hour, provable access to production, cost per team. Ask: how many regions, which regulations, what must not move?
- **Accounts.** An organisation with separate accounts for logging, security, network and shared tooling, then one account per team per environment (or per product and environment). The account is the strongest blast-radius, quota and billing boundary.
- **Network.** One central IPAM hands out non-overlapping ranges. Hub and spoke, production and non-production in separate route domains. Central egress if you need inspection, otherwise local NAT and endpoints. Many teams need no routed network at all: PrivateLink or public APIs with authentication are enough.
- **Humans.** SSO with groups → roles, read-only by default, time-limited elevation to production with approval and a log. No IAM users. One audited break-glass path.
- **Pipelines.** OIDC federation, a role per repository and environment.
- **Guardrails.** *Preventive:* SCPs (no disabling audit logs, only approved regions, no public buckets). *Detective:* configuration checks that open a ticket for the owner. Start detective, measure, then enforce.
- **Self-service.** A pull request or form with team, environment and budget → a vending pipeline creates the account, network, baseline roles, budget alert and a sample repository.
- **Cost.** Allocation comes free with accounts, tags for the rest, a monthly report per team, anomaly alerts.
- **Migration.** New work goes to new accounts from day one. Move the easy stateless services first. Replace long-lived keys in order of risk. Old account: freeze new resources, then drain. Publish progress.
- **Failures.** Vending breaks → a documented manual path · the identity provider is down → break-glass · an SCP blocks production → staged rollout by organisational unit.
- **Tradeoffs.** More accounts mean more isolation and more plumbing · central egress means control and a shared bottleneck · strict guardrails mean safety and exceptions to run.

## K8. Story rubric

The number has a unit and a time period. The rejected option is named. You say what got worse, not only what got better.
