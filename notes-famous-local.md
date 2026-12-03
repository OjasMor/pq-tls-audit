## Verification notes (famous-sites scan, local vantage, 2026-12-03)

OpenSSL 4.1.0 `s_client -brief`, pinned to the scan IPs, two handshakes per host. Checked: all 27 hosts that did not negotiate X25519MLKEM768, the one error host, and 8 passes.

**Agrees with Go on all 8 passes.** www.nsa.gov, www.cisa.gov, www.whitehouse.gov, secure.chase.com, my.1password.com, www.sealsq.com, login.okta.com and pqshield.com negotiated X25519MLKEM768 for both `-groups X25519MLKEM768` and `-groups X25519MLKEM768:X25519:P-256`.

**Agrees: PQ-only hello refused with TLS alert 40 (handshake_failure), classical hello succeeded.** stripe.com, api.stripe.com, dashboard.stripe.com, github.com, api.github.com, slack.com, app.slack.com, login.salesforce.com, falcon.crowdstrike.com, www.fortinet.com, www.wisekey.com, acme-v02.api.letsencrypt.org, www.netflix.com, www.wikipedia.org and www.icbc.com.cn negotiated TLS 1.3 with X25519. www.cyber.gc.ca, registry.npmjs.org, www.dwavequantum.com, www.cigna.com and signin.att.com negotiated TLS 1.2 only.

**Agrees, with a different mechanism.** tuta.com and app.tuta.com answered the OpenSSL PQ-only hello with alert 10 (unexpected_message), matching Go. With the classical list they negotiated P-256 over TLS 1.3. Go's browser-like hello got a HelloRetryRequest to P-256, so the server accepted neither the X25519MLKEM768 key share nor the X25519 one.

**Agrees: TCP reset.** secure.ssa.gov reset the OpenSSL PQ-only hello (`write:errno=54`). The classical hello got TLS 1.2 with P-256. The host appears to be TLS 1.2 only.

**Agrees: TLS 1.2 only.** www.citi.com, online.citi.com and www.morganstanley.com negotiated TLS 1.2 with ECDHE X25519 when offered `-groups X25519MLKEM768:X25519:P-256`, matching Go. These hosts do not support TLS 1.3, so X25519MLKEM768 is impossible on them.

**Ambiguous: second tool inconclusive.** registry-1.docker.io: Go's PQ-only hello got a TCP reset or close on both attempts, while the browser-like hello (same key share) succeeded with X25519. The OpenSSL PQ-only run printed nothing and exited 0: no handshake, but no clear alert or reset either. The classical OpenSSL run got TLS 1.3 with X25519. Treat "no X25519MLKEM768" here as likely but not confirmed by a second tool.

**Error, not a finding.** www.rigetti.com refused all four Go hellos and both OpenSSL hellos with handshake_failure, including the purely classical one. The likely cause is the hostname or SNI choice, or a WAF. It says nothing about key exchange.

**chat.signal.org.** Negotiated X25519MLKEM768, but its leaf certificate does not chain to a public root. Signal's service uses its own CA, which its apps pin, so this is expected and not a defect.

**CDN attribution.** Citi and Morgan Stanley sit on Akamai, as do most of the PQ passes (nsa.gov, cisa.gov, chase.com and others). TLS 1.3 being off there is therefore a per-property customer setting, not an Akamai limitation. registry.npmjs.org and www.dwavequantum.com sit on Cloudflare address space. Cloudflare negotiates X25519MLKEM768 by default, so the TLS 1.2 cap is likely a setting chosen above Cloudflare. For D-Wave that may be its hosting platform's choice rather than D-Wave's: www.dwavequantum.com is a CNAME to `dns.umbraco.io`, the Umbraco Cloud CMS host. acme-v02.api.letsencrypt.org sits on 172.65.0.0/16, which is Cloudflare-registered space, so the classical-only result may come from that front end rather than from Let's Encrypt's own servers. www.icbc.com.cn was served from a Wangsu CDN edge (`wscdns.com`) at this vantage. www.fortinet.com is fronted by FortiWeb Cloud, Fortinet's own WAF service, running on AWS.

**"AWS" edge hints** for slack.com, app.slack.com, falcon.crowdstrike.com, www.wisekey.com, registry-1.docker.io and www.fortinet.com come from EC2 reverse-DNS names. They show where the endpoint is hosted, not that a CDN terminates TLS. Who terminates TLS there (the organisation's own load balancer, an AWS load balancer or a WAF) is unknown.

**Same organisation, different results.** In each pair, one host negotiated X25519MLKEM768 and the other did not:

- www.ssa.gov (Akamai): PQ; secure.ssa.gov (own IP): not
- www.crowdstrike.com (Akamai): PQ; falcon.crowdstrike.com (AWS): not
- www.salesforce.com (Akamai): PQ; login.salesforce.com (own network): not
- www.att.com (Akamai): PQ; signin.att.com (own IP): not
- my.cigna.com (CloudFront): PQ; www.cigna.com (own IP): not
- letsencrypt.org (AWS EC2): PQ; acme-v02.api.letsencrypt.org (Cloudflare-registered address space): not
- hub.docker.com (Cloudflare): PQ; registry-1.docker.io (AWS): not

In six of the seven pairs, the CDN-fronted host passed and the directly hosted one did not. This suggests many passes are largely the CDN operators' doing. Let's Encrypt is the exception: the host that did not negotiate X25519MLKEM768 is the one on CDN address space.
