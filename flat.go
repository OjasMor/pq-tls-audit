package main

// Flat target layout: a list of (category, name, surface, host) entries, all
// probed on 443 with the standard four HTTPS ClientHellos. Used for
// targets-famous.json. Detected by a non-empty "hosts" key in the targets
// file; the company layout (targets.json) is untouched by anything here.

import (
	"context"
	"errors"
	"fmt"
	"net"
	"os"
	"strings"
	"time"
)

type FlatHost struct {
	Category string `json:"category"`
	Name     string `json:"name"`
	Surface  string `json:"surface"`
	Host     string `json:"host"`
}

// flatEdgeHint extends edgeHint with more CDN/WAF patterns, matched against
// both the CNAME chain target and the probed IP's PTR record.
func flatEdgeHint(cname, ptr string) string {
	for _, s := range []string{cname, ptr} {
		if h := edgeHint(s); h != "" {
			return h
		}
		l := strings.ToLower(s)
		switch {
		case l == "":
		case strings.Contains(l, "akamaitechnologies") || strings.Contains(l, "akadns") || strings.Contains(l, "akamaiedge"):
			return "Akamai"
		case strings.Contains(l, "incapdns") || strings.Contains(l, "imperva"):
			return "Imperva"
		case strings.Contains(l, "elb.amazonaws") || strings.Contains(l, "awsglobalaccelerator") || strings.Contains(l, "compute.amazonaws") || strings.Contains(l, "r.cloudfront") || strings.Contains(l, "amazonaws.com"):
			return "AWS"
		case strings.Contains(l, "1e100.net") || strings.Contains(l, "googleusercontent") || strings.Contains(l, "ghs.google") || strings.Contains(l, "googlehosted"):
			return "Google"
		case strings.Contains(l, "azure") || strings.Contains(l, "msedge") || strings.Contains(l, "cloudapp.net") || strings.Contains(l, "windows.net"):
			return "Azure"
		case strings.Contains(l, "vercel"):
			return "Vercel"
		case strings.Contains(l, "netlify"):
			return "Netlify"
		case strings.Contains(l, "github.io") || strings.Contains(l, "github.com"):
			return "GitHub"
		case strings.Contains(l, "wpengine") || strings.Contains(l, "wpenginepowered"):
			return "WP Engine"
		case strings.Contains(l, "pantheon"):
			return "Pantheon"
		case strings.Contains(l, "hubspot"):
			return "HubSpot"
		case strings.Contains(l, "webflow"):
			return "Webflow"
		case strings.Contains(l, "squarespace"):
			return "Squarespace"
		case strings.Contains(l, "shopify"):
			return "Shopify"
		case strings.Contains(l, "sucuri"):
			return "Sucuri"
		case strings.Contains(l, "volterra"):
			return "F5"
		case strings.Contains(l, "edgecast") || strings.Contains(l, "edgio") || strings.Contains(l, "llnw") || strings.Contains(l, "limelight"):
			return "Edgio/Limelight"
		case strings.Contains(l, "cdn77"):
			return "CDN77"
		case strings.Contains(l, "bunny") || strings.Contains(l, "b-cdn"):
			return "Bunny"
		case strings.Contains(l, "alikunlun") || strings.Contains(l, "aliyun") || strings.Contains(l, "alibaba"):
			return "Alibaba"
		case strings.Contains(l, "chinacache") || strings.Contains(l, "wscdns") || strings.Contains(l, "wsglb"):
			return "Wangsu/ChinaCache"
		}
	}
	return ""
}

func lookupPTR(ip string) string {
	ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
	defer cancel()
	names, err := net.DefaultResolver.LookupAddr(ctx, ip)
	if err != nil || len(names) == 0 {
		return ""
	}
	return strings.TrimSuffix(names[0], ".")
}

