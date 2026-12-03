// pq-tls-audit: probe whether public endpoints negotiate the hybrid
// post-quantum key exchange X25519MLKEM768.
//
// Etiquette: only ordinary TLS handshakes on 443, SMTP STARTTLS on 25/587
// (EHLO + STARTTLS only, nothing after the handshake, no QUIT, no AUTH) and
// implicit TLS on 993/465 (zero application bytes, no login). Hosts probed
// sequentially, 4 handshakes per host, short pauses, at most one retry and
// only on timeout/reset (never on a TLS alert).
package main

import (
	"bufio"
	"bytes"
	"crypto/ecdsa"
	"crypto/ed25519"
	"crypto/rsa"
	"crypto/tls"
	"crypto/x509"
	"encoding/hex"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"net"
	"os"
	"sort"
	"strings"
	"syscall"
	"time"
)

const (
	handshakeTimeout = 5 * time.Second
	pauseBetween     = 400 * time.Millisecond
	pauseHosts       = 1 * time.Second
)

// ---------- targets ----------

// MailEndpoint is a documented mail submission/access host. Mode is
// "smtp-starttls" (587, or 25) or "implicit-tls" (993, 465). If NA is set the
// company runs no such public service and the cell is rendered "n/a".
type MailEndpoint struct {
	Host string `json:"host,omitempty"`
	Port int    `json:"port,omitempty"`
	Mode string `json:"mode,omitempty"`
	NA   string `json:"na,omitempty"`
}

type Company struct {
	Name       string `json:"name"`
	Homepage   string `json:"homepage"`
	API        string `json:"api"`
	Auth       string `json:"auth"`
	MailDomain string `json:"mail_domain"`
	Extra      []struct {
		Surface string `json:"surface"`
		Host    string `json:"host"`
	} `json:"extra"`
	MailSubmit *MailEndpoint `json:"mail_submit,omitempty"`
	MailAccess *MailEndpoint `json:"mail_access,omitempty"`
}

type Targets struct {
	Companies []Company `json:"companies"`
	// Hosts is the flat (category, name, surface, host) layout used by
	// targets-famous.json. A file with a non-empty "hosts" list is probed in
	// flat mode: HTTPS on 443 only, never any mail surface.
	Hosts []FlatHost `json:"hosts,omitempty"`
}

// ---------- results ----------

type HelloInfo struct {
	OfferedGroups []string `json:"offered_groups,omitempty"`
	KeyShares     []string `json:"key_shares,omitempty"`
}

type ServerHelloInfo struct {
	IsHRR         bool   `json:"is_hello_retry_request"`
	SelectedGroup string `json:"selected_group,omitempty"` // key_share group in SH or HRR
	Version       string `json:"version,omitempty"`        // supported_versions if present
	CipherSuite   string `json:"cipher_suite,omitempty"`
	AlertReceived string `json:"alert_received,omitempty"` // if first server record was an alert
	ParseNote     string `json:"parse_note,omitempty"`
	FirstBytesHex string `json:"first_bytes_hex,omitempty"` // truncated, for debugging
}

type CertInfo struct {
	Subject     string   `json:"subject"`
	DNSNames    []string `json:"dns_names,omitempty"`
	KeyType     string   `json:"key_type"`
	SigAlg      string   `json:"signature_algorithm"`
	Issuer      string   `json:"issuer"`
	IssuerOrg   string   `json:"issuer_org"`
	NotAfter    string   `json:"not_after"`
	ChainVerify string   `json:"chain_verify"` // "ok" or error
}

type Probe struct {
	Name              string           `json:"name"`
	OfferedGroups     []string         `json:"offered_groups"`
	MaxVersion        string           `json:"max_version"`
	TimestampUTC      string           `json:"timestamp_utc"`
	Attempts          int              `json:"attempts"`
	OK                bool             `json:"ok"`
	Outcome           string           `json:"outcome"` // ok | refused | inconclusive | not_testable
	ErrorClass        string           `json:"error_class,omitempty"`
	Error             string           `json:"error,omitempty"`
	Version           string           `json:"version,omitempty"`
	Group             string           `json:"group,omitempty"`
	CipherSuite       string           `json:"cipher_suite,omitempty"`
	HelloRetryRequest bool             `json:"hello_retry_request"`
	ALPN              string           `json:"alpn,omitempty"`
	ClientHello       *HelloInfo       `json:"client_hello,omitempty"`
	ServerFirst       *ServerHelloInfo `json:"server_first_flight,omitempty"`
	Cert              *CertInfo        `json:"leaf_cert,omitempty"`
	DurationMS        int64            `json:"duration_ms"`
}

