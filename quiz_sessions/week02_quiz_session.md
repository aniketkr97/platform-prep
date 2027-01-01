# Week 2 quiz session: Networking

Last session: 2026-12-31 · Method: Jane Street `socratic-tutor` on `week_packs/week02_networking.md`

## Resume block (paste into a new session after "resume from:")

```
Topic: Networking                        overall: 63% (started at 37%)
1 TCP                    3/5   (started at 2)
2 DNS                    3/5   (started at 3)
3 TLS                    4/5   (started at 1, up on 12-31)
4 Load balancers         3/5   (started at 2)
5 Refused/timeout/reset  3/5   (started at 2)
6 Troubleshooting        3/5   (started at 1, up on 12-31)
Target: 4/5 on every row. 4 needs cold answers with no hints.

Covered: handshake and RTT count, DNS path, dig vs getent, missing intermediate,
  L4 vs L7 with gRPC, bind address, silent drops, tcpdump reading, curl -w timings.
Dropped at my request on 12-31: TIME-WAIT and CLOSE-WAIT. Don't quiz them.
Taught but not quizzed: accept queue, DNS TTL, MTU, conntrack, 502/503/504.
Not covered: reset mid-connection.
12-31: missing intermediate clean. Server time from curl -w correct cold after
  teaching. Shaky: final ACK, dig vs getent (offered a restart as the fix). Failed
  first try: instant refusal (blamed the firewall again).
Not tested on 12-31: L4 vs L7 with gRPC.
Habit to fix: stops at the cause. Better on checks, still not every time.
Format: interview-style questions only, no sorting quizzes.
Next session: refused vs timeout cold with a new scenario, then "URL to response"
  through to the first byte, then L4 vs L7, then the taught-but-not-quizzed topics.
```

## Say it cold: "What happens when you open https://example.com?"

First try: 4 step names only. Last try: Communication 3, Design depth 3, just after reading the model answer.

1. **DNS:** browser cache → `nsswitch.conf` → `/etc/hosts` → `resolv.conf` → resolver → root → TLD (`.com`) → authoritative.
2. **TCP:** SYN, SYN-ACK, **ACK**. 1 round trip.
3. **TLS 1.3:** server sends site cert + intermediate. Client checks the chain to a trusted root, the hostname and the expiry. 1 more round trip.
4. **Request:** hits an L7 load balancer, which picks a healthy backend for each request.
5. **Response:** first byte after about 3 round trips + server time. If it's slow, time each step with `curl -w`.

## Review list (cover the right side, answer aloud)

| Prompt | Answer |
| --- | --- |
| TCP handshake | SYN, SYN-ACK, **ACK**. Three packets, one wait: 1 RTT |
| First byte on a new HTTPS connection, RTT 200 ms | 600 ms + server time: **T**CP, **T**LS, **T**alk |
| `dns=0.002 connect=0.152 tls=0.304 first_byte=0.960` | RTT 150 ms. Last step 656 − 150 = ~506 ms in the server |
| `unable to get local issuer certificate`, browser OK | Server isn't sending the intermediate. `openssl s_client -connect H:443 -servername H -showcerts </dev/null`. Fix **on the server**: site cert + intermediate. Never `verify=False` |
| New gRPC backends get no traffic behind L4 | L4 picks once per **connection**, L7 per **request**. Use a gRPC-aware L7 or client-side balancing |
| `dig` shows the new IP, the app uses the old one | Old line in `/etc/hosts`. Check `getent hosts <name>`, then fix the line. `dig` skips that file |
| Works on localhost, refused instantly from outside | Bound to `127.0.0.1`. `ss -tlnp`. Listen on `0.0.0.0` |
| Connection hangs, tcpdump on the server is empty | Dropped before the host: security group, network ACL or route. Allow the client's IP on that port |
| Connection hangs, tcpdump shows SYNs but no reply | Dropped on the host. `iptables -L -n -v` or `nft list ruleset` |
| (Dropped) `Too many open files`, sockets only climb | `CLOSE-WAIT`: the app never closes. `ss -tanp state close-wait`. Fix the leak |
| (Dropped) `Cannot assign requested address` | Client out of ports, `TIME-WAIT` for 60 s. `ss -tan state time-wait`. Reuse connections |
| `dns=0.004 connect=0.064 tls=0.124 first_byte=0.274` | RTT 60 ms. Server 150 − 60 = 90 ms. Network 184 of 274 ms, so reuse connections first |
| 502 / 503 / 504 | Bad answer / nobody healthy / too slow |

**Memory hooks:** "The server brings the chain, the client brings the root." · "RST means someone said no, silence means someone dropped it." · "Bind decides where I listen, the firewall decides who gets in." · "`dig` asks DNS, `getent` asks like the app."
