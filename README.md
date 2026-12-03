# pq-tls-audit

Which public web endpoints negotiate the hybrid post-quantum TLS key exchange X25519MLKEM768: the homepages of 514 of the 515 S&P 500 and Nasdaq-100 companies, 200 well-known sites, and the endpoints of the eight co-signers of the 2026-12-02 statement on post-quantum cryptography.

<p>
  <img src="assets/badge-scan-date.svg" alt="scan: 2026-12-03 UTC">
  <img src="assets/badge-index.svg" alt="X25519MLKEM768: 452 of 514 S&P 500 and Nasdaq-100 homepages">
  <img src="assets/badge-famous.svg" alt="X25519MLKEM768: 172 of 200 well-known hosts">
  <img src="assets/badge-signers.svg" alt="co-signers with every web endpoint tested negotiating X25519MLKEM768: 7 of 8">
</p>

## S&P 500 and Nasdaq-100 homepages

<p align="center">
  <img src="assets/index-homepages.svg" width="100%" alt="452 of 514 S&P 500 and Nasdaq-100 homepage hosts negotiated X25519MLKEM768 on port 443; 62 did not: 35 classical only on TLS 1.3 and 27 TLS 1.2 only. 381 of the 452 that did sit behind a CDN. By sector, the share that negotiated it runs from 97% (Consumer Staples) to 74% (Utilities). The panel lists 57 of the 62 hosts that did not, by ticker and host, largest company first, with tags for the 16 not checked with OpenSSL and the 5 where the PQ-only hello got a reset rather than a TLS alert; the 5 doubtful rows (PDD, MELI, XEL, STLD, CHTR) are only in the table.">
</p>

One scan on 2026-12-03 (16:37 to 17:08 UTC) from one residential network, one IPv4 address per host, port 443 only, homepage host only. Only X25519MLKEM768 was offered, so a host marked classical only did not negotiate X25519MLKEM768; it may still support another post-quantum hybrid that was not tested.

- **Which host.** One host per company: `www.` plus the company's official website domain from Wikidata, cross-checked against the Wikipedia infobox, with 50 domains corrected by hand (each correction is noted in `index-constituents.json`). 515 companies are in the union of the two indices; 514 hosts were scanned. Vylor (VYLR) was not scanned, because no structured source gives its website. Redirects were not followed.
- **The list.** 57 of the 62 hosts that did not negotiate X25519MLKEM768. Rows without a tag were confirmed by a second tool (OpenSSL). **Go only** rows were not checked with OpenSSL. **no alert** rows: both tools saw the server choose a classical group when X25519MLKEM768 was offered first, but the PQ-only hello got a reset rather than a TLS alert. The other 5 rows are doubtful: the measurement stands, but the host may not be the one most people reach as the homepage. They are listed in the table below, and are not in the graphic or the share card.
- **CDNs.** 381 of the 452 hosts that negotiated it (84%) sit behind a CDN, which answers the TLS handshake. Hosts served directly from AWS (2 of 20), Azure (0 of 5) or with no CDN detected (2 of 18) mostly did not. The edge for each host is inferred from DNS names and published IP ranges; see `ANALYSIS-index-local.md`.

<details>
<summary><b>Data behind this graphic, as tables</b> (index, sector and edge totals, and every host that did not negotiate X25519MLKEM768)</summary>

<!-- BEGIN generated:index-summary -->
| Group | Hosts | 🟢 PQ | 🔴 classical only (TLS 1.3) | 🟡 classical only (TLS 1.2 only) | PQ rate |
|---|---|---|---|---|---|
| **All** | 514 | 452 | 35 | 27 | 87.9% |
| S&P 500 | 499 | 439 | 33 | 27 | 88.0% |
| Nasdaq-100 | 100 | 90 | 5 | 5 | 90.0% |
| Top 100 by market cap | 100 | 95 | 3 | 2 | 95.0% |

| Sector (GICS) | Hosts | 🟢 PQ | 🔴 classical only (TLS 1.3) | 🟡 classical only (TLS 1.2 only) | PQ rate |
|---|---|---|---|---|---|
| Consumer Staples | 33 | 32 | 1 | 0 | 97% |
| Information Technology | 83 | 78 | 3 | 2 | 94% |
| Financials | 76 | 71 | 3 | 2 | 93% |
| Communication Services | 19 | 17 | 2 | 0 | 89% |
| Industrials | 87 | 77 | 6 | 4 | 89% |
| Real Estate | 30 | 26 | 2 | 2 | 87% |
| Consumer Discretionary | 49 | 42 | 4 | 3 | 86% |
| Health Care | 61 | 51 | 3 | 7 | 84% |
| Energy | 21 | 17 | 4 | 0 | 81% |
| Materials | 24 | 18 | 3 | 3 | 75% |
| Utilities | 31 | 23 | 4 | 4 | 74% |

Edge in front of each host (from `ANALYSIS-index-local.md`; CDNs in bold). 381 of the 452 hosts that negotiated X25519MLKEM768 (84.3%) are behind a CDN.

| Edge | Hosts | 🟢 PQ | PQ rate | On the edge card |
|---|---|---|---|---|
| **Akamai** | 165 | 161 | 98% | yes |
| **Cloudflare** | 101 | 93 | 92% | yes |
| **CloudFront** | 40 | 40 | 100% | yes |
| **Fastly** | 35 | 34 | 97% | yes |
| **Imperva** | 29 | 28 | 97% | yes |
| AWS (non-CDN) | 20 | 2 | 10% | yes |
| Vercel | 18 | 18 | 100% | no (in footnote) |
| no CDN pattern | 18 | 2 | 11% | yes |
| WP Engine | 17 | 15 | 88% | no (in footnote) |
| **Azure Front Door** | 15 | 15 | 100% | no (in footnote) |
| Pantheon | 13 | 12 | 92% | no (in footnote) |
| **F5 Distributed Cloud** | 9 | 9 | 100% | no (in footnote) |
| Google Cloud (non-CDN) | 8 | 5 | 62% | yes |
| WordPress VIP | 7 | 7 | 100% | no (in footnote) |
| Azure (non-CDN, Traffic Manager/App Service) | 5 | 0 | 0% | yes |
| Squiz | 2 | 2 | 100% | no (fewer than 5 hosts) |
| Webflow | 2 | 2 | 100% | no (fewer than 5 hosts) |
| Netlify | 2 | 1 | 50% | no (fewer than 5 hosts) |
| Acquia | 2 | 2 | 100% | no (fewer than 5 hosts) |
| own edge (Meta) | 1 | 1 | 100% | no (fewer than 5 hosts) |
| **Sucuri** | 1 | 1 | 100% | no (fewer than 5 hosts) |
| own (Netflix) | 1 | 0 | 0% | no (fewer than 5 hosts) |
| **Wangsu/CDNetworks** | 1 | 0 | 0% | no (fewer than 5 hosts) |
| Shopify | 1 | 1 | 100% | no (fewer than 5 hosts) |
| HubSpot | 1 | 1 | 100% | no (fewer than 5 hosts) |
<!-- END generated:index-summary -->

<!-- BEGIN generated:index-table -->
Every homepage host that did not negotiate X25519MLKEM768, largest company first. "Second tool" is the OpenSSL check described under Methodology.