func runFlat(hosts []FlatHost, vantage, outJSON, outMD, only, surfaces string, overwrite bool) {
	seen := map[string]bool{}
	validSurf := map[string]bool{}
	for _, h := range hosts {
		if h.Category == "" || h.Name == "" || h.Surface == "" || h.Host == "" {
			die(fmt.Errorf("flat target %+v: category, name, surface and host are all required", h))
		}
		if strings.ContainsAny(h.Host, ":/ ") {
			die(fmt.Errorf("flat target %q: host must be a bare hostname (port 443 is implied)", h.Host))
		}
		k := h.Name + "/" + h.Surface
		if seen[k] {
			die(fmt.Errorf("flat targets: duplicate name/surface %q (results are keyed by it)", k))
		}
		seen[k] = true
		validSurf[strings.ToLower(h.Surface)] = true
	}
	wantCo := splitSet(only)
	wantSurf := splitSet(surfaces)
	for s := range wantSurf {
		if !validSurf[s] {
			die(fmt.Errorf("unknown surface %q for this targets file", s))
		}
	}
	partial := len(wantCo) > 0 || len(wantSurf) > 0

	var base *Results
	if existing, err := loadResults(outJSON); err == nil {
		if existing.Vantage != vantage {
			die(fmt.Errorf("%s belongs to vantage %q, not %q", outJSON, existing.Vantage, vantage))
		}
		if !partial && !overwrite {
			die(fmt.Errorf("%s already exists; a full run would replace it. Pass -overwrite, use another -vantage, or select -surfaces/-only to merge", outJSON))
		}
		if partial {
			base = existing
		}
	} else if !os.IsNotExist(err) {
		die(fmt.Errorf("reading %s: %w", outJSON, err))
	}

	run := Run{StartedUTC: time.Now().UTC().Format(time.RFC3339), GoVersion: goVersion(), Surfaces: "all", Companies: "all"}
	if len(wantSurf) > 0 {
		run.Surfaces = surfaces
	}
	if len(wantCo) > 0 {
		run.Companies = only
	}
	if base == nil {
		base = &Results{Tool: "pq-tls-audit", Vantage: vantage, GoVersion: run.GoVersion, StartedUTC: run.StartedUTC}
	}
	base.Runs = append(base.Runs, run)
	ri := len(base.Runs) - 1

	n := 0
	for _, h := range hosts {
		if len(wantCo) > 0 && !wantCo[strings.ToLower(h.Name)] {
			continue
		}
		if !surfaceSelected(wantSurf, strings.ToLower(h.Surface), false) {
			continue
		}
		if n > 0 {
			time.Sleep(pauseHosts)
		}
		n++
		t := Target{Company: h.Name, Category: h.Category, Surface: h.Surface, Host: h.Host, Port: 443}
		probeHTTPS(&t)
		if t.IP != "" {
			t.PTR = lookupPTR(t.IP)
		}
		t.EdgeHint = flatEdgeHint(t.CNAME, t.PTR)
		t.Classification = classify(&t)
		fmt.Fprintf(os.Stderr, "[%3d] %-28s %-32s ... %s\n", n, h.Name+"/"+h.Surface, h.Host, t.Classification)
		// Checkpoint after every host so an interrupted run never needs
		// already-probed hosts probed again.
		now := time.Now().UTC().Format(time.RFC3339)
		base.Runs[ri].FinishedUTC = now
		base.FinishedUTC = now
		merge(base, []Target{t})
		if err := writeResults(base, outJSON, outMD); err != nil {
			die(err)
		}
	}
	if n == 0 {
		die(errors.New("no flat targets matched -only/-surfaces"))
	}
	fmt.Fprintf(os.Stderr, "wrote %s and %s (vantage %q, %d hosts)\n", outJSON, outMD, vantage, n)
}

// ---------- rendering ----------

func isFlat(r *Results) bool {
	for i := range r.Targets {
		if r.Targets[i].Category != "" {
			return true
		}
	}
	return false
}

// flatBucket maps a classification to a summary bucket.
func flatBucket(t *Target) string {
	switch c := t.Classification; {
	case c == "PQ":
		return "pq"
	case c == "classical_preferred_pq_supported":
		return "supported"
	case c == "classical_only" || c == "classical_only_reset":
		return "classical"
	case c == "classical_pq_inconclusive":
		return "inconclusive"
	default:
		return "error"
	}
}