type Target struct {
	Company        string   `json:"company"`
	Category       string   `json:"category,omitempty"` // flat-layout targets only
	Surface        string   `json:"surface"`
	Host           string   `json:"host"`
	Port           int      `json:"port"`
	Mode           string   `json:"mode,omitempty"` // "" (https) | smtp-starttls | implicit-tls
	NotApplicable  string   `json:"not_applicable,omitempty"`
	MailDomain     string   `json:"mail_domain,omitempty"`
	MXRecords      []string `json:"mx_records,omitempty"`
	CNAME          string   `json:"cname,omitempty"`
	AllIPs         []string `json:"all_ips,omitempty"`
	IP             string   `json:"ip,omitempty"`
	EdgeHint       string   `json:"edge_hint,omitempty"`
	PTR            string   `json:"ptr,omitempty"` // flat-layout targets only: reverse DNS of the probed IP
	ResolveErr     string   `json:"resolve_error,omitempty"`
	Classification string   `json:"classification"`
	Probes         []Probe  `json:"probes"`
}

// Run records one invocation that contributed targets to a results file. A
// file built up by partial (-surfaces / -only) runs lists every run; targets
// carry per-probe timestamps.
type Run struct {
	StartedUTC  string `json:"started_utc"`
	FinishedUTC string `json:"finished_utc"`
	GoVersion   string `json:"go_version"`
	Surfaces    string `json:"surfaces"`
	Companies   string `json:"companies"`
}

type Results struct {
	Tool        string   `json:"tool"`
	Vantage     string   `json:"vantage,omitempty"`
	GoVersion   string   `json:"go_version"`
	StartedUTC  string   `json:"started_utc"`
	FinishedUTC string   `json:"finished_utc"`
	Runs        []Run    `json:"runs,omitempty"`
	Targets     []Target `json:"targets"`
}

// ---------- capturing conn ----------

// capConn records the first bytes written (ClientHello) and read (server's
// first flight) so we can inspect key shares and HRR even on failure.
type capConn struct {
	net.Conn
	w, r   bytes.Buffer
	active bool
}

func (c *capConn) Write(p []byte) (int, error) {
	if c.active && c.w.Len() < 8192 {
		c.w.Write(p)
	}
	return c.Conn.Write(p)
}

func (c *capConn) Read(p []byte) (int, error) {
	n, err := c.Conn.Read(p)
	if c.active && n > 0 && c.r.Len() < 8192 {
		c.r.Write(p[:n])
	}
	return n, err
}

func u16(b []byte) int { return int(b[0])<<8 | int(b[1]) }

func groupName(id int) string { return tls.CurveID(id).String() }

// parseClientHello extracts supported_groups and key_share groups.
func parseClientHello(b []byte) *HelloInfo {
	h := &HelloInfo{}
	defer func() { recover() }()
	if len(b) < 9 || b[0] != 0x16 || b[5] != 0x01 {
		return h
	}
	p := b[9:]
	p = p[2+32:]        // version + random
	p = p[1+int(p[0]):] // session id
	p = p[2+u16(p):]    // cipher suites
	p = p[1+int(p[0]):] // compression
	extLen := u16(p)
	p = p[2 : 2+extLen]
	for len(p) >= 4 {
		t, l := u16(p), u16(p[2:])
		d := p[4 : 4+l]
		switch t {
		case 0x000a:
			gl := u16(d)
			for i := 2; i+1 < 2+gl; i += 2 {
				h.OfferedGroups = append(h.OfferedGroups, groupName(u16(d[i:])))
			}
		case 0x0033:
			q := d[2:]
			for len(q) >= 4 {
				g, kl := u16(q), u16(q[2:])
				h.KeyShares = append(h.KeyShares, fmt.Sprintf("%s(%dB)", groupName(g), kl))
				q = q[4+kl:]
			}
		}
		p = p[4+l:]
	}
	return h
}

var hrrRandom, _ = hex.DecodeString("CF21AD74E59A6111BE1D8C021E65B891C2A211167ABB8C5E079E09E2C8A8339C")