| Rank | Ticker | Company | Index | Host | Status | Group selected | Edge | Second tool | In graphic |
|---|---|---|---|---|---|---|---|---|---|
| 41 | MS | Morgan Stanley | S&P | `www.morganstanley.com` | 🟡 classical only, TLS 1.2 only | X25519 (TLS 1.2) | Akamai | confirmed | yes |
| 52 | NFLX | Netflix | S&P+NDX | `www.netflix.com` | 🔴 classical only | X25519 (TLS 1.3) | own (Netflix) | confirmed | yes |
| 55 | GILD | Gilead Sciences | S&P+NDX | `www.gilead.com` | 🟡 classical only, TLS 1.2 only | X25519 (TLS 1.2) | Cloudflare | confirmed | yes |
| 69 | UNP | Union Pacific Corporation | S&P | `www.up.com` | 🔴 classical only | X25519 (TLS 1.3) | no CDN pattern | confirmed | yes |
| 75 | DHR | Danaher Corporation | S&P | `www.danaher.com` | 🔴 classical only | X25519 (TLS 1.3) | AWS (non-CDN) | classical group chosen by both; no TLS alert (reset) | yes |
| 101 | FTNT | Fortinet | S&P+NDX | `www.fortinet.com` | 🔴 classical only | X25519 (TLS 1.3) | AWS (non-CDN) | confirmed | yes |
| 116 | CVS | CVS Health | S&P | `www.cvshealth.com` | 🟡 classical only, TLS 1.2 only | X25519 (TLS 1.2) | Akamai | confirmed | yes |
| 124 | GD | General Dynamics | S&P | `www.gd.com` | 🔴 classical only | X25519 (TLS 1.3) | AWS (non-CDN) | confirmed | yes |
| 155 | CDNS | Cadence Design Systems | S&P+NDX | `www.cadence.com` | 🟡 classical only, TLS 1.2 only | X25519 (TLS 1.2) | Cloudflare | confirmed | yes |
| 157 | AMT | American Tower | S&P | `www.americantower.com` | 🟡 classical only, TLS 1.2 only | X25519 (TLS 1.2) | Cloudflare | confirmed | yes |
| 166 | ITW | Illinois Tool Works | S&P | `www.itw.com` | 🟡 classical only, TLS 1.2 only | X25519 (TLS 1.2) | no CDN pattern | confirmed | yes |
| 170 | FCX | Freeport-McMoRan | S&P | `www.fcx.com` | 🔴 classical only | X25519 (TLS 1.3) | AWS (non-CDN) | confirmed | yes |
| 178 | KMI | Kinder Morgan | S&P | `www.kindermorgan.com` | 🔴 classical only | X25519 (TLS 1.3) | no CDN pattern | confirmed | yes |
| 183 | SLB | Schlumberger | S&P | `www.slb.com` | 🔴 classical only | X25519 (TLS 1.3) | no CDN pattern | confirmed | yes |
| 186 | AEP | American Electric Power | S&P+NDX | `www.aep.com` | 🟡 classical only, TLS 1.2 only | CurveP256 (TLS 1.2) | no CDN pattern | confirmed | yes |
| 190 | CI | Cigna | S&P | `www.thecignagroup.com` | 🔴 classical only | X25519 (TLS 1.3) | no CDN pattern | confirmed | yes |
| 195 | COR | Cencora | S&P | `www.cencora.com` | 🟡 classical only, TLS 1.2 only | CurveP256 (TLS 1.2) | Azure (non-CDN, Traffic Manager/App Service) | confirmed | yes |
| 200 | DLR | Digital Realty | S&P | `www.digitalrealty.com` | 🔴 classical only | X25519 (TLS 1.3) | Azure (non-CDN, Traffic Manager/App Service) | confirmed | yes |
| 216 | PCAR | Paccar | S&P+NDX | `www.paccar.com` | 🔴 classical only | X25519 (TLS 1.3) | AWS (non-CDN) | classical group chosen by both; no TLS alert (reset) | yes |
| 217 | NUE | Nucor | S&P | `www.nucor.com` | 🟡 classical only, TLS 1.2 only | CurveP256 (TLS 1.2) | no CDN pattern | confirmed | yes |
| 242 | LHX | L3Harris | S&P | `www.l3harris.com` | 🟡 classical only, TLS 1.2 only | X25519 (TLS 1.2) | Pantheon | confirmed | yes |
| 258 | VST | Vistra Corp | S&P | `www.vistracorp.com` | 🔴 classical only | X25519 (TLS 1.3) | WP Engine | confirmed | yes |
| 266 | BIIB | Biogen | S&P | `www.biogen.com` | 🟡 classical only, TLS 1.2 only | CurveP256 (TLS 1.2) | AWS (non-CDN) | confirmed | yes |
| 268 | ED | Consolidated Edison | S&P | `www.coned.com` | 🔴 classical only | CurveP256 (TLS 1.3) | Azure (non-CDN, Traffic Manager/App Service) | confirmed | yes |
| 270 | IQV | IQVIA | S&P | `www.iqvia.com` | 🟡 classical only, TLS 1.2 only | CurveP256 (TLS 1.2) | no CDN pattern | confirmed | yes |
| 272 | AMP | Ameriprise Financial | S&P | `www.ameriprise.com` | 🟡 classical only, TLS 1.2 only | X25519 (TLS 1.2) | Cloudflare | confirmed | yes |
| 279 | PAYX | Paychex | S&P+NDX | `www.paychex.com` | 🟡 classical only, TLS 1.2 only | X25519 (TLS 1.2) | Cloudflare | confirmed | yes |
| 280 | PRU | Prudential Financial | S&P | `www.prudential.com` | 🔴 classical only | X25519 (TLS 1.3) | Imperva | confirmed | yes |
| 288 | DHI | D. R. Horton | S&P | `www.drhorton.com` | 🟡 classical only, TLS 1.2 only | X25519 (TLS 1.2) | Cloudflare | confirmed | yes |
| 289 | WEC | WEC Energy Group | S&P | `www.wecenergygroup.com` | 🟡 classical only, TLS 1.2 only | CurveP256 (TLS 1.2) | no CDN pattern | confirmed | yes |
| 293 | PEG | Public Service Enterprise Group | S&P | `www.pseg.com` | 🔴 classical only | X25519 (TLS 1.3) | no CDN pattern | confirmed | yes |
| 306 | MTD | Mettler Toledo | S&P | `www.mt.com` | 🔴 classical only | X25519 (TLS 1.3) | Wangsu/CDNetworks | confirmed | yes |
| 308 | ILMN | Illumina Inc. | S&P | `www.illumina.com` | 🟡 classical only, TLS 1.2 only | CurveP256 (TLS 1.2) | AWS (non-CDN) | confirmed | yes |
| 332 | OTIS | Otis Worldwide | S&P | `www.otis.com` | 🔴 classical only | X25519 (TLS 1.3) | Google Cloud (non-CDN) | confirmed | yes |
| 335 | EXPE | Expedia Group | S&P | `www.expediagroup.com` | 🔴 classical only | X25519 (TLS 1.3) | AWS (non-CDN) | classical group chosen by both; no TLS alert (reset) | yes |
| 336 | DGX | Quest Diagnostics | S&P | `www.questdiagnostics.com` | 🟡 classical only, TLS 1.2 only | CurveP256 (TLS 1.2) | no CDN pattern | confirmed | yes |
| 338 | ATO | Atmos Energy | S&P | `www.atmosenergy.com` | 🟡 classical only, TLS 1.2 only | CurveP256 (TLS 1.2) | no CDN pattern | not checked (Go only) | yes |
| 362 | PPL | PPL Corporation | S&P | `www.pplweb.com` | 🔴 classical only | X25519 (TLS 1.3) | Google Cloud (non-CDN) | not checked (Go only) | yes |
| 392 | WSM | Williams-Sonoma Inc. | S&P | `www.williams-sonomainc.com` | 🟡 classical only, TLS 1.2 only | CurveP256 (TLS 1.2) | Akamai | not checked (Go only) | yes |
| 395 | JBHT | J.B. Hunt | S&P | `www.jbhunt.com` | 🔴 classical only | X25519 (TLS 1.3) | no CDN pattern | not checked (Go only) | yes |
| 401 | SW | Smurfit Westrock | S&P | `www.smurfitwestrock.com` | 🔴 classical only | X25519 (TLS 1.3) | Azure (non-CDN, Traffic Manager/App Service) | not checked (Go only) | yes |
| 422 | SWKS | Skyworks Solutions | S&P | `www.skyworksinc.com` | 🔴 classical only | X25519 (TLS 1.3) | AWS (non-CDN) | classical group chosen by both; no TLS alert (reset) | yes |
| 425 | TPL | Texas Pacific Land Corporation | S&P | `www.texaspacific.com` | 🔴 classical only | X25519 (TLS 1.3) | AWS (non-CDN) | not checked (Go only) | yes |
| 435 | CF | CF Industries | S&P | `www.cfindustries.com` | 🟡 classical only, TLS 1.2 only | X25519 (TLS 1.2) | Cloudflare | not checked (Go only) | yes |
| 451 | TYL | Tyler Technologies | S&P | `www.tylertech.com` | 🟡 classical only, TLS 1.2 only | CurveP256 (TLS 1.2) | AWS (non-CDN) | confirmed | yes |
| 456 | APA | APA Corporation | S&P | `www.apacorp.com` | 🔴 classical only | X25519 (TLS 1.3) | WP Engine | not checked (Go only) | yes |
| 458 | EG | Everest Group | S&P | `www.everestglobal.com` | 🔴 classical only | X25519 (TLS 1.3) | Azure (non-CDN, Traffic Manager/App Service) | not checked (Go only) | yes |
| 465 | TXT | Textron | S&P | `www.textron.com` | 🔴 classical only | X25519 (TLS 1.3) | no CDN pattern | not checked (Go only) | yes |
| 469 | AVY | Avery Dennison | S&P | `www.averydennison.com` | 🟡 classical only, TLS 1.2 only | X25519 (TLS 1.2) | Akamai | not checked (Go only) | yes |
| 480 | TRMB | Trimble Inc. | S&P | `www.trimble.com` | 🔴 classical only | X25519 (TLS 1.3) | Netlify | not checked (Go only) | yes |
| 491 | FDS | FactSet | S&P | `www.factset.com` | 🔴 classical only | X25519 (TLS 1.3) | AWS (non-CDN) | classical group chosen by both; no TLS alert (reset) | yes |
| 497 | DECK | Deckers Brands | S&P | `www.deckers.com` | 🟡 classical only, TLS 1.2 only | CurveP256 (TLS 1.2) | AWS (non-CDN) | confirmed | yes |
| 498 | HRL | Hormel Foods | S&P | `www.hormelfoods.com` | 🔴 classical only | X25519 (TLS 1.3) | AWS (non-CDN) | not checked (Go only) | yes |
| 502 | CPT | Camden Property Trust | S&P | `www.camdenliving.com` | 🟡 classical only, TLS 1.2 only | CurveP256 (TLS 1.2) | AWS (non-CDN) | confirmed | yes |
| 503 | FRT | Federal Realty Investment Trust | S&P | `www.federalrealty.com` | 🔴 classical only | X25519 (TLS 1.3) | no CDN pattern | not checked (Go only) | yes |
| 506 | NCLH | Norwegian Cruise Line Holdings | S&P | `www.nclhltd.com` | 🔴 classical only | X25519 (TLS 1.3) | AWS (non-CDN) | not checked (Go only) | yes |
| 507 | AOS | A. O. Smith | S&P | `www.aosmith.com` | 🟡 classical only, TLS 1.2 only | X25519 (TLS 1.2) | Cloudflare | not checked (Go only) | yes |

Doubtful rows: the measurement stands, but the host may not be what most people reach as the company's homepage. Not in the graphic or the share card.

