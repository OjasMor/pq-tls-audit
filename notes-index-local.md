## Verification notes (S&P 500 + Nasdaq-100 homepages, local vantage, 2026-12-03)

Ranked tables, sector and index rates, CDN attribution and the doubtful-row list are in `ANALYSIS-index-local.md`. Constituent sources and per-company domain provenance are in `index-constituents.json`.

OpenSSL 4.1.0 (`/opt/homebrew/opt/openssl@4/bin/openssl`) `s_client -brief`, pinned to the scan IPs, two handshakes per host, 56 hosts: the 40 largest companies (by market cap) whose homepage did not negotiate X25519MLKEM768 (this includes both TLS 1.2-only hosts in the top 100: www.morganstanley.com and www.gilead.com), the 6 remaining hosts whose PQ-only refusal was a TCP reset, and 10 passes across different edges.

**Agrees with Go on all 10 passes.** www.apple.com, www.nvidia.com, www.abc.xyz, www.amazon.com, www.meta.com, www.berkshirehathaway.com, www.micron.com, www.asml.com, www.costco.com and www.coca-colacompany.com negotiated TLS 1.3 with X25519MLKEM768 for both group lists.

**Agrees on all 46 non-PQ hosts.** Offered `X25519MLKEM768:X25519:P-256` (X25519MLKEM768 first), every one chose X25519 or P-256, on the same TLS version Go saw. With `-groups X25519MLKEM768` alone, none negotiated X25519MLKEM768: most TLS 1.3 hosts sent alert 40 (handshake_failure), and the TLS 1.2-only hosts cannot negotiate it at all.

**TCP-reset hosts.** 13 hosts reset or closed the Go PQ-only hello on both attempts; all 13 were checked. Six are TLS 1.2 only by both tools (www.itw.com, www.illumina.com, www.tylertech.com, www.deckers.com, www.biogen.com, www.camdenliving.com), so X25519MLKEM768 is impossible there. The other seven are TLS 1.3 (www.danaher.com, www.mercadolibre.com, www.paccar.com, www.expediagroup.com, corporate.charter.com, www.skyworksinc.com, www.factset.com): OpenSSL's PQ-only hello also got no handshake and no alert. For these seven, both tools show the server choosing a classical group when X25519MLKEM768 was offered first, but neither saw a TLS-level refusal of a PQ-only hello. Read them as "did not negotiate X25519MLKEM768"; whether they lack support or merely do not select it is unresolved.

**Not second-tool checked.** 16 smaller non-PQ hosts (outside the 40 largest, excluding the reset ones) rely on Go alone; they are marked "not checked" in the analysis table.

**FedEx Freight.** Initially excluded (its Wikipedia link redirects to FedEx), then added from its own Wikidata item Q140041598 (fedexfreight.com) and probed in a second `-only` run at 2026-12-03 ~17:08 UTC; it negotiated X25519MLKEM768.

**No errors.** All 514 hosts resolved, completed the browser-like handshake, and presented a certificate that chains to a public root and is valid for the host name.
