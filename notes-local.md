## Analyst notes for scan of 2026-12-03 07:21 UTC (hand-written; appended to RESULTS.md by the renderer)

### Verification scope
- **Checked by a second method (OpenSSL 4.1.0 `s_client`, same IPs as the scan): 10 cells.**
  - Classical-only (3): `graph.microsoft.com`, `login.microsoftonline.com`, `management.azure.com`. OpenSSL saw the same pattern for each: PQ-only hello -> TCP reset (errno 54); mixed offer -> two ClientHellos (HelloRetryRequest) -> `Peer Temp Key: ECDH, prime256v1`. A second login IP (20.190.151.68) also reset a PQ-only hello.
  - PQ pass (7): `www.microsoft.com`, `api.anthropic.com`, `api.openai.com`, `appleid.apple.com`, `signin.aws.amazon.com`, `accounts.google.com`, `iaas.us-ashburn-1.oraclecloud.com`. OpenSSL sent a PQ-only hello, so this confirms PQ *support*; that the server *chooses* it under a mixed offer rests on the Go probe alone.
- **Single-method (Go only):** every other cell, including seven of the eight homepages. An early `www.cloudflare.com` OpenSSL check was not IP-pinned and is not counted.
- **Not tested:** all 8 mail cells. Outbound TCP/25 times out from this network (including to a neutral test host), so the STARTTLS code path has never run against a real server.

### Comparison with prior published results (relayed by coordinator, not independently checked)
- *Sept 2026 scan: login.microsoftonline.com and management.azure.com classical-only, refusing a hybrid-only hello.* **Agrees.** The refusal is a TCP reset, not a TLS alert. graph.microsoft.com behaves the same way.
- *"Dec 3" scan: all eight homepages negotiate X25519MLKEM768 and still accept X25519-only.* **Agrees.** All eight homepages negotiated X25519MLKEM768, and the classical-only hello selected X25519 on all eight. Note the date: our scan ran 2026-12-03 07:21 UTC (evening of 12-02 US time), so a "Dec 3" publication is at most hours older or newer than ours. Check the citation.
- *Mail study (Aug-Sep 2026): Microsoft MX no PQ, Google MX PQ.* **Cannot confirm or contradict**, because port 25 was blocked. For context, Anthropic and OpenAI both route mail to Google (`aspmx.l.google.com`), Oracle uses Proofpoint, and Cloudflare uses its own Email Security.

### Other observations
- `iaas.us-ashburn-1.oraclecloud.com` negotiates PQ, but its classical-only hello got an HRR to P-256: it did not accept the X25519 key share offered (X25519 support itself untested). This does not affect its PQ cell.
- Substitution: `login.oracle.com` is NXDOMAIN; `signon.oracle.com` was used instead.
- Etiquette overage, disclosed: counting the Go test run, the full scan and the OpenSSL checks, some hosts received more than the ~6-handshake budget. graph.microsoft.com and management.azure.com got about 9 each, login.microsoftonline.com about 10 across two IPs, and the three Cloudflare hosts 8-9 (a test run plus the full run). The cause is retries on resets plus the second-method checks. A clean re-run of `go run .` sends 4 handshakes per host, plus a retry where a reset occurs.

## Analyst notes for the mail submission/access scan of 2026-12-03 07:38 UTC (same local vantage)

### What changed
- Added documented client mail endpoints: SMTP submission on :587 (STARTTLS) and IMAP on :993 (implicit TLS). Port 25 is still blocked here, so the MX cells above are still not testable. The STARTTLS code path has now run against real servers, on :587.
- The only commands sent were `EHLO pq-audit.invalid` and `STARTTLS`, followed by the TLS handshake and a close. Nothing was sent on :993 after the handshake. No credentials, no AUTH, no IMAP LOGIN.
- Anthropic, OpenAI and Cloudflare run no public mail service, so their cells are n/a. Amazon SES and OCI Email Delivery are send-only, so their access cells are n/a.

### Results
- **Google is the only company whose mail endpoints negotiate X25519MLKEM768** (smtp.gmail.com:587 and imap.gmail.com:993).
- **Microsoft mail matches Microsoft login/Graph/ARM.** The mixed hello gets a HelloRetryRequest to P-256. On a PQ-only hello, smtp.office365.com:587 closes the connection with no TLS alert. Go saw a clean EOF (not a TCP reset) on both attempts and OpenSSL saw `unexpected eof`. The JSON classification is still named `classical_only_reset`, which covers both reset and EOF. outlook.office365.com:993 instead sends a TLS `protocol_version` alert (alert 70), seen by both Go and OpenSSL.
- **Apple and Amazon mail are classical only, although their web surfaces are PQ.** smtp.mail.me.com, imap.mail.me.com and email-smtp.us-east-1.amazonaws.com select X25519 and refuse a PQ-only hello with a TLS alert: `handshake_failure` from Apple, `unexpected_message` from SES.
- **Oracle** smtp.email.us-ashburn-1.oci.oraclecloud.com: HRR to P-256; PQ-only hello -> `unexpected_message` alert.
- Classifier fix made before this scan: alerts received from the server (`remote error: tls: ...`) had been classified "other"/inconclusive because Go does not surface them as `tls.AlertError`. No first-scan result was affected, because no alert occurred in the first scan. The first-scan targets in `results-local.json` are byte-for-byte the same values as before.

### Verification scope (mail)
- OpenSSL 4.1.0 `s_client`, pinned to the scan's IPs, log in `openssl-verification-local.log`:
  - Every Microsoft mail cell was checked with a PQ-only hello and a mixed offer. Both hosts gave `Peer Temp Key: ECDH, prime256v1` on the mixed offer.
  - Both Google passes were checked with a PQ-only hello (`Negotiated TLS1.3 group: X25519MLKEM768`).
- Single-method (Go only): Apple x2, Amazon SES, Oracle.
- OpenSSL `-starttls smtp` sends EHLO and STARTTLS only, with stdin at `</dev/null` and no QUIT. Its log shows the last line of an EHLO reply (`250 SMTPUTF8`, `250 LIMITS ...`) after the handshake. That line is either a reprint of the plaintext reply or a post-TLS EHLO from s_client; it was not determined which. Either way, no command other than EHLO or STARTTLS was sent.

### Load
- Handshakes per mail host, counting retries and the OpenSSL checks:
  - smtp.office365.com: 7 (4, plus one retry on reset, plus 2 OpenSSL).
  - outlook.office365.com: 6.
  - smtp.gmail.com and imap.gmail.com: 5 each.
  - Every other mail host: 4.
- No trial runs hit real hosts. The code was tested against a loopback fake server (`go test`).
- Egress country/ASN is not recorded: getting it would mean sending the scanner's IP to a third-party lookup service, so only the vantage name is recorded.