| Rank | Ticker | Company | Host | Status | Group selected | Second tool | Why doubtful |
|---|---|---|---|---|---|---|---|
| 106 | PDD | PDD Holdings | `www.pddholdings.com` | 🔴 classical only | X25519 (TLS 1.3) | confirmed | host hand-chosen (Wikidata gives pinduoduo.com, the consumer app); single source. |
| 174 | MELI | Mercado Libre | `www.mercadolibre.com` | 🔴 classical only | X25519 (TLS 1.3) | classical group chosen by both; no TLS alert (reset) | www.mercadolibre.com is a country selector; most users land on country domains (mercadolibre.com.ar, .com.mx); PQ-only refusal seen only as TCP reset. |
| 233 | XEL | Xcel Energy | `www.xcelenergy.com` | 🟡 classical only, TLS 1.2 only | X25519 (TLS 1.2) | confirmed | Wikidata and infobox both give my.xcelenergy.com (customer login host); www chosen by hand. |
| 317 | STLD | Steel Dynamics | `www.steeldynamics.com` | 🔴 classical only | X25519 (TLS 1.3) | confirmed | Wikipedia infobox gives stld.steeldynamics.com; www may not be the canonical landing host. |
| 361 | CHTR | Charter Communications | `corporate.charter.com` | 🔴 classical only | X25519 (TLS 1.3) | classical group chosen by both; no TLS alert (reset) | corporate subdomain (charter.com redirects consumers to Spectrum); PQ-only refusal seen only as TCP reset. |
<!-- END generated:index-table -->

Full per-host results for all 514 hosts: [`RESULTS-index-local.md`](RESULTS-index-local.md). Raw data: [`results-index-local.json`](results-index-local.json). Constituents, domain sources and hand corrections: [`index-constituents.json`](index-constituents.json). Edge attribution, doubtful rows and other observations: [`ANALYSIS-index-local.md`](ANALYSIS-index-local.md). Second-tool notes: [`notes-index-local.md`](notes-index-local.md).

</details>

## 200 well-known sites

<p align="center">
  <img src="assets/famous-sites.svg" width="100%" alt="172 of 200 well-known hosts negotiated X25519MLKEM768 on port 443; 27 did not, 9 of them TLS 1.2 only; 1 error. The classical-only panel lists 20 of the 27 hosts by group: developer infrastructure (github.com, api.github.com, slack.com, app.slack.com, login.salesforce.com), payments (stripe.com, api.stripe.com, dashboard.stripe.com), consumer (www.netflix.com, www.wikipedia.org), banks (www.citi.com, online.citi.com, www.morganstanley.com, all TLS 1.2 only), security vendors (www.wisekey.com, falcon.crowdstrike.com, www.fortinet.com) and government, health and telecom (secure.ssa.gov, www.cyber.gc.ca, www.cigna.com, signin.att.com, all TLS 1.2 only), plus Microsoft's login.microsoftonline.com, graph.microsoft.com and management.azure.com from the signer scan. The negotiated panel shows NSA, CISA, NIST, White House, Login.gov, IRS, FBI, Chase, Bank of America, Wells Fargo, Visa, Mastercard, PayPal, Coinbase, Binance, Kraken, 1Password, Bitwarden, Signal, WhatsApp, Proton, SEALSQ, Arqit, IonQ, PQShield, Palo Alto Networks and Okta.">
</p>

Single scan on 2026-12-03 (UTC) from one residential network, one IP address per host, port 443 only. Only X25519MLKEM768 was offered, so a host marked classical only did not negotiate X25519MLKEM768; it may still support another post-quantum hybrid that was not tested.

- **Classical only panel:** 20 of the 27 hosts that did not negotiate X25519MLKEM768. The other 7 are in the table below with the reason each is left out: four whose result may reflect a CDN or hosting platform front end, the two Tuta hosts, and `registry-1.docker.io`, which a second tool could not confirm. A **TLS 1.2** tag means the host did not offer TLS 1.3, which X25519MLKEM768 requires.
- **Microsoft row:** these three hosts come from the co-signer scan below, not from the 200, and were classical only from both of its vantage points.
- **Negotiated panel:** a selection of organisations. For each one shown, every host tested negotiated X25519MLKEM768; the hosts are listed in the table below.

<details>
<summary><b>Data behind this graphic, as a table</b> (all 27 classical-only hosts, the error, and the organisations shown as negotiated)</summary>

<!-- BEGIN generated:famous-table -->
**172 of 200** hosts negotiated X25519MLKEM768, **27** did not (9 of them TLS 1.2 only) and **1** returned an error.

Hosts that did not negotiate X25519MLKEM768, and the error host:

| Status | Organisation | Host | Selected group | JSON category | In graphic | Note |
|---|---|---|---|---|---|---|
| 🟡 classical only, TLS 1.2 only | SSA | `secure.ssa.gov` | CurveP256 (TLS 1.2) | US government & standards | yes |  |
| 🟡 classical only, TLS 1.2 only | Canada Cyber Centre | `www.cyber.gc.ca` | CurveP256 (TLS 1.2) | US government & standards | yes |  |
| 🟡 classical only, TLS 1.2 only | Citi | `www.citi.com` | X25519 (TLS 1.2) | Banks & payments | yes |  |
| 🟡 classical only, TLS 1.2 only | Citi | `online.citi.com` | X25519 (TLS 1.2) | Banks & payments | yes |  |
| 🟡 classical only, TLS 1.2 only | Morgan Stanley | `www.morganstanley.com` | X25519 (TLS 1.2) | Banks & payments | yes |  |
| 🔴 classical only | ICBC | `www.icbc.com.cn` | X25519 (TLS 1.3) | Banks & payments | no | May reflect the CDN: served from a Wangsu CDN edge (`wscdns.com`) at this vantage. Left out of the graphic. |
| 🔴 classical only | Stripe | `stripe.com` | X25519 (TLS 1.3) | Banks & payments | yes |  |
| 🔴 classical only | Stripe | `api.stripe.com` | X25519 (TLS 1.3) | Banks & payments | yes |  |
| 🔴 classical only | Stripe | `dashboard.stripe.com` | X25519 (TLS 1.3) | Banks & payments | yes |  |
| 🔴 classical only | WISeKey | `www.wisekey.com` | X25519 (TLS 1.3) | PQ / quantum & security vendors | yes |  |
| ⚪ error | Rigetti | `www.rigetti.com` | - | PQ / quantum & security vendors | no | Refused every hello, including purely classical ones; likely hostname, SNI or WAF. Says nothing about key exchange. Not counted as a finding. |
| 🟡 classical only, TLS 1.2 only | D-Wave | `www.dwavequantum.com` | X25519 (TLS 1.2) | PQ / quantum & security vendors | no | May reflect the hosting platform: CNAME to `dns.umbraco.io` (Umbraco Cloud) on Cloudflare address space. Left out of the graphic. |
| 🔴 classical only | CrowdStrike | `falcon.crowdstrike.com` | X25519 (TLS 1.3) | PQ / quantum & security vendors | yes |  |
| 🔴 classical only | Fortinet | `www.fortinet.com` | X25519 (TLS 1.3) | PQ / quantum & security vendors | yes |  |
| 🔴 classical only | Tuta | `tuta.com` | CurveP256 (TLS 1.3) | Privacy & security products | no | Tuta's post-quantum claims concern message encryption, not the TLS transport measured here. Left out of the graphic. |
| 🔴 classical only | Tuta | `app.tuta.com` | CurveP256 (TLS 1.3) | Privacy & security products | no | Tuta's post-quantum claims concern message encryption, not the TLS transport measured here. Left out of the graphic. |
| 🔴 classical only | Let's Encrypt | `acme-v02.api.letsencrypt.org` | X25519 (TLS 1.3) | Privacy & security products | no | May reflect a front end: address in Cloudflare-registered 172.65.0.0/16, not necessarily Let's Encrypt's own servers. Left out of the graphic. |
| 🔴 classical only | GitHub | `github.com` | X25519 (TLS 1.3) | AI labs & developer infra | yes |  |
| 🔴 classical only | GitHub | `api.github.com` | X25519 (TLS 1.3) | AI labs & developer infra | yes |  |
| 🟡 classical only, TLS 1.2 only | npm | `registry.npmjs.org` | X25519 (TLS 1.2) | AI labs & developer infra | no | May reflect a front end: Cloudflare address space, where X25519MLKEM768 is on by default, so the TLS 1.2 cap is likely set above the CDN. Left out of the graphic. |
| 🔴 classical only | Docker Hub | `registry-1.docker.io` | X25519 (TLS 1.3) | AI labs & developer infra | no | Second tool inconclusive: OpenSSL's PQ-only hello got neither a handshake nor a clear alert or reset. Left out of the graphic. |
| 🔴 classical only | Slack | `slack.com` | X25519 (TLS 1.3) | AI labs & developer infra | yes |  |
| 🔴 classical only | Slack | `app.slack.com` | X25519 (TLS 1.3) | AI labs & developer infra | yes |  |
| 🔴 classical only | Salesforce | `login.salesforce.com` | X25519 (TLS 1.3) | AI labs & developer infra | yes |  |
| 🔴 classical only | Netflix | `www.netflix.com` | X25519 (TLS 1.3) | Consumer & media | yes |  |
| 🔴 classical only | Wikipedia | `www.wikipedia.org` | X25519 (TLS 1.3) | Consumer & media | yes |  |
| 🟡 classical only, TLS 1.2 only | Cigna | `www.cigna.com` | CurveP256 (TLS 1.2) | Healthcare & telecom | yes |  |
| 🟡 classical only, TLS 1.2 only | AT&T | `signin.att.com` | CurveP256 (TLS 1.2) | Healthcare & telecom | yes |  |

Also shown in the graphic, from the signer scan (dataset 1), not one of the 200:

| Status | Organisation | Host | Selected group | Vantages |
|---|---|---|---|---|
| 🔴 classical only | Microsoft | `login.microsoftonline.com` | CurveP256 | local and GitHub Actions |
| 🔴 classical only | Microsoft | `graph.microsoft.com` | CurveP256 | local and GitHub Actions |
| 🔴 classical only | Microsoft | `management.azure.com` | CurveP256 | local and GitHub Actions |

Organisations in the "negotiated" panel (every host tested for each of them negotiated X25519MLKEM768):

