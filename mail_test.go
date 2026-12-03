package main

// Loopback tests for the mail probe paths. No external network is used.

import (
	"bufio"
	"crypto/ecdsa"
	"crypto/elliptic"
	"crypto/rand"
	"crypto/tls"
	"crypto/x509"
	"crypto/x509/pkix"
	"fmt"
	"math/big"
	"net"
	"strings"
	"sync"
	"testing"
	"time"
)

func testCert(t *testing.T) tls.Certificate {
	t.Helper()
	k, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
	if err != nil {
		t.Fatal(err)
	}
	tmpl := &x509.Certificate{
		SerialNumber: big.NewInt(1),
		Subject:      pkix.Name{CommonName: "localhost"},
		DNSNames:     []string{"localhost"},
		NotBefore:    time.Now().Add(-time.Hour),
		NotAfter:     time.Now().Add(time.Hour),
	}
	der, err := x509.CreateCertificate(rand.Reader, tmpl, tmpl, &k.PublicKey, k)
	if err != nil {
		t.Fatal(err)
	}
	return tls.Certificate{Certificate: [][]byte{der}, PrivateKey: k}
}

// fakeServer accepts connections; for starttls it speaks the minimal SMTP
// dialogue and records every command line the client sends in plaintext.
type fakeServer struct {
	ln       net.Listener
	mu       sync.Mutex
	commands []string
	alpn     []string
}

func newFakeServer(t *testing.T, starttls bool, curves []tls.CurveID) *fakeServer {
	ln, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	fs := &fakeServer{ln: ln}
	cfg := &tls.Config{
		Certificates:     []tls.Certificate{testCert(t)},
		CurvePreferences: curves,
		GetConfigForClient: func(h *tls.ClientHelloInfo) (*tls.Config, error) {
			fs.mu.Lock()
			fs.alpn = append(fs.alpn, h.SupportedProtos...)
			fs.mu.Unlock()
			return nil, nil
		},
	}
	go func() {
		for {
			c, err := ln.Accept()
			if err != nil {
				return
			}
			go func(c net.Conn) {
				defer c.Close()
				c.SetDeadline(time.Now().Add(5 * time.Second))
				if starttls {
					br := bufio.NewReader(c)
					fmt.Fprint(c, "220 fake ESMTP\r\n")
					for {
						line, err := br.ReadString('\n')
						if err != nil {
							return
						}
						cmd := strings.TrimSpace(line)
						fs.mu.Lock()
						fs.commands = append(fs.commands, cmd)
						fs.mu.Unlock()
						switch {
						case strings.HasPrefix(strings.ToUpper(cmd), "EHLO"):
							fmt.Fprint(c, "250-fake\r\n250-SIZE 1000\r\n250 STARTTLS\r\n")
						case strings.ToUpper(cmd) == "STARTTLS":
							fmt.Fprint(c, "220 go ahead\r\n")
							tls.Server(c, cfg).Handshake()
							return
						default:
							fmt.Fprint(c, "502 no\r\n")
						}
					}
				}
				tc := tls.Server(c, cfg)
				tc.Handshake()
				// Implicit TLS: the client must send nothing after the handshake.
				buf := make([]byte, 1)
				c.SetReadDeadline(time.Now().Add(300 * time.Millisecond))
				if n, _ := tc.Read(buf); n > 0 {
					fs.mu.Lock()
					fs.commands = append(fs.commands, "APPDATA")
					fs.mu.Unlock()
				}
			}(c)
		}
	}()
	t.Cleanup(func() { ln.Close() })
	return fs
}

func (fs *fakeServer) port() int { return fs.ln.Addr().(*net.TCPAddr).Port }

func TestMailServiceProbes(t *testing.T) {
	for _, tc := range []struct {
		mode      string
		starttls  bool
		curves    []tls.CurveID
		wantGroup string
		wantClass string
	}{
		{"smtp-starttls", true, nil, "X25519MLKEM768", "PQ"},
		{"implicit-tls", false, nil, "X25519MLKEM768", "PQ"},
		{"smtp-starttls", true, []tls.CurveID{tls.CurveP256}, "CurveP256", "classical_only"},
	} {
		fs := newFakeServer(t, tc.starttls, tc.curves)
		tg := Target{Company: "Test", Surface: "mail-submit", Host: "localhost", Port: fs.port(), Mode: tc.mode}
		probeMailService(&tg)
		tg.Classification = classify(&tg)
		if len(tg.Probes) != 4 {
			t.Fatalf("%s: want 4 probes, got %d", tc.mode, len(tg.Probes))
		}
		b := tg.Probes[0]
		if !b.OK || b.Group != tc.wantGroup || b.Cert == nil {
			t.Errorf("%s: browser-like probe %+v", tc.mode, b)
		}
		if tg.Classification != tc.wantClass {
			t.Errorf("%s: classification %q, want %q; pq probe %+v", tc.mode, tg.Classification, tc.wantClass, tg.Probes[1])
		}
		fs.mu.Lock()
		for _, c := range fs.commands {
			if c != "EHLO pq-audit.invalid" && c != "STARTTLS" {
				t.Errorf("%s: client sent unexpected command %q", tc.mode, c)
			}
		}
		if len(fs.alpn) != 0 {
			t.Errorf("%s: client offered ALPN %v on a mail port", tc.mode, fs.alpn)
		}
		fs.mu.Unlock()
	}
}

func TestMailServiceUnreachable(t *testing.T) {
	ln, _ := net.Listen("tcp", "127.0.0.1:0")
	port := ln.Addr().(*net.TCPAddr).Port
	ln.Close()
	tg := Target{Company: "Test", Surface: "mail-submit", Host: "localhost", Port: port, Mode: "smtp-starttls"}
	probeMailService(&tg)
	if len(tg.Probes) != 1 || tg.Probes[0].Outcome != "not_testable" {
		t.Fatalf("want a single not_testable probe, got %+v", tg.Probes)
	}
	if c := classify(&tg); c != "not testable from this network" {
		t.Errorf("classification %q", c)
	}
}

func TestNotApplicable(t *testing.T) {
	tg := Target{Company: "Test", Surface: "mail-access", NotApplicable: "no public mail service"}
	if c := classify(&tg); c != "n/a" {
		t.Errorf("classification %q", c)
	}
	if got := cell(&tg); got != "n/a (no public mail service)" {
		t.Errorf("cell %q", got)
	}
}