func parseServerFirst(b []byte) *ServerHelloInfo {
	s := &ServerHelloInfo{}
	if len(b) == 0 {
		s.ParseNote = "no bytes received from server"
		return s
	}
	n := len(b)
	if n > 64 {
		n = 64
	}
	s.FirstBytesHex = hex.EncodeToString(b[:n])
	defer func() {
		if r := recover(); r != nil {
			s.ParseNote = "truncated/unparseable server hello"
		}
	}()
	if b[0] == 0x15 && len(b) >= 7 {
		s.AlertReceived = tls.AlertError(b[6]).Error()
		return s
	}
	if b[0] != 0x16 || b[5] != 0x02 {
		s.ParseNote = fmt.Sprintf("first record type 0x%02x, handshake type 0x%02x", b[0], b[5])
		return s
	}
	p := b[9:]
	legacyVer := u16(p)
	s.Version = tls.VersionName(uint16(legacyVer))
	random := p[2:34]
	s.IsHRR = bytes.Equal(random, hrrRandom)
	p = p[34:]
	p = p[1+int(p[0]):]
	s.CipherSuite = tls.CipherSuiteName(uint16(u16(p)))
	p = p[3:]
	if len(p) < 2 {
		return s
	}
	extLen := u16(p)
	p = p[2 : 2+extLen]
	for len(p) >= 4 {
		t, l := u16(p), u16(p[2:])
		d := p[4 : 4+l]
		switch t {
		case 0x002b:
			s.Version = tls.VersionName(uint16(u16(d)))
		case 0x0033:
			s.SelectedGroup = groupName(u16(d))
		}
		p = p[4+l:]
	}
	return s
}

// ---------- probes ----------

type probeSpec struct {
	name       string
	curves     []tls.CurveID
	minVersion uint16
	maxVersion uint16
	ciphers    []uint16
	noALPN     bool // mail probes: offer no ALPN (h2 to an IMAP/SMTP server could draw no_application_protocol)
	wantCert   bool // record leaf cert (browser-like probe only)
}

func tls12Suites() []uint16 {
	var ids []uint16
	for _, cs := range tls.CipherSuites() {
		for _, v := range cs.SupportedVersions {
			if v == tls.VersionTLS12 {
				ids = append(ids, cs.ID)
				break
			}
		}
	}
	return ids
}

var specs = []probeSpec{
	{name: "browser_like", curves: []tls.CurveID{tls.X25519MLKEM768, tls.X25519, tls.CurveP256}, minVersion: tls.VersionTLS12, maxVersion: tls.VersionTLS13, wantCert: true},
	{name: "pq_only", curves: []tls.CurveID{tls.X25519MLKEM768}, minVersion: tls.VersionTLS13, maxVersion: tls.VersionTLS13},
	{name: "classical_only", curves: []tls.CurveID{tls.X25519, tls.CurveP256}, minVersion: tls.VersionTLS12, maxVersion: tls.VersionTLS13},
	{name: "max_tls12", curves: []tls.CurveID{tls.X25519, tls.CurveP256}, minVersion: tls.VersionTLS12, maxVersion: tls.VersionTLS12, ciphers: tls12Suites()},
}

func classifyErr(err error) (class string, conclusive bool) {
	var ae tls.AlertError
	if errors.As(err, &ae) {
		return "tls_alert:" + ae.Error(), true
	}
	// An alert received from the peer surfaces as *net.OpError{Op: "remote error"}
	// wrapping an unexported type, not as tls.AlertError.
	var oe *net.OpError
	if errors.As(err, &oe) && oe.Op == "remote error" {
		return "tls_alert:" + strings.TrimPrefix(oe.Err.Error(), "tls: "), true
	}
	var ne net.Error
	if errors.As(err, &ne) && ne.Timeout() {
		return "timeout", false
	}
	if errors.Is(err, syscall.ECONNRESET) || errors.Is(err, io.EOF) || errors.Is(err, syscall.EPIPE) {
		return "reset_or_eof", false
	}
	if errors.Is(err, syscall.ECONNREFUSED) || errors.Is(err, syscall.EHOSTUNREACH) || errors.Is(err, syscall.ENETUNREACH) {
		return "connect_failed", false
	}
	if strings.HasPrefix(err.Error(), "tls:") {
		// Client-side TLS protocol error, e.g. server HRR'd to a group we did not offer.
		return "tls_local:" + err.Error(), true
	}
	return "other", false
}

func describeKey(c *x509.Certificate) string {
	switch k := c.PublicKey.(type) {
	case *rsa.PublicKey:
		return fmt.Sprintf("RSA-%d", k.N.BitLen())
	case *ecdsa.PublicKey:
		return "ECDSA " + k.Curve.Params().Name
	case ed25519.PublicKey:
		return "Ed25519"
	default:
		return fmt.Sprintf("%T", k)
	}
}