| Status | Group | Organisation | Hosts |
|---|---|---|---|
| 🟢 PQ | US government | NSA | `www.nsa.gov` |
| 🟢 PQ | US government | CISA | `www.cisa.gov` |
| 🟢 PQ | US government | NIST | `www.nist.gov`, `csrc.nist.gov` |
| 🟢 PQ | US government | White House | `www.whitehouse.gov` |
| 🟢 PQ | US government | Login.gov | `login.gov`, `secure.login.gov` |
| 🟢 PQ | US government | IRS | `www.irs.gov`, `sa.www4.irs.gov` |
| 🟢 PQ | US government | FBI | `www.fbi.gov` |
| 🟢 PQ | Banks and payments | Chase | `www.chase.com`, `secure.chase.com`, `www.jpmorgan.com` |
| 🟢 PQ | Banks and payments | Bank of America | `www.bankofamerica.com`, `secure.bankofamerica.com` |
| 🟢 PQ | Banks and payments | Wells Fargo | `www.wellsfargo.com`, `connect.secure.wellsfargo.com` |
| 🟢 PQ | Banks and payments | Visa | `www.visa.com` |
| 🟢 PQ | Banks and payments | Mastercard | `www.mastercard.com` |
| 🟢 PQ | Banks and payments | PayPal | `www.paypal.com`, `api-m.paypal.com` |
| 🟢 PQ | Crypto | Coinbase | `www.coinbase.com`, `login.coinbase.com`, `api.coinbase.com` |
| 🟢 PQ | Crypto | Binance | `www.binance.com`, `api.binance.com` |
| 🟢 PQ | Crypto | Kraken | `www.kraken.com`, `api.kraken.com` |
| 🟢 PQ | Privacy and messaging | 1Password | `1password.com`, `my.1password.com` |
| 🟢 PQ | Privacy and messaging | Bitwarden | `bitwarden.com`, `vault.bitwarden.com` |
| 🟢 PQ | Privacy and messaging | Signal | `signal.org`, `chat.signal.org` |
| 🟢 PQ | Privacy and messaging | WhatsApp | `www.whatsapp.com`, `web.whatsapp.com` |
| 🟢 PQ | Privacy and messaging | Proton | `proton.me`, `account.proton.me`, `mail.proton.me` |
| 🟢 PQ | PQ and security vendors | SEALSQ | `www.sealsq.com` |
| 🟢 PQ | PQ and security vendors | Arqit | `arqit.uk` |
| 🟢 PQ | PQ and security vendors | IonQ | `ionq.com` |
| 🟢 PQ | PQ and security vendors | PQShield | `pqshield.com` |
| 🟢 PQ | PQ and security vendors | Palo Alto Networks | `www.paloaltonetworks.com` |
| 🟢 PQ | PQ and security vendors | Okta | `www.okta.com`, `login.okta.com` |
<!-- END generated:famous-table -->

Full per-host results for all 200 hosts: [`RESULTS-famous-local.md`](RESULTS-famous-local.md). Raw data: [`results-famous-local.json`](results-famous-local.json).

</details>

## The eight co-signers of the 2026-12-02 statement

<p align="center">
  <img src="assets/signers-matrix.svg" width="100%" alt="Matrix of the eight signers by six surfaces. Amazon, Anthropic, Apple, Cloudflare, Google, OpenAI and Oracle negotiated X25519MLKEM768 on homepage, API and login. Microsoft negotiated it on its homepage only; its API and login were classical only. Inbound mail: PQ for Anthropic, Cloudflare, Google and OpenAI; classical only for Apple, Microsoft and Oracle; not testable for Amazon. Mail submission: PQ for Google; classical only for Amazon, Apple, Microsoft and Oracle; n/a for the rest. Mailbox access: PQ for Google; classical only for Apple and Microsoft; n/a for the rest.">
</p>

Web, mail submission (:587) and mailbox access (:993) cells were measured from two vantage points, a residential network and a GitHub Actions runner, which agreed on every cell. Inbound mail (:25) was measured from the GitHub Actions runner only. Anthropic's and OpenAI's inbound mail is handled by Google and Oracle's by Proofpoint, so those cells reflect those providers' servers. Microsoft's API cell is `graph.microsoft.com`; `management.azure.com` was also classical only.

<details>
<summary><b>Data behind this graphic, as a table</b></summary>

<!-- BEGIN generated:signers-table -->
| Company | Homepage | API | Login | Inbound mail (MX, :25) | Mail submission (:587) | Mailbox access (:993) |
|---|---|---|---|---|---|---|
| Amazon | 🟢 PQ<br>`www.amazon.com` | 🟢 PQ<br>`s3.amazonaws.com` | 🟢 PQ<br>`signin.aws.amazon.com` | ⚪ not testable<br>`amazon-smtp.amazon.com` | 🔴 classical only<br>`email-smtp.us-east-1.amazonaws.com:587` | ⚪ n/a |
| Anthropic | 🟢 PQ<br>`www.anthropic.com` | 🟢 PQ<br>`api.anthropic.com` | 🟢 PQ<br>`console.anthropic.com` | 🟢 PQ<br>`aspmx.l.google.com` (Google-hosted) | ⚪ n/a | ⚪ n/a |
| Apple | 🟢 PQ<br>`www.apple.com` | 🟢 PQ<br>`api.apple-cloudkit.com` | 🟢 PQ<br>`appleid.apple.com` | 🔴 classical only<br>`mx-in.g.apple.com` | 🔴 classical only<br>`smtp.mail.me.com:587` | 🔴 classical only<br>`imap.mail.me.com:993` |
| Cloudflare | 🟢 PQ<br>`www.cloudflare.com` | 🟢 PQ<br>`api.cloudflare.com` | 🟢 PQ<br>`dash.cloudflare.com` | 🟢 PQ<br>`mxa-canary.global.inbound.cf-emailsecurity.net` | ⚪ n/a | ⚪ n/a |
| Google | 🟢 PQ<br>`www.google.com` | 🟢 PQ<br>`www.googleapis.com` | 🟢 PQ<br>`accounts.google.com` | 🟢 PQ<br>`smtp.google.com` | 🟢 PQ<br>`smtp.gmail.com:587` | 🟢 PQ<br>`imap.gmail.com:993` |
| Microsoft | 🟢 PQ<br>`www.microsoft.com` | 🔴 classical only<br>`graph.microsoft.com` | 🔴 classical only<br>`login.microsoftonline.com` | 🔴 classical only<br>`microsoft-com.mail.protection.outlook.com` | 🔴 classical only<br>`smtp.office365.com:587` | 🔴 classical only<br>`outlook.office365.com:993` |
| OpenAI | 🟢 PQ<br>`openai.com` | 🟢 PQ<br>`api.openai.com` | 🟢 PQ<br>`auth.openai.com` | 🟢 PQ<br>`aspmx.l.google.com` (Google-hosted) | ⚪ n/a | ⚪ n/a |
| Oracle | 🟢 PQ<br>`www.oracle.com` | 🟢 PQ<br>`iaas.us-ashburn-1.oraclecloud.com` | 🟢 PQ<br>`signon.oracle.com` | 🔴 classical only<br>`mxa-00069f01.gslb.pphosted.com` (Proofpoint) | 🔴 classical only<br>`smtp.email.us-ashburn-1.oci.oraclecloud.com:587` | ⚪ n/a |

Also tested for Microsoft's API: `management.azure.com`, 🔴 classical only (selected CurveP256).
<!-- END generated:signers-table -->

🟢 **PQ**: the server chose X25519MLKEM768 when offered it alongside classical groups. 🔴 **classical only**: the server chose a classical group and would not complete a handshake that offered only X25519MLKEM768 (post-quantum key exchange not negotiated). ⚪ **n/a**: the company lists no public service of that kind (see `targets.json`). ⚪ **not testable**: no TLS handshake could be completed with that server from either vantage point.