func browserVersion(t *Target) string {
	if b := probeByName(t, "browser_like"); b != nil && b.OK {
		return b.Version
	}
	return ""
}

func flatVerdict(t *Target) string {
	b := probeByName(t, "browser_like")
	hrr := ""
	if b != nil && b.HelloRetryRequest {
		hrr = " (after HRR)"
	}
	tls12 := ""
	if browserVersion(t) == "TLS 1.2" {
		tls12 = ", TLS 1.2 only"
	}
	switch flatBucket(t) {
	case "pq":
		return "**X25519MLKEM768**" + hrr
	case "supported":
		return b.Group + hrr + " (X25519MLKEM768 supported, not preferred)"
	case "classical":
		v := "**" + b.Group + ": did not negotiate X25519MLKEM768**" + hrr + tls12
		if t.Classification == "classical_only_reset" {
			v += " (PQ-only hello: " + dropKind(probeByName(t, "pq_only")) + " x2)"
		}
		return v
	case "inconclusive":
		return b.Group + hrr + tls12 + " (PQ-only hello inconclusive)"
	}
	v := t.Classification
	if c := probeByName(t, "classical_only"); c != nil && c.OK {
		v += " (but classical-only hello succeeded: " + c.Group + ", " + c.Version + ")"
	}
	return v
}