func certInfo(host string, chain []*x509.Certificate) *CertInfo {
	if len(chain) == 0 {
		return nil
	}
	leaf := chain[0]
	ci := &CertInfo{
		Subject:  leaf.Subject.CommonName,
		KeyType:  describeKey(leaf),
		SigAlg:   leaf.SignatureAlgorithm.String(),
		Issuer:   leaf.Issuer.CommonName,
		NotAfter: leaf.NotAfter.UTC().Format(time.RFC3339),
	}
	if len(leaf.DNSNames) > 8 {
		ci.DNSNames = append(leaf.DNSNames[:8:8], fmt.Sprintf("...(+%d)", len(leaf.DNSNames)-8))
	} else {
		ci.DNSNames = leaf.DNSNames
	}
	if len(leaf.Issuer.Organization) > 0 {
		ci.IssuerOrg = leaf.Issuer.Organization[0]
	}
	inter := x509.NewCertPool()
	for _, c := range chain[1:] {
		inter.AddCert(c)
	}
	if _, err := leaf.Verify(x509.VerifyOptions{DNSName: host, Intermediates: inter}); err != nil {
		ci.ChainVerify = err.Error()
	} else {
		ci.ChainVerify = "ok"
	}
	return ci
}

// dialFn returns a connection ready for the TLS ClientHello (for SMTP, after STARTTLS).
type dialFn func() (net.Conn, error)

func runProbe(host string, sp probeSpec, dial dialFn) Probe {
	pr := Probe{Name: sp.name, MaxVersion: tls.VersionName(sp.maxVersion)}
	for _, c := range sp.curves {
		pr.OfferedGroups = append(pr.OfferedGroups, c.String())
	}
	for attempt := 1; attempt <= 2; attempt++ {
		pr.Attempts = attempt
		pr.TimestampUTC = time.Now().UTC().Format(time.RFC3339Nano)
		start := time.Now()
		ok, retryable := once(host, sp, dial, &pr)
		pr.DurationMS = time.Since(start).Milliseconds()
		if ok || !retryable || attempt == 2 {
			break
		}
		time.Sleep(pauseBetween)
	}
	return pr
}

func once(host string, sp probeSpec, dial dialFn, pr *Probe) (ok bool, retryable bool) {
	pr.OK, pr.Error, pr.ErrorClass, pr.Outcome = false, "", "", ""
	raw, err := dial()
	if err != nil {
		cls, _ := classifyErr(err)
		pr.ErrorClass, pr.Error = "dial:"+cls, err.Error()
		pr.Outcome = "inconclusive"
		return false, cls == "timeout" || cls == "reset_or_eof"
	}
	defer raw.Close()
	cc := &capConn{Conn: raw, active: true}
	var chain []*x509.Certificate
	cfg := &tls.Config{
		ServerName:         host,
		MinVersion:         sp.minVersion,
		MaxVersion:         sp.maxVersion,
		CurvePreferences:   sp.curves,
		CipherSuites:       sp.ciphers,
		InsecureSkipVerify: true, // verified manually below so chain issues don't hide handshake params
		NextProtos:         []string{"h2", "http/1.1"},
		VerifyConnection: func(cs tls.ConnectionState) error {
			chain = cs.PeerCertificates
			return nil
		},
	}
	if sp.noALPN {
		cfg.NextProtos = nil
	}
	raw.SetDeadline(time.Now().Add(handshakeTimeout))
	tc := tls.Client(cc, cfg)
	err = tc.Handshake()
	pr.ClientHello = parseClientHello(cc.w.Bytes())
	pr.ServerFirst = parseServerFirst(cc.r.Bytes())
	if err != nil {
		cls, conclusive := classifyErr(err)
		pr.ErrorClass, pr.Error = cls, err.Error()
		if conclusive {
			pr.Outcome = "refused"
		} else {
			pr.Outcome = "inconclusive"
		}
		cs := tc.ConnectionState()
		pr.HelloRetryRequest = cs.HelloRetryRequest || (pr.ServerFirst != nil && pr.ServerFirst.IsHRR)
		return false, cls == "timeout" || cls == "reset_or_eof"
	}
	cs := tc.ConnectionState()
	pr.OK, pr.Outcome = true, "ok"
	pr.Version = tls.VersionName(cs.Version)
	pr.Group = cs.CurveID.String()
	if cs.CurveID == 0 {
		pr.Group = "none(RSA kex)"
	}
	pr.CipherSuite = tls.CipherSuiteName(cs.CipherSuite)
	pr.HelloRetryRequest = cs.HelloRetryRequest
	pr.ALPN = cs.NegotiatedProtocol
	if sp.wantCert {
		pr.Cert = certInfo(host, chain)
	}
	return true, false
}

