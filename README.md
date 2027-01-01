# Platform engineer prep

A twelve-week, hands-on preparation for platform, infrastructure and SRE interviews. No algorithm puzzles: the coding here is the scripting the job actually needs.

Each week has one **pack**: questions first, a lab, two troubleshooting drills, one system design, one story to prepare, and an answer key at the bottom.

## The twelve weeks

| Week | Pack | Lab | Design |
| --- | --- | --- | --- |
| 1 | [Linux and processes](week_packs/week01_linux_processes.md) | Signals, memory, files, cgroups | URL health-check service |
| 2 | [Networking](week_packs/week02_networking.md) | dig, curl, ss, tcpdump | Distributed rate limiter |
| 3 | [Containers](week_packs/week03_containers.md) | Shrink an image, SIGTERM, non-root | Deploy to a VM fleet |
| 4 | [Kubernetes](week_packs/week04_kubernetes.md) | Probes, OOM, drain, HPA | Multi-tenant platform |
| 4b | [Advanced Kubernetes](week_packs/week04b_kubernetes_advanced.md) | None: questions and drills only | A 30-cluster fleet |
| 5 | [CI/CD and infrastructure as code](week_packs/week05_cicd_iac.md) | Pipeline, Terraform locks, Ansible | CI/CD with canary and rollback |
| 6 | [Observability and reliability](week_packs/week06_observability.md) | SLO alerts in Prometheus · **Gate 2** | Metrics and alerting pipeline |
| 7 | [Distributed systems](week_packs/week07_distributed_systems.md) | Raft, etcd leases | Lock and lease service |
| 8 | [Databases, queues and caches](week_packs/week08_databases_queues_caches.md) | Blocked migration, write skew, restore drill | Job scheduler and workflow engine |
| 9 | [Cloud: network, identity, cost](week_packs/week09_cloud_networking_iam_cost.md) | Address plan, routing, account tour · **Gate 3** | Landing zone for 40 teams |
| 10 | [Platform engineering](week_packs/week10_platform_engineering.md) | Argo CD drift, a CRD, finalizers | Internal developer platform |
| 11 | [Security and supply chain](week_packs/week11_security_supply_chain.md) | RBAC, network policy, pod security, signing | Secure path to production |
| 12 | [Operations, capacity, DR](week_packs/week12_operations_capacity_dr.md) | Find the knee, shed load, game day · **Final gate** | Regional disaster recovery |

Also here: [`scripting/`](scripting/README.md), one tested exercise per week, and [`cheat_sheets/`](cheat_sheets), blank one-pagers for weeks 3–12 that you fill from memory.

## How to use it

1. **Recall first.** Answer before you read. Don't scroll to the answer key until you've tried.
2. **Do the labs.** Write a prediction, run the command, explain the difference.
3. **Say it aloud.** Two minutes, recorded. Interviews are spoken.
4. **Space the reviews.** Redo after 1, 3, 7, 14 and 30 days. Clean, shaky or failed: be honest.
5. **Fill in your own stories.** Blanks stay blank until you have a real fact.

Short on time? For a loop in two weeks, do 4, 5, 6 and 10, then the drills from 2 and 8, and one mock a day in the last three days.

## Skills map

Rate yourself 0–3 before you start and again after each phase: 0 never seen it · 1 can explain it · 2 have done it · 3 have debugged it in production. Interviewers probe for 3s, and gaps below 2 in the first block are the ones to close first.

| Block | Topic | Week | Before | After |
| --- | --- | --- | --- | --- |
| **Must have** | Linux: processes, memory, files, systemd | 1 | | |
| | TCP, DNS, TLS, load balancing | 2 | | |
| | Images, namespaces, cgroups | 3 | | |
| | Kubernetes: scheduling, probes, resources, rollout, networking | 4 | | |
| | CI/CD, release strategies, rollback | 5 | | |
| | Terraform: state, modules, drift | 5 | | |
| | Metrics, logs, traces, SLOs, alerting | 6 | | |
| | Scripting: parse, call APIs, retry, run in parallel | all | | |
| | Structured troubleshooting, spoken aloud | all | | |
| **Expected at mid-level and up** | Cloud networking and IAM | 9 | | |
| | Databases: replication, locks, migrations, backups | 8 | | |
| | Queues and caches | 8 | | |
| | Secrets, RBAC, network policy, image security | 11 | | |
| | Incident command, postmortems, on-call | 12 | | |
| | Capacity planning and load testing | 12 | | |
| | System design with numbers and failure modes | all | | |
| **What sets a platform engineer apart** | Platform as a product: golden paths, adoption, saying no | 10 | | |
| | GitOps and policy as code | 10, 11 | | |
| | CRDs, controllers, API design | 10 | | |
| | Consensus, leases, fencing | 7 | | |
| | Supply chain: SBOM, signing, provenance | 11 | | |
| | Cost: allocation, rightsizing, unit cost | 9 | | |
| | Disaster recovery that has been tested | 12 | | |

## Tools

Nothing is needed up front: each lab installs its own in Step 0. Across all weeks: Docker, kind, kubectl, Terraform, Ansible, Prometheus, Alertmanager, etcd, trivy, syft, cosign, Python 3.9+.