Per-host detail, including the group selected and how the PQ-only hello was refused, is in [Detailed results for the co-signers](#detailed-results-for-the-co-signers) below and in [`RESULTS-local.md`](RESULTS-local.md) and [`RESULTS-github-actions.md`](RESULTS-github-actions.md).

</details>

## The 200 well-known sites by category

<p align="center">
  <img src="assets/famous-categories.svg" width="100%" alt="Share of hosts that negotiated X25519MLKEM768 by category: US government and standards 20 of 22, banks and payments 37 of 44, crypto 17 of 17, PQ, quantum and security vendors 25 of 30, privacy and security products 23 of 26, AI labs and developer infrastructure 22 of 29, consumer and media 14 of 16, healthcare and telecom 14 of 16.">
</p>

Categories are the ones in `targets-famous.json`. The single error is `www.rigetti.com`, which refused every handshake, including purely classical ones.

<details>
<summary><b>Data behind this graphic, as a table</b></summary>

<!-- BEGIN generated:categories-table -->
| Category | Hosts | 🟢 PQ | 🔴 classical only (TLS 1.3) | 🟡 classical only (TLS 1.2 only) | ⚪ error | PQ rate |
|---|---|---|---|---|---|---|
| US government & standards | 22 | 20 | 0 | 2 | 0 | 91% |
| Banks & payments | 44 | 37 | 4 | 3 | 0 | 84% |
| Crypto | 17 | 17 | 0 | 0 | 0 | 100% |
| PQ / quantum & security vendors | 30 | 25 | 3 | 1 | 1 | 83% |
| Privacy & security products | 26 | 23 | 3 | 0 | 0 | 88% |
| AI labs & developer infra | 29 | 22 | 6 | 1 | 0 | 76% |
| Consumer & media | 16 | 14 | 2 | 0 | 0 | 88% |
| Healthcare & telecom | 16 | 14 | 0 | 2 | 0 | 88% |
| **All** | 200 | 172 | 18 | 9 | 1 | 86% |
<!-- END generated:categories-table -->

</details>

## What this shows

- **Most large-company homepages already negotiate it, mostly through their CDN.** 452 of 514 S&P 500 and Nasdaq-100 homepage hosts negotiated X25519MLKEM768 on 2026-12-03, and 381 of those 452 sit behind a CDN. Of the 62 that did not, 27 support only TLS 1.2. Hosts served directly from cloud addresses or with no CDN detected were the least likely to negotiate it.
- **Most well-known sites already negotiate it.** 172 of the 200 hosts negotiated X25519MLKEM768 on 2026-12-03. Of the 27 that did not, 9 support only TLS 1.2, where X25519MLKEM768 is not possible. Many passes sit behind CDNs such as Akamai, CloudFront and Cloudflare (which negotiates it by default), which suggests that a pass often reflects the CDN operator's configuration rather than the organisation's own servers.
- **Seven of the eight signers negotiated it on every web endpoint tested.** Microsoft's homepage negotiated it, but its sign-in (`login.microsoftonline.com`), Microsoft Graph and Azure management endpoints selected the classical group P-256.
- **Mail is behind the web.** Only Google's own mail servers, the Google-hosted inbound mail of Anthropic and OpenAI, and Cloudflare's inbound mail server negotiated X25519MLKEM768. The Microsoft, Apple, Amazon SES and Oracle mail endpoints tested were classical only.
- **The same organisation can give different results on different hosts.** In seven organisations one host negotiated X25519MLKEM768 and another did not (for example `www.ssa.gov` and `secure.ssa.gov`, `www.crowdstrike.com` and `falcon.crowdstrike.com`). In six of the seven pairs the CDN-fronted host was the one that negotiated it.

## Background

On 2026-12-02, eight companies (Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI and Oracle) published a two-sentence [joint statement](https://www.anthropic.com/news/joint-statement-post-quantum-cryptography) supporting US government guidance "urging organizations to move to the algorithms in the National Institute of Standards and Technology (NIST) Post-Quantum Cryptography (PQC) standards and to accelerate the migration as soon as possible". The guidance it links to is a [joint statement](https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities) of the same date from the Office of the National Cyber Director, the NSA and CISA. The companies' statement does not mention their own endpoints or set a deadline. This repository first checked whether those companies' own public endpoints negotiated X25519MLKEM768 as of 2026-12-03 (dataset 1, six surfaces per company, two vantage points). It then ran the same handshakes against 200 hostnames of well-known government agencies, banks, payment and crypto companies, security vendors, AI and developer platforms, consumer services, and healthcare and telecom providers (dataset 2, port 443), and against the homepage host of every S&P 500 and Nasdaq-100 company (dataset 3, 514 hosts, port 443).

## What this does and does not show

This is a point-in-time measurement of TLS key exchange. It records which key-exchange group each server chose and how it responded to a client that offered only post-quantum key exchange. It does not assess any other part of these organisations' security.

Classical key exchange (X25519 and the P-256 elliptic curve) remains secure against today's computers, and there is no public evidence that RSA or elliptic-curve cryptography has been defeated. The concern that post-quantum key exchange addresses is "harvest now, decrypt later": an adversary can record encrypted traffic today and store it in the hope of decrypting it years from now, once a sufficiently large quantum computer exists. Whether recorded traffic can later be decrypted depends on the key exchange, not on the certificate, which is why the key exchange is what this repository measures. For the eight co-signers, the other question is whether their own public endpoints follow the guidance they have endorsed.

X25519MLKEM768 is a hybrid key exchange for TLS 1.3. It combines the classical X25519 elliptic-curve exchange with ML-KEM-768, a post-quantum key-encapsulation mechanism standardized by NIST in FIPS 203, so that the session key stays protected as long as either of the two remains secure (RFC 10024). It requires TLS 1.3, so a host that supports only TLS 1.2 cannot negotiate it.

Only X25519MLKEM768 was offered as a post-quantum option. A host marked classical only did not negotiate X25519MLKEM768; it may support another hybrid, such as SecP256r1MLKEM768, which was not tested.

In dataset 1, every endpoint that completed a handshake also accepted a client offering only classical groups, and also accepted TLS 1.2. Every leaf certificate served was RSA or ECDSA, which are classical signature algorithms. That is normal at this stage of the transition: post-quantum key exchange is being deployed ahead of post-quantum certificates, and servers continue to accept clients that do not yet support it. This is context, not a finding against anyone.

Microsoft has stated that its goal is to "transition products and services to PQC by 2029" ([Microsoft Security blog](https://www.microsoft.com/en-us/security/blog/2026/06/30/microsoft-advances-quantum-safe-security-as-the-risk-timeline-shifts/), Mark Russinovich, 2026-06-30). Its [Azure Front Door documentation](https://learn.microsoft.com/en-us/azure/frontdoor/tls-key-exchange-policy) (dated 2026-11-03) lists X25519MLKEM768 and SecP256r1MLKEM768 in the Standard key exchange policy, which it describes as the default for new and existing profiles. We found no published date for its sign-in (`login.microsoftonline.com`), Microsoft Graph, Azure management or Exchange Online endpoints.

## Detailed results for the co-signers

"Group selected" is the key-exchange group the server chose for a browser-like ClientHello. "PQ-only hello" is what happened when the client offered X25519MLKEM768 and nothing else. The "OpenSSL" column says whether a second tool reproduced the result; the codes are explained under the table. HelloRetryRequest is explained under Methodology. Raw data: `results-local.json`, `results-github-actions.json`; generated reports: `RESULTS-local.md`, `RESULTS-github-actions.md`.

| Company | Surface | Host | Group selected | PQ-only hello | Vantages | OpenSSL |
|---|---|---|---|---|---|---|
| Amazon | Homepage | `www.amazon.com` | X25519MLKEM768 | accepted | both | none |
| Amazon | API | `s3.amazonaws.com` | X25519MLKEM768 | accepted | both | none |
| Amazon | Login | `signin.aws.amazon.com` | X25519MLKEM768 | accepted | both | L2 |
| Amazon | Inbound mail | `amazon-smtp.amazon.com` | no handshake (reset before SMTP greeting) | no handshake | runner only | none |
| Amazon | Submission | `email-smtp.us-east-1.amazonaws.com:587` | X25519 | TLS alert `unexpected_message` | both | L3 |
| Anthropic | Homepage | `www.anthropic.com` | X25519MLKEM768 | accepted | both | none |
| Anthropic | API | `api.anthropic.com` | X25519MLKEM768 | accepted | both | L2 |
| Anthropic | Login | `console.anthropic.com` | X25519MLKEM768 | accepted | both | none |
| Anthropic | App (additional) | `claude.ai` | X25519MLKEM768 | accepted | both | none |
| Anthropic | Inbound mail | `aspmx.l.google.com` (Google) | X25519MLKEM768 | accepted | runner only | none |
| Apple | Homepage | `www.apple.com` | X25519MLKEM768 | accepted | both | none |
| Apple | API | `api.apple-cloudkit.com` | X25519MLKEM768 | accepted | both | none |
| Apple | Login | `appleid.apple.com` | X25519MLKEM768 | accepted | both | L2 |
| Apple | Inbound mail | `mx-in.g.apple.com` | X25519 | TLS alert `handshake_failure` | runner only | none |
| Apple | Submission | `smtp.mail.me.com:587` | X25519 | TLS alert `handshake_failure` | both | L3 |
| Apple | Access | `imap.mail.me.com:993` | X25519 | TLS alert `handshake_failure` | both | L3 |
| Cloudflare | Homepage | `www.cloudflare.com` | X25519MLKEM768 | accepted | both | none |
| Cloudflare | API | `api.cloudflare.com` | X25519MLKEM768 | accepted | both | none |
| Cloudflare | Login | `dash.cloudflare.com` | X25519MLKEM768 | accepted | both | none |
| Cloudflare | Inbound mail | `mxa-canary.global.inbound.cf-emailsecurity.net` | X25519MLKEM768 | accepted | runner only | none |
| Google | Homepage | `www.google.com` | X25519MLKEM768 | accepted | both | none |
| Google | API | `www.googleapis.com` | X25519MLKEM768 | accepted | both | none |
| Google | API (additional) | `generativelanguage.googleapis.com` | X25519MLKEM768 | accepted | both | none |
| Google | Login | `accounts.google.com` | X25519MLKEM768 | accepted | both | L2 |
| Google | Inbound mail | `smtp.google.com` | X25519MLKEM768 | accepted | runner only | none |
| Google | Submission | `smtp.gmail.com:587` | X25519MLKEM768 | accepted | both | L2 |
| Google | Access | `imap.gmail.com:993` | X25519MLKEM768 | accepted | both | L2 |
| Microsoft | Homepage | `www.microsoft.com` | X25519MLKEM768 | accepted | both | L2 |
| Microsoft | Homepage (additional) | `azure.microsoft.com` | X25519MLKEM768 | accepted | both | none |
| Microsoft | API | `graph.microsoft.com` | P-256, after HelloRetryRequest | TCP reset, both attempts | both | L1, R |
| Microsoft | API (additional) | `management.azure.com` | P-256, after HelloRetryRequest | TCP reset, both attempts | both | L1, R |
| Microsoft | Login | `login.microsoftonline.com` | P-256, after HelloRetryRequest | TCP reset, both attempts | both | L1, R |
| Microsoft | Inbound mail | `microsoft-com.mail.protection.outlook.com` | P-256, after HelloRetryRequest | connection closed without a TLS alert, both attempts | runner only | none |
| Microsoft | Submission | `smtp.office365.com:587` | P-256, after HelloRetryRequest | connection closed without a TLS alert, both attempts | both | L1 |
| Microsoft | Access | `outlook.office365.com:993` | P-256, after HelloRetryRequest | TLS alert `protocol_version` | both | L1 |
| OpenAI | Homepage | `openai.com` | X25519MLKEM768 | accepted | both | none |
| OpenAI | API | `api.openai.com` | X25519MLKEM768 | accepted | both | L2 |
| OpenAI | Login | `auth.openai.com` | X25519MLKEM768 | accepted | both | none |
| OpenAI | App (additional) | `chatgpt.com` | X25519MLKEM768 | accepted | both | none |
| OpenAI | Inbound mail | `aspmx.l.google.com` (Google) | X25519MLKEM768 | accepted | runner only | none |
| Oracle | Homepage | `www.oracle.com` | X25519MLKEM768 | accepted | both | none |
| Oracle | API | `iaas.us-ashburn-1.oraclecloud.com` | X25519MLKEM768 | accepted | both | L2 |
| Oracle | Login | `signon.oracle.com` | X25519MLKEM768 | accepted | both | none |
| Oracle | Inbound mail | `mxa-00069f01.gslb.pphosted.com` (Proofpoint) | X25519 | TLS alert `handshake_failure` | runner only | none |
| Oracle | Submission | `smtp.email.us-ashburn-1.oci.oraclecloud.com:587` | P-256, after HelloRetryRequest | TLS alert `unexpected_message` | both | L3 |

OpenSSL codes (full output in `openssl-verification-local.log` and `openssl-checks-github-actions.log`):

- **L1**: OpenSSL 4.1.0 from the local vantage, pinned to the same IP address as the Go probe. Both a PQ-only hello and a mixed offer (X25519MLKEM768, X25519, P-256) were sent, and OpenSSL reproduced the Go result for each.
- **L2**: OpenSSL 4.1.0 from the local vantage, pinned to the same IP address as the Go probe. Only a PQ-only hello was sent, and it completed with X25519MLKEM768. This confirms that the server supports X25519MLKEM768. That the server also chooses it when classical groups are offered alongside rests on the Go probe alone.
- **L3**: OpenSSL, recorded in the local log at 2026-12-03T15:48Z, about eight hours after the scans. Both a PQ-only hello and a mixed offer were sent and the results matched the Go probe (the same TLS alert on the PQ-only hello; X25519 or P-256 on the mixed offer). The log does not record the IP address connected to, the OpenSSL version, or the full command line for this section.
- **R**: OpenSSL 3.5.5 on the GitHub Actions runner, by hostname rather than pinned IP. PQ-only hello: connection reset (`write:errno=104`). Mixed offer: P-256. For `login.microsoftonline.com` and `graph.microsoft.com` OpenSSL reached different IP addresses from the Go probe; for `management.azure.com` it reached the same one.
- **none**: the cell rests on the Go probe alone.

Notes on the signer results:

- The web, submission and access columns were measured from both vantage points, and both gave the same result in every cell. The inbound mail column rests on the GitHub Actions scan alone, because outbound port 25 was blocked on the local network.
- Anthropic's and OpenAI's inbound mail is handled by Google (`aspmx.l.google.com`), so those cells reflect Google's mail servers. Oracle's inbound mail is handled by Proofpoint (`mxa-00069f01.gslb.pphosted.com`), so its MX cell reflects Proofpoint's servers.
- Amazon's MX accepted TCP connections from the GitHub Actions runner but did not complete a TLS handshake: each of the four probes was tried twice, and the error recorded for each is a connection reset while waiting for the SMTP greeting. From the local network, port 25 was blocked.
- Microsoft's API cell is `graph.microsoft.com`. The Azure management API, `management.azure.com`, was also tested and was classical as well.

## Notes on the 200-host scan

The full list, with the IP address probed, CDN hints, certificates and the four handshake results per host, is in [`RESULTS-famous-local.md`](RESULTS-famous-local.md). Hand-written verification notes are in [`notes-famous-local.md`](notes-famous-local.md).

- **Second tool.** OpenSSL 4.1.0 `s_client`, pinned to the scan IPs, was run against all 27 hosts that did not negotiate X25519MLKEM768, the error host and 8 hosts that did (two handshakes each). It agreed with the Go probe on every host except `registry-1.docker.io`, where its PQ-only run was inconclusive (see Limitations).
- **Same organisation, different results.** In each of these pairs, the first host negotiated X25519MLKEM768 and the second did not: `www.ssa.gov` / `secure.ssa.gov`, `www.crowdstrike.com` / `falcon.crowdstrike.com`, `www.salesforce.com` / `login.salesforce.com`, `www.att.com` / `signin.att.com`, `my.cigna.com` / `www.cigna.com`, `letsencrypt.org` / `acme-v02.api.letsencrypt.org`, `hub.docker.com` / `registry-1.docker.io`. In six of the seven, the host that negotiated it is fronted by a CDN (Akamai, CloudFront or Cloudflare). Let's Encrypt is the exception: the host that did not is the one on CDN address space.
- **CDN and platform attribution.** For `www.dwavequantum.com` (Umbraco Cloud CMS on Cloudflare address space), `www.icbc.com.cn` (Wangsu CDN edge), `acme-v02.api.letsencrypt.org` (Cloudflare-registered address space) and `registry.npmjs.org` (Cloudflare address space), the result may reflect a hosting platform or CDN front end rather than the organisation's own servers. They are listed in the table with that caveat and left out of the headline graphic.
- **Tuta.** `tuta.com` and `app.tuta.com` did not negotiate X25519MLKEM768 (HelloRetryRequest to P-256). Tuta's post-quantum claims concern its message encryption, not the TLS transport measured here, so they are listed in the table but left out of the graphic.
- **`chat.signal.org`** negotiated X25519MLKEM768. Its certificate does not chain to a public root because Signal's service uses its own CA, which its apps pin; this is expected.
- **`www.rigetti.com`** refused every handshake, including purely classical ones, from both tools. It is recorded as an error and says nothing about key exchange.

## Methodology

The probe is `main.go` (with `flat.go` for the 200-host and index lists), written in Go 1.27.4 using the standard `crypto/tls` package. For each host, the probe resolves the name, takes the first IPv4 address returned, and sends four TLS handshakes to that one address:

1. **Browser-like**: TLS 1.2 or 1.3, offering X25519MLKEM768, X25519 and P-256, with key shares for X25519MLKEM768 and X25519. This records the group the server chooses and the leaf certificate.
2. **PQ-only**: TLS 1.3, offering only X25519MLKEM768 (a 1216-byte key share).
3. **Classical-only**: offering X25519 and P-256.
4. **TLS 1.2 only**: TLS 1.2 as the maximum version, with X25519 and P-256 and Go's TLS 1.2 cipher suites.

Dataset 1 hostnames come from `targets.json`. Web hosts are probed on port 443. Inbound mail is probed on port 25 at the highest-priority MX record (ties resolved alphabetically), using SMTP STARTTLS. Mail submission uses STARTTLS on port 587 and mailbox access uses implicit TLS (IMAP) on port 993; both use hostnames the providers document for mail clients. Mail probes offer no ALPN.

Dataset 2 hostnames come from `targets-famous.json`, a flat list of (category, name, surface, host) entries: each organisation's homepage plus, where an obvious documented one exists, its login, API or app host. When the targets file has a `hosts` key, the probe runs the same four handshakes on port 443 only and never touches mail ports. Categories are the ones in that file; the display groups in the headline graphic are a regrouping for readability (for example, Stripe is in "Banks & payments" in the file and under "Payments" in the graphic).

Dataset 3 hostnames come from `targets-index.json`, built from the Wikipedia constituent lists of the S&P 500 (revision 1384572480) and the Nasdaq-100 (revision 1381716526), retrieved 2026-12-03: 503 and 101 tickers, 515 companies in the union (share classes counted once). For each company the host is `www.` plus the domain of its Wikidata "official website" (P856), cross-checked against the Wikipedia infobox; all rows were reviewed by hand and 50 domains were corrected (legacy names, investor-relations microsites, subsidiaries). The named subdomain was used where `www.` did not resolve. DNS only: no HTTP request was made and redirects were not followed. The GICS sector is the one in the S&P 500 table, assigned by hand for the 15 Nasdaq-100-only companies; market-cap rank (companiesmarketcap.com, 2026-12-03) is used only for ordering. Per-company sources and every hand correction are in `index-constituents.json`. The edge in front of each host (CDN, hosting platform, cloud address or none detected) is inferred from CNAME and reverse DNS names and from the published IP ranges of Cloudflare, Fastly, AWS (CloudFront and other) and Google, fetched 2026-12-03; the method and the per-edge table are in `ANALYSIS-index-local.md`.

A result is classified as follows (function `classify` in `main.go`):

- **PQ**: the browser-like handshake selected X25519MLKEM768.
- **classical only**: the browser-like handshake selected a classical group, and the PQ-only hello did not complete. Either the server sent a TLS alert, or the server reset or closed the connection on both attempts while the classical-only handshake to the same IP address completed normally. The second condition rules out the reset being caused by the size of the PQ key share, because the browser-like hello carried the same 1216-byte key share and was answered.
- If the PQ-only hello had completed while the browser-like hello selected a classical group, the result would mean "supported but not preferred". No endpoint in any of the three datasets showed that pattern.
- **TLS 1.2 only** (datasets 2 and 3): classical only, and the browser-like handshake completed over TLS 1.2 because the server did not offer TLS 1.3.
- **not testable** or **error**: the port could not be reached, or no TLS handshake could be completed.

In the generated `RESULTS-*.md` files and the JSON `classification` field, "classical only" appears as `classical_only` (TLS alert) or `classical_only_reset` (reset or closed connection), and "not testable" appears as `not testable from this network` or as an `error: ...` string.

A HelloRetryRequest is the server's way, in TLS 1.3, of asking the client to start the handshake again with a key share for a different group, because it did not accept any of the key shares the client sent. A HelloRetryRequest alone is consistent with a server that supports X25519MLKEM768 but prefers something else. The cells marked "after HelloRetryRequest" are classified as classical only because, in addition, their PQ-only hello did not complete. Where the server answered with a HelloRetryRequest to P-256, it accepted neither the X25519MLKEM768 nor the X25519 key share; whether it supports X25519 was not separately tested.

The Go probe recorded the outcome of every result. A second tool, OpenSSL `s_client`, reproduced the results for the dataset 1 cells marked L1, L2, L3 or R in the detailed table, for 36 of the 200 dataset 2 hosts, and for 56 of the 514 dataset 3 hosts, with the limits described above. All other results rest on the Go probe alone.

For dataset 3, OpenSSL 4.1.0 was pinned to the IP address the Go probe used and sent two hellos per host: `-groups X25519MLKEM768:X25519:P-256` (X25519MLKEM768 first) and `-groups X25519MLKEM768`. It was run on the 40 largest companies whose homepage did not negotiate X25519MLKEM768, on the remaining hosts whose PQ-only hello got a reset, and on 10 hosts that negotiated it. It agreed with the Go probe on all 56. "Confirmed" in the dataset 3 table means OpenSSL's mixed offer also got a classical group and its PQ-only hello did not negotiate X25519MLKEM768. For seven TLS 1.3 hosts the PQ-only hello got a reset or close from both tools and never a TLS alert; the five that are not doubtful rows are marked "no alert". 16 smaller hosts were not checked and are marked "Go only". Full output: `openssl-verification-index-local.log`.

Vantage points:

- **local**: a residential network connection (`results-local.json`, `results-famous-local.json`, `results-index-local.json`). Outbound port 25 timed out from this network, including to a neutral test host, so no inbound-mail cell could be tested from here.
- **github-actions**: a GitHub-hosted `ubuntu-latest` runner, triggered by hand through `.github/workflows/scan.yml` (`results-github-actions.json`). According to [GitHub's documentation](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners), standard GitHub-hosted Linux runners run on either Microsoft Azure or Amazon Web Services; which one this job ran on was not recorded. Either way, this vantage point is not independent of one of the companies measured (Microsoft or Amazon). The dataset 2 and dataset 3 host lists were also re-run from a GitHub Actions runner on 2026-12-03 (`results-famous-github-actions.json`, `results-index-github-actions.json`): all 200 famous hosts, and all 513 index hosts in the runner's list, got the same classification as from the local network (`www.fedexfreight.com` was added to the local list afterwards and was not in the runner's list).

Scan times (all 2026-12-03, UTC):

| Run | Vantage | Targets | Start | End |
|---|---|---|---|---|
| Go probe | local | signers: web and inbound mail | 07:21:12 | 07:23:19 |
| OpenSSL | local | signers: web (L1, L2) | 07:23:49 | 07:24:03 |
| Go probe | local | signers: mail submission and access | 07:38:25 | 07:39:02 |
| OpenSSL | local | signers: mail (L1, L2) | 07:39:33 | 07:39:45 |
| Go probe | github-actions | signers: all | 07:46:43 | 07:48:55 |
| OpenSSL | github-actions | signers: Microsoft web (R) | 07:48:55 | 07:49:05 |
| OpenSSL | local | signers: Apple, Amazon SES and Oracle mail (L3) | 15:48:13 | 15:48:55 |
| Go probe | local (`famous-local`) | 200 well-known hosts | 15:56:10 | 16:05:38 |
| OpenSSL | local (`famous-local`) | 36 of the 200 hosts | 16:05:54 | 16:07:25 |
| Go probe | local (`index-local`) | 513 S&P 500 and Nasdaq-100 homepage hosts | 16:37:08 | 17:00:00 |
| OpenSSL | local (`index-local`) | 56 of the 514 hosts | 17:00:21 | 17:02:41 |
| Go probe | local (`index-local`) | FedEx Freight (`www.fedexfreight.com`), added after the first run | 17:08:41 | 17:08:43 |

Each probe in the JSON files carries its own timestamp.

## Limitations

- **One IP address per host per scan.** Each host was tested at the first IPv4 address returned by DNS. Other addresses for the same name can run different configurations. The full list of addresses returned is in the `all_ips` field of each results file.
- **Datasets 2 and 3: two vantage points, one day.** The 200-host scan and the index scan ran from one residential network, and were repeated from a GitHub Actions runner on the same day with identical classifications (513 of the 514 index hosts; FedEx Freight was only scanned locally). The graphics and tables use the local results. Clients elsewhere may reach different servers and see different results.
- **Dataset 3 is the homepage host only.** One host per company, chosen from Wikidata and Wikipedia with 50 hand corrections. A company's logins, APIs, apps, mail and other hostnames were not tested and may behave differently. Five rows are doubtful because the host may not be the one most people reach (PDD, MELI, XEL, STLD, CHTR); they are listed separately in the table and left out of the graphic and share card. The list was repeated from a second vantage (a GitHub Actions runner) with identical classifications for the 513 hosts it covered; the figures shown are from the local scan.
- **Exact hostnames.** Each result applies to the hostname tested. An organisation's other hostnames, including the apex or `www` variant, may behave differently.
- **Only X25519MLKEM768 was offered.** Other post-quantum hybrids (SecP256r1MLKEM768, SecP384r1MLKEM1024) were not tested. "Did not negotiate X25519MLKEM768" is not the same as "no post-quantum support".
- **Edge attribution is inferred.** The CDN or cloud named for each dataset 3 host comes from DNS names and published IP ranges, not from the companies. "AWS, direct" means EC2 or load-balancer address space, where who terminates TLS is unknown; "no CDN detected" is an upper bound on self-hosting.
- **CDN-fronted hosts reflect the CDN's configuration.** Where a host is served through a content delivery network, the TLS handshake is answered by the CDN's servers, not necessarily the organisation's own. In dataset 1, from DNS CNAME records, `www.microsoft.com`, `azure.microsoft.com`, `www.oracle.com` and `signon.oracle.com` were served through Akamai from both vantage points, and `www.apple.com` through Akamai from the GitHub Actions runner; `auth.openai.com` was served through Cloudflare. Most dataset 2 hosts sit behind a CDN or WAF. The generated reports note hosts without a CDN CNAME that sit in CDN address space.
- **Geo-routing.** Many of these names resolve to different servers depending on where the client is. The two dataset 1 vantage points received different IP addresses for most hosts, and in some cases different certificate issuers (for example `login.microsoftonline.com`, which resolved through `www.tm.a.prd.aadg.trafficmanager.net` from the GitHub Actions runner and `login.mso.msidentity.com` from the local network).
- **`registry-1.docker.io` is inconclusive by the second tool.** Go's PQ-only hello got a reset or close on both attempts while the browser-like hello with the same key share succeeded, so the probe classified it as classical only and it is counted in the 27. OpenSSL's PQ-only run produced no handshake but no clear alert or reset either. Treat this result as likely but unconfirmed; it is left out of the headline graphic.
- **Curated hostname lists.** `targets.json` names one documented host per signer and surface, plus a few additional hosts. `targets-famous.json` is a hand-picked list of well-known names, not a sample of the web. Neither is an exhaustive inventory of any organisation's endpoints. For Oracle, `login.oracle.com` did not resolve, so `signon.oracle.com` was used for login.
- **Inbound mail from one vantage only.** Port 25 was tested only from the GitHub Actions runner, and only the highest-priority MX host was tested. For Cloudflare, that was `mxa-canary.global.inbound.cf-emailsecurity.net`, one of four MX records. No inbound-mail cell was checked with OpenSSL.
- **The certificate served may differ by client.** The leaf certificate recorded is the one served to Go's list of signature algorithms. Servers that hold both RSA and ECDSA certificates may serve a different one to other clients.
- **TLS 1.2 results.** The TLS 1.2 probe offers only Go's TLS 1.2 cipher suites. A `handshake_failure` there is ambiguous; only `protocol_version` means TLS 1.2 is rejected.

## Reproduce it

Requirements: Go 1.27.4 or later (as pinned in `go.mod`) for the probe, OpenSSL 3.5 or later for the X25519MLKEM768 checks, and Python 3.9 or later (standard library only) to regenerate the graphics.

Run the signer scan from your own network and give the vantage point a name:

```sh
go run . -vantage <name>
```

Run the 200-host scan (flat mode, port 443 only):

```sh
go run . -targets targets-famous.json -vantage <name>
```

Run the S&P 500 and Nasdaq-100 homepage scan (flat mode, port 443 only):

```sh
go run . -targets targets-index.json -vantage <name>
```

Each writes `results-<name>.json` and `RESULTS-<name>.md`. The tool will not overwrite an existing results file for the same vantage name unless you pass `-overwrite`. Other options:

```sh
go run . -vantage <name> -surfaces mail-submit,mail-access   # probe only some surfaces and merge into the existing file
go run . -vantage <name> -only Microsoft,Google              # probe only some companies
go run . -vantage <name> -render                             # re-render the Markdown from the JSON, no network traffic
go run . -targets targets-famous.json -vantage famous-local -render   # same, for the 200-host results
go test ./...                                                # unit tests against a local fake server, no external network
```

Regenerate the graphics in `assets/` and the generated tables in this README from the committed JSON (no network traffic):

```sh
python3 scripts/make_graphics.py
```

The script reads `results-local.json`, `results-github-actions.json`, `results-famous-local.json`, `results-index-local.json` and `index-constituents.json`, plus three hand-written parts of `ANALYSIS-index-local.md` that the JSON does not carry: the per-edge table, the OpenSSL column and the doubtful-row list. It stops with an error if those disagree with the JSON (every non-PQ host must appear exactly once, with the same TLS version, group and ticker, and the edge totals must add up to the JSON's). It also writes three 1600 x 900 share cards for X: `assets/index-card.svg` and `assets/famous-card.svg`, whose headlines and name lists are set in `scripts/index-card.json` and `scripts/famous-card.json` and checked against the JSON in the same way (a name on the index card must be classified `classical_only`, confirmed by OpenSSL and not doubtful), and `assets/edge-card.svg`. X does not accept SVG, so export them to PNG with a browser at 1600 x 900 (and 3200 x 1800 for a 2x version); the committed exports in `assets/social/` were made with headless Chromium screenshots. Which hosts appear in each panel and how they are grouped is set in lists at the top of the script; every status shown comes from the JSON, and the script stops with an error if a listed host's result does not match the panel it is in.

To run the signer scan from a GitHub-hosted runner, fork the repository and start the `pq-scan` workflow by hand from the Actions tab, or with the GitHub CLI:

```sh
gh workflow run scan.yml
gh run download --name pq-scan-github-actions
```

The workflow uses no secrets and commits nothing. It uploads `results-github-actions.json`, `RESULTS-github-actions.md` and `openssl-checks-github-actions.log` as a build artifact.

To check a single endpoint by hand with OpenSSL (replace the host in `-connect` with an IP address to pin the check to one server):

```sh
# PQ-only hello to Microsoft sign-in (the server resets the connection)
openssl s_client -connect login.microsoftonline.com:443 -servername login.microsoftonline.com \
  -groups X25519MLKEM768 -brief </dev/null

# Mixed offer to Microsoft sign-in (look for "Peer Temp Key: ECDH, prime256v1")
openssl s_client -connect login.microsoftonline.com:443 -servername login.microsoftonline.com \
  -groups X25519MLKEM768:X25519:P-256 -brief </dev/null

# PQ-only hello to Gmail submission over STARTTLS (look for the negotiated group line naming X25519MLKEM768)
openssl s_client -connect smtp.gmail.com:587 -starttls smtp -servername smtp.gmail.com \
  -groups X25519MLKEM768 -brief </dev/null
```

## Scanning etiquette

The probe is designed to place a negligible load on the servers it checks:

- It performs only ordinary TLS handshakes. On SMTP ports it sends `EHLO pq-audit.invalid` and `STARTTLS` and nothing else: no authentication, no mail commands. On port 993 it sends no application data after the handshake. No credentials are used anywhere. The 200-host and index scans touch port 443 only.
- Hosts are probed one at a time, with four handshakes per host, a 400 ms pause between handshakes and a one-second pause between hosts. Each handshake times out after five seconds.
- A handshake is retried at most once, and only after a timeout, reset or closed connection, never after a TLS alert.
- Before probing port 25, the tool opens a single TCP connection to check that the port is reachable. If it is not, nothing else is sent.

During the signer scans published here, some hosts received more than this. Counting a test run, retries after resets and the OpenSSL checks, `graph.microsoft.com` and `management.azure.com` received about nine handshakes each from the local network, `login.microsoftonline.com` about ten across two IP addresses, and the three Cloudflare web hosts eight or nine. These figures are recorded in `notes-local.md`. In the 200-host scan, the 36 hosts checked with OpenSSL received two further handshakes each, and in the index scan, the 56 hosts checked with OpenSSL did too.

## Corrections

If any result in this repository is wrong, or an endpoint's behaviour has changed since 2026-12-03, please open an issue with the host and what you observed. This applies to the organisations concerned and to anyone else. We will re-scan the affected endpoints, update the tables, graphics and results files, and note the change and its date in this README.

## Prior work

Others have reported on some of the same endpoints. We credit them here. We have not independently verified their work, beyond noting that our own scans agree with their results where the two overlap.

- Yuuki Yamashita, ["Harvest Now, Decrypt Later: Post-Quantum TLS on AWS"](https://builder.aws.com/content/3JmTbXMPIkzHPm7ztvE9LV81s1r/harvest-now-decrypt-later-post-quantum-tls-on-aws), AWS Builder Center, 2026-09-24. It reported that `management.azure.com` and `login.microsoftonline.com` chose classical key exchange and refused a connection offering only the hybrid group. Our scans agree; here the PQ-only hello was answered with a TCP reset rather than a TLS alert, and `graph.microsoft.com` behaved the same way.
- Jaehwan Park, Sunghyun Park, Kevin Nam and Doowon Kim, ["They Will See Johnny's Message: A Measurement Study of Post-Quantum Cryptography Across Email Delivery Paths"](https://arxiv.org/abs/2610.36145), arXiv 2610.36145 (v1 2026-10-26, v2 2026-11-13). Across mail relay, submission, access and webmail services of the Tranco top 1M domains, it reported that Google accounts for about 87% of hybrid-capable relay domains and that Microsoft showed no post-quantum support at its measured endpoints. It also reported that Google accepted post-quantum key exchange inbound but did not offer it when sending in the authors' tests. Our inbound-mail results for Google and Microsoft are consistent with its server-side findings.
- JP Caparas, ["Eight tech companies back the move to post-quantum cryptography"](https://news.sulat.com/2026/12/03/post-quantum-joint-statement/), Sulat AI & Tech News, 2026-12-03. It checked one homepage per signer with OpenSSL and reported that all eight negotiated X25519MLKEM768 and also accepted a client offering only X25519. For Amazon and Cloudflare it tested `aws.amazon.com` and `cloudflare.com`, where we tested `www.amazon.com` and `www.cloudflare.com`; on the other six hostnames our scans agree, and all eight of our homepage hosts also negotiated X25519MLKEM768 and selected X25519 when offered only classical groups.

## Repository contents

- `main.go`, `flat.go`, `render.go`: the probe (company layout and flat layout) and the Markdown renderer.
- `mail_test.go`: unit tests for the mail probes against a local fake server.
- `targets.json`: the signer hostnames tested, with notes on substitutions and services that do not exist.
- `targets-famous.json`: the 200 well-known hostnames, by category.
- `targets-index.json`, `index-constituents.json`: the 514 S&P 500 and Nasdaq-100 homepage hosts, and per-company sources (membership, Wikidata and Wikipedia website fields, hand corrections, sector, market-cap rank).
- `results-local.json`, `RESULTS-local.md`, `notes-local.md`: signer scan, local vantage: data, generated report and hand-written notes.
- `results-github-actions.json`, `RESULTS-github-actions.md`: signer scan, GitHub Actions vantage: data and generated report.
- `results-famous-local.json`, `RESULTS-famous-local.md`, `notes-famous-local.md`: 200-host scan: data, generated report and hand-written notes.
- `results-index-local.json`, `RESULTS-index-local.md`, `ANALYSIS-index-local.md`, `notes-index-local.md`: index scan: data, generated report, hand-written analysis (edge attribution, doubtful rows) and verification notes.
- `openssl-verification-local.log`, `openssl-checks-github-actions.log`, `openssl-verification-famous-local.log`, `openssl-verification-index-local.log`: OpenSSL output.
- `scripts/make_graphics.py`: generates the graphics in `assets/` and the generated tables in this README from the JSON.
- `scripts/index-card.json`, `scripts/famous-card.json`: headlines and name lists for the X share cards.
- `assets/`: the generated SVG graphics, share cards and badges; `assets/social/`: PNG exports of the share cards.
- `.github/workflows/scan.yml`: the GitHub Actions workflow.

## Licence

Released under the MIT licence. See `LICENSE`.

## Sources

Pages checked on 2026-12-03 for the claims in this README that do not come from the repository's own data:

- Joint statement from Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI and Oracle (Anthropic, 2026-12-02): https://www.anthropic.com/news/joint-statement-post-quantum-cryptography
- Joint Statement on Recent Advances in Cryptographic and Cybersecurity Capabilities (ONCD, NSA, CISA, 2026-12-02): https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities
- Microsoft Security blog, "Microsoft advances quantum-safe security as the risk timeline shifts" (Mark Russinovich, 2026-06-30): https://www.microsoft.com/en-us/security/blog/2026/06/30/microsoft-advances-quantum-safe-security-as-the-risk-timeline-shifts/
- Azure Front Door, TLS key exchange policy (Microsoft Learn, 2026-11-03): https://learn.microsoft.com/en-us/azure/frontdoor/tls-key-exchange-policy
- GitHub-hosted runners (GitHub Docs): https://docs.github.com/en/actions/concepts/runners/github-hosted-runners
- List of S&P 500 companies (Wikipedia, revision 1384572480): https://en.wikipedia.org/wiki/List_of_S%26P_500_companies
- List of NASDAQ-100 companies (Wikipedia, revision 1381716526): https://en.wikipedia.org/wiki/List_of_NASDAQ-100_companies
- FIPS 203, Module-Lattice-Based Key-Encapsulation Mechanism Standard (NIST, 2024-08-13): https://csrc.nist.gov/pubs/fips/203/final
- RFC 10024, Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3 (X25519MLKEM768; hybrid security definition in Section 3): https://www.rfc-editor.org/rfc/rfc10024.html
- RFC 8446, TLS 1.3, Sections 4.1.1 and 4.1.4 (HelloRetryRequest): https://www.rfc-editor.org/rfc/rfc8446
- Yuuki Yamashita, "Harvest Now, Decrypt Later: Post-Quantum TLS on AWS" (AWS Builder Center, 2026-09-24): https://builder.aws.com/content/3JmTbXMPIkzHPm7ztvE9LV81s1r/harvest-now-decrypt-later-post-quantum-tls-on-aws
- Park, Park, Nam and Kim, "They Will See Johnny's Message" (arXiv 2610.36145; also the source used here for the harvest-now-decrypt-later description): https://arxiv.org/abs/2610.36145
- JP Caparas, "Eight tech companies back the move to post-quantum cryptography" (Sulat AI & Tech News, 2026-12-03): https://news.sulat.com/2026/12/03/post-quantum-joint-statement/