func httpsDial(ip string, port int) dialFn {
	return func() (net.Conn, error) {
		return net.DialTimeout("tcp", net.JoinHostPort(ip, fmt.Sprint(port)), handshakeTimeout)
	}
}

// smtpDial connects, reads banner, EHLO, STARTTLS; returns conn ready for TLS.
// Nothing else is ever sent: no AUTH, no MAIL, and no QUIT (the connection is
// closed after the handshake).
func smtpDial(ip string, port int) dialFn {
	return func() (net.Conn, error) {
		c, err := net.DialTimeout("tcp", net.JoinHostPort(ip, fmt.Sprint(port)), handshakeTimeout)
		if err != nil {
			return nil, err
		}
		c.SetDeadline(time.Now().Add(3 * handshakeTimeout))
		br := bufio.NewReader(c)
		readReply := func() (string, error) {
			var all string
			for {
				line, err := br.ReadString('\n')
				if err != nil {
					return all, err
				}
				all += line
				if len(line) >= 4 && line[3] == ' ' {
					return all, nil
				}
			}
		}
		fail := func(stage, got string, err error) (net.Conn, error) {
			c.Close()
			if err != nil {
				return nil, fmt.Errorf("smtp %s: %w", stage, err)
			}
			return nil, fmt.Errorf("smtp %s: unexpected reply %q", stage, strings.TrimSpace(got))
		}
		if r, err := readReply(); err != nil || !strings.HasPrefix(r, "220") {
			return fail("banner", r, err)
		}
		fmt.Fprintf(c, "EHLO pq-audit.invalid\r\n")
		if r, err := readReply(); err != nil || !strings.HasPrefix(r, "250") {
			return fail("ehlo", r, err)
		} else if !strings.Contains(strings.ToUpper(r), "STARTTLS") {
			return fail("ehlo(no STARTTLS advertised)", r, nil)
		}
		fmt.Fprintf(c, "STARTTLS\r\n")
		if r, err := readReply(); err != nil || !strings.HasPrefix(r, "220") {
			return fail("starttls", r, err)
		}
		if br.Buffered() > 0 {
			c.Close()
			return nil, errors.New("smtp: unexpected data after STARTTLS")
		}
		return c, nil
	}
}

// ---------- target handling ----------

func edgeHint(cname string) string {
	l := strings.ToLower(cname)
	switch {
	case strings.Contains(l, "akamai") || strings.Contains(l, "edgekey") || strings.Contains(l, "edgesuite"):
		return "Akamai"
	case strings.Contains(l, "cloudfront"):
		return "CloudFront"
	case strings.Contains(l, "fastly"):
		return "Fastly"
	case strings.Contains(l, "azurefd") || strings.Contains(l, "azureedge") || strings.Contains(l, "trafficmanager"):
		return "Azure FD/TM"
	case strings.Contains(l, "cloudflare"):
		return "Cloudflare"
	}
	return ""
}

func resolve(t *Target) bool {
	if cn, err := net.LookupCNAME(t.Host); err == nil && strings.TrimSuffix(cn, ".") != t.Host {
		t.CNAME = strings.TrimSuffix(cn, ".")
		t.EdgeHint = edgeHint(cn)
	}
	ips, err := net.LookupIP(t.Host)
	if err != nil {
		t.ResolveErr = err.Error()
		return false
	}
	for _, ip := range ips {
		t.AllIPs = append(t.AllIPs, ip.String())
	}
	for _, ip := range ips {
		if ip.To4() != nil {
			t.IP = ip.String()
			break
		}
	}
	if t.IP == "" {
		t.IP = ips[0].String()
	}
	return true
}