func renderFlatMD(r *Results) string {
	var sb strings.Builder
	w := func(f string, a ...any) { fmt.Fprintf(&sb, f, a...) }
	vantage := r.Vantage
	title, targetsFile := "Well-known sites", "targets-famous.json"
	if strings.HasPrefix(vantage, "index-") {
		title, targetsFile = "S&P 500 and Nasdaq-100 homepages", "targets-index.json"
	}
	w("# %s: does the browser-like handshake negotiate X25519MLKEM768?\n\n", title)
	w("Vantage: **%s**. Scan: %s to %s (UTC), single vantage point, %s crypto/tls. Generated by `go run . -targets %s -vantage %s`; raw data in `results-%s.json`.\n\n", vantage, r.StartedUTC, r.FinishedUTC, r.GoVersion, targetsFile, vantage, vantage)
	if len(r.Runs) > 1 {
		w("This file merges %d runs from the same vantage (each target's probes carry their own timestamps):\n\n", len(r.Runs))
		for _, run := range r.Runs {
			w("- %s to %s, %s, surfaces: %s, names: %s\n", run.StartedUTC, run.FinishedUTC, run.GoVersion, run.Surfaces, run.Companies)
		}
		w("\n")
	}
	w("Each host on port 443 got four ordinary TLS handshakes: browser-like (offers X25519MLKEM768, X25519, P-256 with key shares for X25519MLKEM768 and X25519), PQ-only (X25519MLKEM768 only, TLS 1.3), classical-only (X25519, P-256) and TLS 1.2 max. ")
	w("Only the hybrid X25519MLKEM768 was offered. A host that \"did not negotiate X25519MLKEM768\" may still support another post-quantum hybrid (e.g. SecP256r1MLKEM768); that was not tested, so read it as \"no X25519MLKEM768\", not \"no post-quantum\".\n\n")

	// Summary.
	cats := []string{}
	byCat := map[string][]*Target{}
	for i := range r.Targets {
		t := &r.Targets[i]
		if _, ok := byCat[t.Category]; !ok {
			cats = append(cats, t.Category)
		}
		byCat[t.Category] = append(byCat[t.Category], t)
	}
	count := func(ts []*Target) map[string]int {
		m := map[string]int{}
		for _, t := range ts {
			m[flatBucket(t)]++
			if browserVersion(t) == "TLS 1.2" {
				m["tls12"]++
			}
		}
		return m
	}
	pct := func(a, b int) string {
		if b == 0 {
			return "-"
		}
		return fmt.Sprintf("%.0f%%", 100*float64(a)/float64(b))
	}
	all := []*Target{}
	for i := range r.Targets {
		all = append(all, &r.Targets[i])
	}
	w("## Summary\n\n")
	w("Columns: **PQ** = browser-like hello negotiated X25519MLKEM768. **Supported, not preferred** = server picked a classical group for the browser-like hello but accepted the PQ-only hello. **No X25519MLKEM768** = classical group chosen and the PQ-only hello refused (TLS alert, or a TCP reset/close on both attempts while the browser-like hello carrying the same key share succeeded at the same IP). **PQ-only inconclusive** = classical group chosen, PQ-only hello timed out or failed ambiguously. **Error** = browser-like hello failed. PQ rate is shown over hosts that answered (excluding errors) and over all hosts.\n\n")
	w("| Category | Hosts | PQ | Supported, not preferred | No X25519MLKEM768 | PQ-only inconclusive | Error | of which TLS 1.2 only | PQ rate (answered) | PQ rate (all) |\n|---|---|---|---|---|---|---|---|---|---|\n")
	row := func(name string, ts []*Target) {
		m := count(ts)
		answered := len(ts) - m["error"]
		w("| %s | %d | %d | %d | %d | %d | %d | %d | %s | %s |\n", name, len(ts), m["pq"], m["supported"], m["classical"], m["inconclusive"], m["error"], m["tls12"], pct(m["pq"], answered), pct(m["pq"], len(ts)))
	}
	for _, c := range cats {
		row(c, byCat[c])
	}
	row("**All**", all)

	// Non-PQ list.
	w("\n## Hosts that did not negotiate X25519MLKEM768\n\n")
	w("| Category | Name | Host | Verdict | PQ-only hello | Cert key | Edge hint |\n|---|---|---|---|---|---|---|\n")
	for _, c := range cats {
		for _, t := range byCat[c] {
			switch flatBucket(t) {
			case "classical", "inconclusive", "supported":
				w("| %s | %s | `%s` | %s | %s | %s | %s |\n", c, t.Company, t.Host, flatVerdict(t), shortOutcome(probeByName(t, "pq_only")), certKey(t), edgeCol(t))
			}
		}
	}

	// Errors.
	w("\n## Hosts where the browser-like handshake failed\n\n")
	w("Not counted as findings; listed so nothing is silently dropped.\n\n| Category | Name | Host | Result |\n|---|---|---|---|\n")
	for _, c := range cats {
		for _, t := range byCat[c] {
			if flatBucket(t) == "error" {
				w("| %s | %s | `%s` | %s |\n", c, t.Company, t.Host, flatVerdict(t))
			}
		}
	}

	// Unusual certs.
	w("\n## Leaf certificates with key types other than RSA-2048 / ECDSA P-256\n\n| Name | Host | Cert key | Sig | Issuer |\n|---|---|---|---|---|\n")
	for i := range r.Targets {
		t := &r.Targets[i]
		b := probeByName(t, "browser_like")
		if b == nil || b.Cert == nil {
			continue
		}
		if k := b.Cert.KeyType; k != "RSA-2048" && k != "ECDSA P-256" {
			w("| %s | `%s` | %s | %s | %s |\n", t.Company, t.Host, k, b.Cert.SigAlg, b.Cert.Issuer)
		}
	}

	// Per-category detail.
	w("\n## Per-host detail\n")
	for _, c := range cats {
		w("\n### %s\n\n", c)
		w("| Name | Surface | Host | IP probed | Edge hint (CNAME / PTR) | TLS | Group | HRR | PQ-only hello | Classical-only hello | TLS 1.2 max | Cert key | Issuer | Chain |\n")
		w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
		for _, t := range byCat[c] {
			b := probeByName(t, "browser_like")
			ver, grp, hrr, iss, chain := "-", "-", "-", "-", "-"
			switch {
			case b != nil && b.OK:
				ver, grp, hrr = b.Version, b.Group, fmt.Sprint(b.HelloRetryRequest)
				if flatBucket(t) == "pq" {
					grp = "**" + grp + "**"
				}
				if b.Cert != nil {
					iss, chain = b.Cert.Issuer, b.Cert.ChainVerify
					if b.Cert.IssuerOrg != "" {
						iss += " (" + b.Cert.IssuerOrg + ")"
					}
				}
			case b != nil:
				grp = "error: " + b.ErrorClass
			case t.ResolveErr != "":
				grp = "DNS: " + t.ResolveErr
			}
			w("| %s | %s | `%s` | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |\n",
				t.Company, t.Surface, t.Host, t.IP, edgeDetail(t), ver, grp, hrr,
				shortOutcome(probeByName(t, "pq_only")), shortOutcome(probeByName(t, "classical_only")),
				shortOutcome(probeByName(t, "max_tls12")), certKey(t), iss, chain)
		}
	}

	w("\n## Caveats\n\n")
	w("- One vantage point, one moment, one IP per host (first IPv4 returned; all four probes pinned to it). Geo-routed or anycast edges can behave differently elsewhere; `all_ips` in the JSON lists every address returned.\n")
	w("- Most of these hosts sit behind a CDN or WAF. A result reflects the TLS stack at the edge that answered, which is often the CDN operator's, not the organisation's own servers. Edge hint comes from CNAME and reverse-DNS patterns only and is blank for many CDN-fronted hosts.\n")
	w("- Only X25519MLKEM768 was offered as a post-quantum option. Other hybrids (SecP256r1MLKEM768, SecP384r1MLKEM1024) were not tested.\n")
	w("- \"No X25519MLKEM768\" via TCP reset is used only when the reset repeated on both attempts and the browser-like hello (same 1216-byte key share) was answered normally at the same IP. Timeouts are always inconclusive.\n")
	w("- The hostname tested is exactly the one listed (apex vs www matters). Where `Chain` is not `ok`, the hostname may not be the one the organisation actually serves; treat that row with care.\n")
	w("- TLS 1.2 max probe offers Go's non-insecure TLS 1.2 suites only; `handshake_failure` there is ambiguous, `protocol_version` means TLS 1.2 is rejected.\n")
	w("- Leaf cert is the one served to Go's signature-algorithm list; dual-cert servers may serve another leaf to other clients.\n")

	vantageLog := "openssl-verification-" + vantage + ".log"
	if log, err := os.ReadFile(vantageLog); err == nil {
		w("\n## Second-method verification (OpenSSL)\n\n")
		w("Run by hand with `openssl s_client -connect IP:443 -servername HOST -groups ... -brief`, pinned to the same IPs as the scan, two handshakes per host (`X25519MLKEM768` alone, then `X25519MLKEM768:X25519:P-256`); full output in `%s`. A successful `-groups X25519MLKEM768` handshake can only have negotiated X25519MLKEM768. Hosts/commands checked:\n\n", vantageLog)
		for _, line := range strings.Split(string(log), "\n") {
			if strings.HasPrefix(line, "===") || strings.HasPrefix(line, "---") {
				w("- %s\n", strings.Trim(line, "=- "))
			}
		}
	}
	if notes, err := os.ReadFile("notes-" + vantage + ".md"); err == nil {
		w("\n%s", notes)
	}
	return sb.String()
}

func certKey(t *Target) string {
	if b := probeByName(t, "browser_like"); b != nil && b.Cert != nil {
		return b.Cert.KeyType
	}
	return "-"
}

func edgeCol(t *Target) string {
	if t.EdgeHint != "" {
		return t.EdgeHint
	}
	return "-"
}

func edgeDetail(t *Target) string {
	parts := []string{}
	if t.EdgeHint != "" {
		parts = append(parts, t.EdgeHint)
	}
	if t.CNAME != "" {
		parts = append(parts, "`"+t.CNAME+"`")
	}
	if t.PTR != "" {
		parts = append(parts, "PTR `"+t.PTR+"`")
	}
	if len(parts) == 0 {
		return "-"
	}
	return strings.Join(parts, " ")
}