func classify(t *Target) string {
	if t.NotApplicable != "" {
		return "n/a"
	}
	if t.ResolveErr != "" {
		return "error: DNS " + t.ResolveErr
	}
	if len(t.Probes) == 0 {
		return "not probed"
	}
	b := t.Probes[0]
	if b.Outcome == "not_testable" {
		return "not testable from this network"
	}
	if !b.OK {
		return "error: " + b.ErrorClass
	}
	if b.Group == tls.X25519MLKEM768.String() {
		return "PQ"
	}
	if len(t.Probes) > 1 {
		switch t.Probes[1].Outcome {
		case "ok":
			return "classical_preferred_pq_supported"
		case "refused":
			return "classical_only"
		case "inconclusive":
			// The server was offered an X25519MLKEM768 key share in the browser-like
			// probe and chose a classical group anyway; if the PQ-only hello was then
			// reset on both attempts at the same IP while classical succeeded, label
			// it as classical-only but name the mechanism (reset, not alert).
			pq := t.Probes[1]
			if pq.ErrorClass == "reset_or_eof" && pq.Attempts == 2 && len(t.Probes) > 2 && t.Probes[2].OK {
				return "classical_only_reset"
			}
		}
	}
	return "classical_pq_inconclusive"
}

func probeHTTPS(t *Target) {
	if !resolve(t) {
		return
	}
	for i, sp := range specs {
		if i > 0 {
			time.Sleep(pauseBetween)
		}
		t.Probes = append(t.Probes, runProbe(t.Host, sp, httpsDial(t.IP, t.Port)))
	}
}

func probeMail(t *Target) {
	mxs, err := net.LookupMX(t.MailDomain)
	if err != nil || len(mxs) == 0 {
		t.ResolveErr = fmt.Sprintf("MX lookup: %v", err)
		return
	}
	sort.Slice(mxs, func(i, j int) bool {
		if mxs[i].Pref != mxs[j].Pref {
			return mxs[i].Pref < mxs[j].Pref
		}
		return mxs[i].Host < mxs[j].Host
	})
	for _, m := range mxs {
		t.MXRecords = append(t.MXRecords, fmt.Sprintf("%d %s", m.Pref, strings.TrimSuffix(m.Host, ".")))
	}
	t.Host = strings.TrimSuffix(mxs[0].Host, ".")
	if !resolve(t) {
		return
	}
	// Reachability pre-check: a single TCP connect. If port 25 is blocked
	// outbound, record not_testable and send nothing else.
	c, err := net.DialTimeout("tcp", net.JoinHostPort(t.IP, "25"), handshakeTimeout)
	if err != nil {
		t.Probes = append(t.Probes, Probe{
			Name: "smtp_connect", TimestampUTC: time.Now().UTC().Format(time.RFC3339Nano), Attempts: 1,
			Outcome: "not_testable", Error: err.Error(),
			ErrorClass: "outbound port 25 appears blocked from this network",
		})
		return
	}
	c.Close()
	time.Sleep(pauseBetween)
	for i, sp := range mailSpecs("smtp_") {
		if i > 0 {
			time.Sleep(pauseBetween)
		}
		t.Probes = append(t.Probes, runProbe(t.Host, sp, smtpDial(t.IP, 25)))
	}
}

// mailSpecs is the standard 4-probe set, renamed with a prefix and with ALPN off.
func mailSpecs(prefix string) []probeSpec {
	out := make([]probeSpec, len(specs))
	for i, sp := range specs {
		sp.name = prefix + sp.name
		sp.noALPN = true
		out[i] = sp
	}
	return out
}

// isTCPConnectFailure is true when the error came from the TCP connect itself
// (not from the SMTP dialogue or the TLS handshake).
func isTCPConnectFailure(err string) bool {
	return strings.HasPrefix(err, "dial tcp")
}

// probeMailService probes a documented submission (STARTTLS) or access
// (implicit TLS) endpoint. No pre-check connection: if the first probe cannot
// even open TCP (after its one retry) the port is recorded as not testable and
// the remaining probes are skipped.
func probeMailService(t *Target) {
	if !resolve(t) {
		return
	}
	var prefix string
	var dial dialFn
	switch t.Mode {
	case "smtp-starttls":
		prefix, dial = "smtp_", smtpDial(t.IP, t.Port)
	case "implicit-tls":
		prefix, dial = "tls_", httpsDial(t.IP, t.Port)
	default:
		t.ResolveErr = "unknown mode " + t.Mode
		return
	}
	for i, sp := range mailSpecs(prefix) {
		if i > 0 {
			time.Sleep(pauseBetween)
		}
		pr := runProbe(t.Host, sp, dial)
		if i == 0 && !pr.OK && isTCPConnectFailure(pr.Error) {
			pr.Outcome = "not_testable"
			pr.ErrorClass = fmt.Sprintf("TCP connect to port %d failed from this network (%s)", t.Port, strings.TrimPrefix(pr.ErrorClass, "dial:"))
			t.Probes = append(t.Probes, pr)
			return
		}
		t.Probes = append(t.Probes, pr)
	}
}

// ---------- surfaces / merging ----------

var allSurfaces = []string{"homepage", "api", "auth", "extra", "mail", "mail-submit", "mail-access"}

// surfaceSelected: "extra" selects every company-specific extra surface.
func surfaceSelected(want map[string]bool, surface string, isExtra bool) bool {
	if len(want) == 0 {
		return true
	}
	if isExtra && want["extra"] {
		return true
	}
	return want[surface]
}

func splitSet(s string) map[string]bool {
	m := map[string]bool{}
	for _, n := range strings.Split(s, ",") {
		if n = strings.TrimSpace(n); n != "" {
			m[strings.ToLower(n)] = true
		}
	}
	return m
}

func loadResults(path string) (*Results, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	var res Results
	if err := json.Unmarshal(data, &res); err != nil {
		return nil, err
	}
	// Files written before -vantage existed: the first scan was the local one.
	if res.Vantage == "" {
		res.Vantage = "local"
	}
	if len(res.Runs) == 0 {
		res.Runs = []Run{{StartedUTC: res.StartedUTC, FinishedUTC: res.FinishedUTC, GoVersion: res.GoVersion, Surfaces: "all", Companies: "all"}}
	}
	return &res, nil
}

// merge replaces targets with the same company+surface and appends new ones,
// keeping the existing order.
func merge(base *Results, fresh []Target) {
	idx := map[string]int{}
	for i, t := range base.Targets {
		idx[t.Company+"/"+t.Surface] = i
	}
	for _, t := range fresh {
		if i, ok := idx[t.Company+"/"+t.Surface]; ok {
			base.Targets[i] = t
		} else {
			base.Targets = append(base.Targets, t)
		}
	}
}

func writeResults(res *Results, jsonPath, mdPath string) error {
	j, _ := json.MarshalIndent(res, "", "  ")
	if err := os.WriteFile(jsonPath, j, 0o644); err != nil {
		return err
	}
	return os.WriteFile(mdPath, []byte(renderMD(res)), 0o644)
}

func die(err error) {
	fmt.Fprintln(os.Stderr, err)
	os.Exit(1)
}

func main() {
	targetsPath := flag.String("targets", "targets.json", "targets file")
	vantage := flag.String("vantage", "local", "name of the network vantage point; output goes to results-<name>.json and RESULTS-<name>.md")
	outJSON := flag.String("json", "", "output JSON (default results-<vantage>.json)")
	outMD := flag.String("md", "", "output Markdown (default RESULTS-<vantage>.md)")
	only := flag.String("only", "", "comma-separated company names to probe (default all)")
	surfaces := flag.String("surfaces", "", "comma-separated surfaces to probe (default all): "+strings.Join(allSurfaces, ","))
	overwrite := flag.Bool("overwrite", false, "allow a full (unfiltered) run to replace an existing results file for this vantage")
	renderOnly := flag.Bool("render", false, "re-classify and re-render RESULTS-<vantage>.md from results-<vantage>.json (no network)")
	flag.Parse()

	if strings.ContainsAny(*vantage, "/\\ ") || *vantage == "" {
		die(errors.New("-vantage must be a simple name (no spaces or slashes)"))
	}
	if *outJSON == "" {
		*outJSON = "results-" + *vantage + ".json"
	}
	if *outMD == "" {
		*outMD = "RESULTS-" + *vantage + ".md"
	}

	if *renderOnly {
		res, err := loadResults(*outJSON)
		if err != nil {
			die(err)
		}
		for i := range res.Targets {
			res.Targets[i].Classification = classify(&res.Targets[i])
		}
		if err := writeResults(res, *outJSON, *outMD); err != nil {
			die(err)
		}
		fmt.Fprintf(os.Stderr, "re-rendered %s from %s\n", *outMD, *outJSON)
		return
	}

	data, err := os.ReadFile(*targetsPath)
	if err != nil {
		die(err)
	}
	var tg Targets
	if err := json.Unmarshal(data, &tg); err != nil {
		die(err)
	}
	if len(tg.Hosts) > 0 {
		if len(tg.Companies) > 0 {
			die(errors.New("targets file has both \"companies\" and \"hosts\"; use one layout"))
		}
		runFlat(tg.Hosts, *vantage, *outJSON, *outMD, *only, *surfaces, *overwrite)
		return
	}
	wantCo := splitSet(*only)
	wantSurf := splitSet(*surfaces)
	valid := map[string]bool{}
	for _, s := range allSurfaces {
		valid[s] = true
	}
	for _, co := range tg.Companies {
		for _, e := range co.Extra {
			valid[strings.ToLower(e.Surface)] = true
		}
	}
	for s := range wantSurf {
		if !valid[s] {
			die(fmt.Errorf("unknown surface %q (valid: %s, or an extra surface name)", s, strings.Join(allSurfaces, ",")))
		}
	}
	partial := len(wantCo) > 0 || len(wantSurf) > 0

	var base *Results
	if existing, err := loadResults(*outJSON); err == nil {
		if existing.Vantage != *vantage {
			die(fmt.Errorf("%s belongs to vantage %q, not %q", *outJSON, existing.Vantage, *vantage))
		}
		if !partial && !*overwrite {
			die(fmt.Errorf("%s already exists; a full run would replace it. Pass -overwrite, use another -vantage, or select -surfaces/-only to merge", *outJSON))
		}
		if partial {
			base = existing
		}
	} else if !os.IsNotExist(err) {
		die(fmt.Errorf("reading %s: %w", *outJSON, err))
	}

	run := Run{StartedUTC: time.Now().UTC().Format(time.RFC3339), GoVersion: goVersion(), Surfaces: "all", Companies: "all"}
	if len(wantSurf) > 0 {
		run.Surfaces = *surfaces
	}
	if len(wantCo) > 0 {
		run.Companies = *only
	}
	var fresh []Target
	emit := func(t Target, label string) {
		t.Classification = classify(&t)
		fmt.Fprintf(os.Stderr, "probing %-10s %-11s %s ... %s\n", t.Company, t.Surface, label, t.Classification)
		fresh = append(fresh, t)
	}
	for _, co := range tg.Companies {
		if len(wantCo) > 0 && !wantCo[strings.ToLower(co.Name)] {
			continue
		}
		type hs struct {
			surface, host string
			extra         bool
		}
		hosts := []hs{{"homepage", co.Homepage, false}, {"api", co.API, false}, {"auth", co.Auth, false}}
		for _, e := range co.Extra {
			hosts = append(hosts, hs{e.Surface, e.Host, true})
		}
		for _, s := range hosts {
			if !surfaceSelected(wantSurf, strings.ToLower(s.surface), s.extra) {
				continue
			}
			t := Target{Company: co.Name, Surface: s.surface, Host: s.host, Port: 443}
			probeHTTPS(&t)
			emit(t, s.host)
			time.Sleep(pauseHosts)
		}
		if surfaceSelected(wantSurf, "mail", false) {
			t := Target{Company: co.Name, Surface: "mail", MailDomain: co.MailDomain, Port: 25}
			probeMail(&t)
			emit(t, "MX of "+co.MailDomain)
			time.Sleep(pauseHosts)
		}
		for _, m := range []struct {
			surface string
			ep      *MailEndpoint
		}{{"mail-submit", co.MailSubmit}, {"mail-access", co.MailAccess}} {
			if !surfaceSelected(wantSurf, m.surface, false) {
				continue
			}
			if m.ep == nil {
				m.ep = &MailEndpoint{NA: "no endpoint listed in targets.json"}
			}
			t := Target{Company: co.Name, Surface: m.surface, Host: m.ep.Host, Port: m.ep.Port, Mode: m.ep.Mode, NotApplicable: m.ep.NA}
			if t.NotApplicable != "" {
				emit(t, "("+t.NotApplicable+")")
				continue
			}
			probeMailService(&t)
			emit(t, fmt.Sprintf("%s:%d", t.Host, t.Port))
			time.Sleep(pauseHosts)
		}
	}
	run.FinishedUTC = time.Now().UTC().Format(time.RFC3339)

	if base == nil {
		base = &Results{Tool: "pq-tls-audit", Vantage: *vantage, GoVersion: run.GoVersion, StartedUTC: run.StartedUTC, FinishedUTC: run.FinishedUTC}
	}
	base.Runs = append(base.Runs, run)
	merge(base, fresh)
	if err := writeResults(base, *outJSON, *outMD); err != nil {
		die(err)
	}
	fmt.Fprintf(os.Stderr, "wrote %s and %s (vantage %q)\n", *outJSON, *outMD, *vantage)
}
