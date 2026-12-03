#!/usr/bin/env python3
"""Generate the README graphics and the README's generated tables from the results JSON.

Usage (from anywhere; paths are relative to the repository root):

    python3 scripts/make_graphics.py

Python 3.9+ standard library only. No network access. The script reads
results-local.json, results-github-actions.json, results-famous-local.json,
results-index-local.json and index-constituents.json, plus the edge table, the
OpenSSL column and the doubtful-row list of ANALYSIS-index-local.md (checked
against the JSON), writes SVG files under assets/, and rewrites the README.md
blocks between <!-- BEGIN generated:NAME --> and <!-- END generated:NAME --> markers.

Curated lists below choose which hosts and organisations appear in the
graphics and how they are grouped for display. They never carry a result: every
status shown is looked up in the JSON, and the script stops with an error if a
curated host does not have the status its panel implies.
"""

import json
import os
import re
import sys
from collections import Counter, OrderedDict
from xml.dom import minidom
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
README = os.path.join(ROOT, "README.md")

REPO = "github.com/OjasMor/pq-tls-audit"
SCAN_DATE = "2026-12-03"

# --------------------------------------------------------------------------
# Palette and type

FONT = ("-apple-system, BlinkMacSystemFont, &apos;Segoe UI&apos;, "
        "&apos;Helvetica Neue&apos;, Helvetica, Arial, sans-serif")
MONO = ("ui-monospace, SFMono-Regular, Menlo, Consolas, "
        "&apos;Liberation Mono&apos;, monospace")

INK = "#1f2328"
MUTED = "#59636e"
FAINT = "#818b98"
RULE = "#d8dee4"
CARD = "#ffffff"
CARD_BORDER = "#d0d7de"
PANEL = "#f6f8fa"

STATUS = {
    # key: (tint fill, border, strong text/icon, solid bar colour)
    "pq": ("#dafbe1", "#8ddb9e", "#116329", "#2da44e"),
    "classical": ("#ffe5df", "#f5a597", "#a4271b", "#e8604c"),
    "tls12": ("#fff3c4", "#e9c34f", "#7a4d00", "#d4a017"),
    "na": ("#eef1f4", "#d0d7de", "#57606a", "#afb8c1"),
    "untestable": ("#eef1f4", "#c3cad2", "#57606a", "#afb8c1"),
    "error": ("#eef1f4", "#c3cad2", "#57606a", "#afb8c1"),
}

# Approximate Helvetica advance widths (per 1000 em) for layout estimates.
_W = {}
for ch, w in [(" ", 278), ("!", 278), ("&", 667), ("'", 191), ("(", 333), (")", 333),
              (",", 278), ("-", 333), (".", 278), ("/", 278), (":", 278), ("·", 278),
              ("%", 889), ("?", 556), ("—", 1000), ("–", 556), ("†", 556), ("‡", 556)]:
    _W[ch] = w
for ch in "0123456789":
    _W[ch] = 556
for ch, w in zip("abcdefghijklmnopqrstuvwxyz",
                 [556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833,
                  556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500]):
    _W[ch] = w
for ch, w in zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",
                 [667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833,
                  722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611]):
    _W[ch] = w


def text_w(s, size, bold=False):
    """Estimated rendered width of sans text, padded 6% for font variation."""
    w = sum(_W.get(c, 600) for c in s) * size / 1000.0
    if bold:
        w *= 1.07
    return w * 1.06


def mono_w(s, size):
    return len(s) * size * 0.61


def x(s):
    return escape(str(s), {'"': "&quot;"})


# --------------------------------------------------------------------------
# Data loading and normalisation

def load(name):
    with open(os.path.join(ROOT, name)) as f:
        return json.load(f)


def browser_probe(t):
    for p in t.get("probes") or []:
        if p.get("name", "").endswith("browser_like"):
            return p
    return None


def norm(classification):
    c = classification or ""
    if c == "PQ":
        return "pq"
    if c.startswith("classical_only"):
        return "classical"
    if c == "n/a":
        return "na"
    if c.startswith("not testable") or c.startswith("error"):
        return "untestable"
    raise SystemExit("unknown classification %r" % classification)


# ---- Dataset 1: the eight signers -----------------------------------------

COMPANIES = ["Amazon", "Anthropic", "Apple", "Cloudflare", "Google", "Microsoft", "OpenAI", "Oracle"]
SURFACES = [
    ("homepage", "Homepage", ":443"),
    ("api", "API", ":443"),
    ("auth", "Login", ":443"),
    ("mail", "Inbound mail", "MX :25"),
    ("mail-submit", "Mail submission", ":587"),
    ("mail-access", "Mailbox access", ":993"),
]
CONCLUSIVE = ("pq", "classical", "na")


def signer_matrix():
    local = {(t["company"], t["surface"]): t for t in load("results-local.json")["targets"]}
    gha = {(t["company"], t["surface"]): t for t in load("results-github-actions.json")["targets"]}
    cells = {}
    for co in COMPANIES:
        for key, _, _ in SURFACES:
            a, b = local.get((co, key)), gha.get((co, key))
            if a is None or b is None:
                raise SystemExit("missing %s/%s in a results file" % (co, key))
            sa, sb = norm(a["classification"]), norm(b["classification"])
            if sa in CONCLUSIVE and sb in CONCLUSIVE and sa != sb:
                raise SystemExit("vantages disagree on %s/%s: %s vs %s" % (co, key, sa, sb))
            if sa in CONCLUSIVE and sb in CONCLUSIVE:
                vant = "both"
            elif sb in CONCLUSIVE:
                vant = "GitHub Actions only"
            elif sa in CONCLUSIVE:
                vant = "local only"
            else:
                vant = "neither"
            status = sa if sa in CONCLUSIVE else sb
            src = a if sa in CONCLUSIVE else b
            bp = browser_probe(src)
            cells[(co, key)] = {
                "status": status,
                "host": b.get("host") or a.get("host") or "",
                "port": b.get("port") or a.get("port"),
                "group": (bp or {}).get("group") or "",
                "vantages": vant,
                "na_reason": b.get("not_applicable") or a.get("not_applicable") or "",
            }
    extras = {}
    for co, key in [("Microsoft", "api-2")]:
        a, b = local[(co, key)], gha[(co, key)]
        if norm(a["classification"]) != norm(b["classification"]):
            raise SystemExit("vantages disagree on %s/%s" % (co, key))
        extras[(co, key)] = {"status": norm(b["classification"]), "host": b["host"],
                             "group": browser_probe(b)["group"]}
    return cells, extras


# MX hosts operated by a third party (from the MX records in the JSON).
MX_OPERATOR = {"aspmx.l.google.com": "Google-hosted", "mxa-00069f01.gslb.pphosted.com": "Proofpoint"}

# ---- Dataset 2: 200 famous hosts -----------------------------------------

# Display groups for the "classical only" panel. Hosts only; status comes from JSON.
CLASSICAL_GROUPS = [
    ("Developer infrastructure", ["github.com", "api.github.com", "slack.com", "app.slack.com",
                                  "login.salesforce.com"]),
    ("Payments", ["stripe.com", "api.stripe.com", "dashboard.stripe.com"]),
    ("Consumer", ["www.netflix.com", "www.wikipedia.org"]),
    ("Banks", ["www.citi.com", "online.citi.com", "www.morganstanley.com"]),
    ("Security vendors", ["www.wisekey.com", "falcon.crowdstrike.com", "www.fortinet.com"]),
    ("Government, health, telecom", ["secure.ssa.gov", "www.cyber.gc.ca", "www.cigna.com",
                                     "signin.att.com"]),
]

# Non-PQ hosts deliberately left out of the graphic, with the reason shown in the table.
OMITTED = OrderedDict([
    ("registry-1.docker.io", "Second tool inconclusive: OpenSSL's PQ-only hello got neither a handshake nor a clear alert or reset. Left out of the graphic."),
    ("tuta.com", "Tuta's post-quantum claims concern message encryption, not the TLS transport measured here. Left out of the graphic."),
    ("app.tuta.com", "Tuta's post-quantum claims concern message encryption, not the TLS transport measured here. Left out of the graphic."),
    ("www.dwavequantum.com", "May reflect the hosting platform: CNAME to `dns.umbraco.io` (Umbraco Cloud) on Cloudflare address space. Left out of the graphic."),
    ("www.icbc.com.cn", "May reflect the CDN: served from a Wangsu CDN edge (`wscdns.com`) at this vantage. Left out of the graphic."),
    ("acme-v02.api.letsencrypt.org", "May reflect a front end: address in Cloudflare-registered 172.65.0.0/16, not necessarily Let's Encrypt's own servers. Left out of the graphic."),
    ("registry.npmjs.org", "May reflect a front end: Cloudflare address space, where X25519MLKEM768 is on by default, so the TLS 1.2 cap is likely set above the CDN. Left out of the graphic."),
])
ERROR_NOTE = {"www.rigetti.com": "Refused every hello, including purely classical ones; likely hostname, SNI or WAF. Says nothing about key exchange. Not counted as a finding."}

# Organisations shown in the "negotiated" panel, by display group. (display name, JSON names)
PQ_GROUPS = [
    ("US government", [("NSA", ["NSA"]), ("CISA", ["CISA"]), ("NIST", ["NIST", "NIST CSRC"]),
                       ("White House", ["White House"]), ("Login.gov", ["Login.gov"]),
                       ("IRS", ["IRS"]), ("FBI", ["FBI"])]),
    ("Banks and payments", [("Chase", ["JPMorgan Chase"]), ("Bank of America", ["Bank of America"]),
                            ("Wells Fargo", ["Wells Fargo"]), ("Visa", ["Visa"]),
                            ("Mastercard", ["Mastercard"]), ("PayPal", ["PayPal"])]),
    ("Crypto", [("Coinbase", ["Coinbase"]), ("Binance", ["Binance"]), ("Kraken", ["Kraken"])]),
    ("Privacy and messaging", [("1Password", ["1Password"]), ("Bitwarden", ["Bitwarden"]),
                               ("Signal", ["Signal"]), ("WhatsApp", ["WhatsApp"]),
                               ("Proton", ["Proton"])]),
    ("PQ and security vendors", [("SEALSQ", ["SEALSQ"]), ("Arqit", ["Arqit"]),
                                           ("IonQ", ["IonQ"]), ("PQShield", ["PQShield"]),
                                           ("Palo Alto Networks", ["Palo Alto Networks"]),
                                           ("Okta", ["Okta"])]),
]

CATEGORY_ORDER = ["US government & standards", "Banks & payments", "Crypto",
                  "PQ / quantum & security vendors", "Privacy & security products",
                  "AI labs & developer infra", "Consumer & media", "Healthcare & telecom"]


def famous():
    d = load("results-famous-local.json")
    rows = []
    for t in d["targets"]:
        bp = browser_probe(t)
        st = norm(t["classification"])
        tls12 = st == "classical" and bp and bp.get("version") == "TLS 1.2"
        if t["classification"].startswith("error"):
            st = "error"
        rows.append({
            "name": t["company"], "category": t["category"], "surface": t["surface"],
            "host": t["host"], "status": st, "tls12": bool(tls12),
            "version": (bp or {}).get("version") or "", "group": (bp or {}).get("group") or "",
            "classification": t["classification"], "edge": t.get("edge_hint") or "",
        })
    by_host = {r["host"]: r for r in rows}
    if len(by_host) != len(rows):
        raise SystemExit("duplicate hosts in famous results")
    return d, rows, by_host


# ---- Dataset 3: S&P 500 + Nasdaq-100 homepages ------------------------------

INDEX_RESULTS = "results-index-local.json"
INDEX_META = "index-constituents.json"
INDEX_ANALYSIS = "ANALYSIS-index-local.md"

# Edges (as named in the "PQ rate by edge" table of ANALYSIS-index-local.md) that are CDNs.
# Managed hosting platforms (Vercel, WP Engine, ...) and direct cloud addresses are not.
CDN_EDGES = {"Akamai", "Cloudflare", "CloudFront", "Fastly", "Imperva", "Azure Front Door",
             "F5 Distributed Cloud", "Sucuri", "Wangsu/CDNetworks"}


def _section(text, start, end="\n## "):
    if start not in text:
        raise SystemExit("%s: section %r not found" % (INDEX_ANALYSIS, start))
    return text.split(start, 1)[1].split(end, 1)[0]


def index_analysis():
    """Read the hand-written parts of ANALYSIS-index-local.md that the JSON does not carry:
    the edge attribution table, the second-tool (OpenSSL) column and the doubtful-row list."""
    with open(os.path.join(ROOT, INDEX_ANALYSIS), encoding="utf-8") as f:
        text = f.read()
    edges = []
    for line in _section(text, "PQ rate by edge:").splitlines():
        m = re.match(r"\| ([^|]+?) \| (\d+) \| (\d+) \| (\d+)% \|$", line)
        if m:
            edges.append((m.group(1), int(m.group(2)), int(m.group(3))))
    rows = OrderedDict()
    for line in _section(text, "## Companies whose homepage did not negotiate").splitlines():
        if not (line.startswith("| ") and "`" in line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 10:
            raise SystemExit("%s: bad row %r" % (INDEX_ANALYSIS, line))
        rank, tick, comp, idx, host, result, group, cert, edge, ossl = cells
        if ossl.startswith("confirmed"):
            flag = "confirmed"
        elif ossl.startswith("classical group chosen in both tools"):
            flag = "both"
        elif ossl.startswith("not checked"):
            flag = "go"
        else:
            raise SystemExit("%s: unknown OpenSSL note %r" % (INDEX_ANALYSIS, ossl))
        rows[host.strip("`")] = {"ticker": tick, "result": result, "group": group, "edge": edge,
                                 "openssl": flag}
    doubtful = OrderedDict()
    for m in re.finditer(r"^- (.+?) \((\w+)\), `([^`]+)`, rank \d+: .*?edge (.+?), OpenSSL: (.*?)\. Doubt: (.*)$",
                         _section(text, "## Doubtful rows"), re.M):
        doubtful[m.group(3)] = {"ticker": m.group(2), "edge": m.group(4),
                                "openssl": "confirmed" if m.group(5).startswith("confirmed") else "both",
                                "doubt": m.group(6).strip()}
    return edges, rows, doubtful


def index_data():
    """Rows for every homepage host, statuses from the JSON; checks ANALYSIS against the JSON."""
    d = load(INDEX_RESULTS)
    meta = {c["host"]: c for c in load(INDEX_META)["companies"] if c.get("host") and not c.get("excluded")}
    edges, arows, doubtful = index_analysis()
    rows = []
    for t in d["targets"]:
        if t["surface"] != "homepage" or t["port"] != 443:
            raise SystemExit("index: unexpected target %s" % t["host"])
        bp = browser_probe(t)
        st = norm(t["classification"])
        if st not in ("pq", "classical"):
            raise SystemExit("index: %s is %s" % (t["host"], t["classification"]))
        if st == "classical" and bp.get("version") == "TLS 1.2":
            st = "tls12"
        m = re.match(r"^(.*) \(([A-Z./]+)\)$", t["company"])
        if not m:
            raise SystemExit("index: cannot read ticker from %r" % t["company"])
        md = meta.get(t["host"])
        if md is None:
            raise SystemExit("index: %s not in %s" % (t["host"], INDEX_META))
        rows.append({"host": t["host"], "name": m.group(1), "ticker": m.group(2), "status": st,
                     "reset": t["classification"] == "classical_only_reset",
                     "group": bp.get("group") or "", "version": bp.get("version") or "",
                     "sector": t["category"], "rank": md["market_cap_rank"], "index": md["index"],
                     "classification": t["classification"]})
    by_host = {r["host"]: r for r in rows}
    if len(by_host) != len(rows):
        raise SystemExit("index: duplicate hosts")
    # ANALYSIS rows must be exactly the hosts that did not negotiate X25519MLKEM768, and agree with the JSON.
    nonpq = {r["host"] for r in rows if r["status"] != "pq"}
    if set(arows) & set(doubtful) or (set(arows) | set(doubtful)) != nonpq:
        raise SystemExit("index: ANALYSIS rows do not match the JSON's non-PQ hosts: %s"
                         % sorted((set(arows) | set(doubtful)) ^ nonpq))
    for h, a in arows.items():
        r = by_host[h]
        want = "tls12" if a["result"].startswith("TLS 1.2 only") else "classical"
        if r["status"] != want or r["group"] != a["group"] or r["ticker"] != a["ticker"]:
            raise SystemExit("index: ANALYSIS row for %s disagrees with the JSON" % h)
        if ("TCP reset" in a["result"]) != (r["reset"] and r["status"] == "classical"):
            raise SystemExit("index: reset note for %s disagrees with the JSON" % h)
        if a["openssl"] == "both" and not r["reset"]:
            raise SystemExit("index: %s marked unresolved but not a reset row" % h)
    for h, a in doubtful.items():
        if by_host[h]["ticker"] != a["ticker"]:
            raise SystemExit("index: doubtful ticker mismatch for %s" % h)
    for r in rows:
        a = arows.get(r["host"]) or doubtful.get(r["host"])
        r["openssl"] = a["openssl"] if a else ""
        r["edge"] = a["edge"] if a else ""
        r["doubtful"] = doubtful[r["host"]]["doubt"] if r["host"] in doubtful else ""
    # Edge table: totals must match the JSON, and so must the non-PQ count on each edge.
    if sum(n for _, n, _ in edges) != len(rows) or sum(p for _, _, p in edges) != len(rows) - len(nonpq):
        raise SystemExit("index: edge table totals do not match the JSON")
    miss = Counter(r["edge"] for r in rows if r["status"] != "pq")
    for e, n, p in edges:
        if n - p != miss.get(e, 0):
            raise SystemExit("index: edge %s: table says %d without PQ, rows say %d" % (e, n - p, miss.get(e, 0)))
    if set(miss) - {e for e, _, _ in edges}:
        raise SystemExit("index: unknown edges %s" % (set(miss) - {e for e, _, _ in edges}))
    return d, rows, by_host, edges


def index_counts(rows):
    c = Counter(r["status"] for r in rows)
    return {"n": len(rows), "pq": c["pq"], "c13": c["classical"], "c12": c["tls12"],
            "nonpq": c["classical"] + c["tls12"]}


def cdn_share(edges):
    pq = sum(p for _, _, p in edges)
    cdn = sum(p for e, _, p in edges if e in CDN_EDGES)
    return cdn, pq


SECTOR_ORDER = None  # sectors are ordered by PQ rate, highest first, at render time


def index_sectors(rows):
    secs = OrderedDict()
    for r in rows:
        secs.setdefault(r["sector"], []).append(r)
    out = []
    for s, rs in secs.items():
        n = len(rs)
        p = sum(r["status"] == "pq" for r in rs)
        out.append((s, n, p, sum(r["status"] == "classical" for r in rs), sum(r["status"] == "tls12" for r in rs)))
    out.sort(key=lambda v: (-v[2] / v[1], -v[1], v[0]))
    return out


# --------------------------------------------------------------------------
# SVG helpers

class SVG:
    def __init__(self, w, h, title, desc, bg=CARD, border=CARD_BORDER, radius=16):
        self.w, self.h = w, h
        self.bg, self.border, self.radius = bg, border, radius
        self.parts = []
        self.title, self.desc = title, desc

    def add(self, s):
        self.parts.append(s)

    def text(self, x_, y_, s, size=14, fill=INK, weight=400, anchor="start", mono=False, extra=""):
        fam = MONO if mono else FONT
        self.add('<text x="%.1f" y="%.1f" font-family="%s" font-size="%s" font-weight="%d" fill="%s" text-anchor="%s"%s>%s</text>'
                 % (x_, y_, fam, size, weight, fill, anchor, extra, x(s)))

    def rect(self, x_, y_, w, h, fill, rx=0, stroke=None, sw=1, extra=""):
        st = ' stroke="%s" stroke-width="%s"' % (stroke, sw) if stroke else ""
        self.add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s"%s%s/>'
                 % (x_, y_, w, h, rx, fill, st, extra))

    def render(self):
        head = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
                'role="img" aria-labelledby="t d">' % (self.w, self.h, self.w, self.h))
        body = [head, '<title id="t">%s</title>' % x(self.title), '<desc id="d">%s</desc>' % x(self.desc)]
        # Card background so the image reads the same on light and dark pages.
        if self.border:
            body.append('<rect x="0.5" y="0.5" width="%d" height="%d" rx="%d" fill="%s" stroke="%s"/>'
                        % (self.w - 1, self.h - 1, self.radius, self.bg, self.border))
        else:
            body.append('<rect width="%d" height="%d" fill="%s"/>' % (self.w, self.h, self.bg))
        body.extend(self.parts)
        body.append("</svg>")
        return "\n".join(body) + "\n"


def icon(svg, kind, cx, cy, r=8):
    """Small status glyph drawn as paths (no font dependency)."""
    fill, border, strong, solid = STATUS[kind]
    if kind == "pq":
        svg.add('<circle cx="%.1f" cy="%.1f" r="%s" fill="%s"/>' % (cx, cy, r, solid))
        svg.add('<path d="M%.1f %.1f l%.1f %.1f l%.1f %.1f" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
                % (cx - r * 0.45, cy + r * 0.02, r * 0.33, r * 0.33, r * 0.6, r * -0.65))
    elif kind == "classical":
        svg.add('<circle cx="%.1f" cy="%.1f" r="%s" fill="%s"/>' % (cx, cy, r, solid))
        svg.add('<path d="M%.1f %.1f h%.1f" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>'
                % (cx - r * 0.45, cy, r * 0.9))
    elif kind == "tls12":
        svg.add('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="%s" stroke="%s" stroke-width="1.5" stroke-linejoin="round"/>'
                % (cx, cy - r, cx + r, cy + r * 0.8, cx - r, cy + r * 0.8, solid, solid))
        svg.add('<path d="M%.1f %.1f v%.1f" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>'
                % (cx, cy - r * 0.35, r * 0.55))
        svg.add('<circle cx="%.1f" cy="%.1f" r="1.2" fill="#ffffff"/>' % (cx, cy + r * 0.48))
    elif kind == "na":
        svg.add('<circle cx="%.1f" cy="%.1f" r="%s" fill="none" stroke="%s" stroke-width="1.6"/>' % (cx, cy, r - 0.8, solid))
        svg.add('<path d="M%.1f %.1f h%.1f" stroke="%s" stroke-width="2" stroke-linecap="round"/>'
                % (cx - r * 0.4, cy, r * 0.8, strong))
    else:  # untestable / error
        svg.add('<circle cx="%.1f" cy="%.1f" r="%s" fill="none" stroke="%s" stroke-width="1.6" stroke-dasharray="2.4 2"/>'
                % (cx, cy, r - 0.8, strong))
        svg.add('<text x="%.1f" y="%.1f" font-family="%s" font-size="%.0f" font-weight="700" fill="%s" text-anchor="middle">?</text>'
                % (cx, cy + r * 0.45, FONT, r * 1.25, strong))


def legend(svg, x0, y0, items, size=14, gap=28):
    """items: list of (kind, label). Returns end x."""
    xx = x0
    for kind, label in items:
        icon(svg, kind, xx + 8, y0 - 5, 8)
        svg.text(xx + 22, y0, label, size=size, fill=INK)
        xx += 22 + text_w(label, size) + gap
    return xx


def header(svg, title, subtitle, pad):
    svg.text(pad, 70, title, size=32, weight=700, fill=INK)
    svg.text(pad, 104, subtitle, size=17, fill=MUTED)


def wrap(s, size, width):
    words, lines, cur = s.split(" "), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if text_w(trial, size) > width and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


# --------------------------------------------------------------------------
# Graphic A: signer matrix

LABEL = {"pq": "PQ", "classical": "classical only", "na": "n/a", "untestable": "not testable"}
REQUIRED_NOTE_ONE = "Exact hostnames tested; single scan on 2026-12-03; classical key exchange is not known to be broken."


def graphic_signers(cells, extras):
    W, pad = 1200, 60
    label_w = 150
    cols = len(SURFACES)
    gap = 10
    col_w = (W - 2 * pad - label_w) / cols
    row_h, cell_h = 64, 50
    top = 236
    grid_bottom = top + len(COMPANIES) * row_h
    H = int(grid_bottom + 92)
    svg = SVG(W, H, "Post-quantum key exchange on the endpoints of the eight co-signers of the 2026-12-02 statement",
              "Matrix of 8 companies by 6 surfaces showing whether X25519MLKEM768 was negotiated. "
              + " ".join("%s: %s." % (co, ", ".join("%s %s" % (lab, LABEL[cells[(co, k)]["status"]])
                                                     for k, lab, _ in SURFACES)) for co in COMPANIES))
    header(svg, "Do the eight co-signers negotiate post-quantum TLS?",
           "Co-signers of the 2026-12-02 statement  ·  X25519MLKEM768  ·  scan 2026-12-03 UTC  ·  " + REPO, pad)
    legend(svg, pad, 150, [("pq", "PQ: negotiated X25519MLKEM768"), ("classical", "classical only"),
                           ("na", "n/a: no such service"), ("untestable", "not testable")], size=16, gap=34)
    for i, (_, lab, port) in enumerate(SURFACES):
        cx = pad + label_w + col_w * i + col_w / 2
        svg.text(cx, top - 32, lab, size=16, weight=600, anchor="middle")
        svg.text(cx, top - 12, port, size=14, fill=FAINT, anchor="middle", mono=True)
    for r, co in enumerate(COMPANIES):
        y0 = top + r * row_h
        if r % 2 == 0:
            svg.rect(pad - 14, y0 + 1, W - 2 * pad + 28, row_h - 2, PANEL, rx=12)
        svg.text(pad, y0 + row_h / 2 + 7, co, size=19, weight=600)
        for i, (key, _, _) in enumerate(SURFACES):
            c = cells[(co, key)]
            st = c["status"]
            fill, border, strong, solid = STATUS[st]
            cx0 = pad + label_w + col_w * i + gap / 2
            cy0 = y0 + (row_h - cell_h) / 2
            cw = col_w - gap
            svg.rect(cx0, cy0, cw, cell_h, fill, rx=10, stroke=border)
            sub = MX_OPERATOR.get(c["host"]) if key == "mail" else None
            lab = {"classical": "classical", "untestable": "not testable"}.get(st, LABEL[st])
            weight = 700 if st in ("pq", "classical") else 500
            size = 16
            tw = text_w(lab, size, bold=weight > 600) + 24
            tx = cx0 + cw / 2 - tw / 2
            ty = cy0 + (cell_h / 2 + 6 if not sub else 22)
            icon(svg, st, tx + 8, ty - 6, 8)
            svg.text(tx + 24, ty, lab, size=size, weight=weight, fill=strong)
            if sub:
                svg.text(cx0 + cw / 2, cy0 + 41, sub, size=13, fill=strong, anchor="middle")
    svg.add('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s"/>' % (pad, grid_bottom + 30, W - pad, grid_bottom + 30, RULE))
    svg.text(pad, grid_bottom + 62, "Exact hostnames tested; scans on 2026-12-03 from two vantage points; classical key exchange is not known to be broken.",
             size=15, fill=MUTED)
    return svg.render()


# --------------------------------------------------------------------------
# Graphic B: famous sites

def chip(svg, x0, y0, name, h=36, size=16):
    fill, border, strong, solid = STATUS["pq"]
    w = chip_w(name, size)
    svg.rect(x0, y0, w, h, fill, rx=h / 2, stroke=border)
    icon(svg, "pq", x0 + 14 + 9, y0 + h / 2, 9)
    svg.text(x0 + 14 + 18 + 8, y0 + h / 2 + size * 0.36, name, size=size, weight=600, fill=strong)
    return w


def chip_w(name, size=16):
    return 14 + 18 + 8 + text_w(name, size, bold=True) + 16


def host_row(svg, x0, y0, w, host, tls12, size=16):
    kind = "tls12" if tls12 else "classical"
    fill, border, strong, solid = STATUS[kind]
    icon(svg, kind, x0 + 9, y0 - 6, 8.5)
    svg.text(x0 + 28, y0, host, size=size, mono=True, fill=INK)
    tag = "TLS 1.2" if tls12 else "TLS 1.3"
    tw = text_w(tag, 13, bold=True) + 18
    svg.rect(x0 + w - tw, y0 - 17, tw, 23, fill, rx=11.5, stroke=border)
    svg.text(x0 + w - tw / 2, y0 - 1, tag, size=13, weight=600, fill=strong, anchor="middle")


def famous_checks(rows, by_host, signer_extras, signer_cells):
    shown = []
    for _, hosts in CLASSICAL_GROUPS:
        for h in hosts:
            if by_host[h]["status"] != "classical":
                raise SystemExit("%s is in the classical panel but is %s" % (h, by_host[h]["classification"]))
            shown.append(h)
    classical_hosts = [r["host"] for r in rows if r["status"] == "classical"]
    missing = set(classical_hosts) - set(shown) - set(OMITTED)
    if missing:
        raise SystemExit("classical hosts neither shown nor explicitly omitted: %s" % sorted(missing))
    for h in OMITTED:
        if by_host[h]["status"] != "classical":
            raise SystemExit("omitted host %s is not classical" % h)
    pq_orgs = []
    for g, orgs in PQ_GROUPS:
        out = []
        for disp, names in orgs:
            hs = [r for r in rows if r["name"] in names]
            if not hs:
                raise SystemExit("no hosts for %s" % names)
            if any(r["status"] != "pq" for r in hs):
                raise SystemExit("%s has a host that is not PQ" % disp)
            out.append((disp, hs))
        pq_orgs.append((g, out))
    ms_rows = []
    for key, host in [("auth", "login.microsoftonline.com"), ("api", "graph.microsoft.com"),
                      ("api-2", "management.azure.com")]:
        c = signer_cells.get(("Microsoft", key)) or signer_extras.get(("Microsoft", key))
        if c["host"] != host or c["status"] != "classical":
            raise SystemExit("dataset 1 Microsoft %s mismatch: %r" % (host, c))
        ms_rows.append(host)
    return shown, pq_orgs, ms_rows


def graphic_famous(rows, by_host, signer_extras, signer_cells):
    W, pad = 1200, 60
    total = len(rows)
    cnt = Counter(r["status"] for r in rows)
    n_pq, n_cl, n_err = cnt["pq"], cnt["classical"], cnt["error"]
    n_12 = sum(1 for r in rows if r["tls12"])
    assert n_pq + n_cl + n_err == total, cnt
    shown, pq_orgs, ms_rows = famous_checks(rows, by_host, signer_extras, signer_cells)

    inner_x, inner_w = pad, W - 2 * pad
    # ---- classical panel geometry: three columns of two groups each
    cols = [CLASSICAL_GROUPS[0:1] + CLASSICAL_GROUPS[2:3],   # dev infra, consumer
            CLASSICAL_GROUPS[1:2] + CLASSICAL_GROUPS[3:4],   # payments, banks
            CLASSICAL_GROUPS[4:6]]                           # security vendors, gov/health/telecom
    cgap = 28
    col_w = (inner_w - 2 * 28 - 2 * cgap) / 3
    row_h, ghead, gsep = 34, 36, 22

    def col_h(groups):
        return sum(ghead + len(h) * row_h for _, h in groups) + gsep * (len(groups) - 1)

    head_h = 92
    ms_h = 40 + row_h + 22
    cl_h = head_h + max(col_h(c) for c in cols) + 24 + ms_h + 26

    # ---- PQ panel geometry: one row of chips per group
    chip_area = inner_w - 2 * 28
    pq_lines = []
    for g, orgs in pq_orgs:
        lines, cur, xx = [], [], 0
        for disp, _ in orgs:
            cw = chip_w(disp)
            if xx + cw > chip_area and cur:
                lines.append(cur)
                cur, xx = [], 0
            cur.append((disp, xx))
            xx += cw + 10
        lines.append(cur)
        pq_lines.append((g, lines))
    chip_pitch, glabel, group_gap = 46, 30, 18
    pq_h = head_h + sum(glabel + len(l) * chip_pitch for _, l in pq_lines) + group_gap * (len(pq_lines) - 1) + 16

    y_head = 132
    cl_top = 318
    pq_top = cl_top + cl_h + 24
    H = int(pq_top + pq_h + 96)

    desc = ("%d of %d well-known hosts negotiated X25519MLKEM768; %d did not (%d of them TLS 1.2 only); %d error. "
            "Classical only, shown: %s. Microsoft, from the signer scan: %s. Negotiated, selected organisations: %s."
            % (n_pq, total, n_cl, n_12, n_err, ", ".join(shown), ", ".join(ms_rows),
               ", ".join(d for _, o in pq_orgs for d, _ in o)))
    svg = SVG(W, H, "Post-quantum key exchange on 200 well-known hosts", desc)
    header(svg, "Which well-known sites negotiate post-quantum TLS?",
           "X25519MLKEM768 on port 443  ·  scan 2026-12-03 UTC  ·  " + REPO, pad)

    # ---- headline band
    big = "%d" % n_pq
    svg.text(pad, y_head + 56, big, size=64, weight=800, fill=STATUS["pq"][2])
    nx = pad + text_w(big, 64, bold=True) - 2
    svg.text(nx, y_head + 56, "/ %d" % total, size=34, weight=600, fill=MUTED)
    tx = nx + text_w("/ %d" % total, 34, bold=True) + 22
    svg.text(tx, y_head + 28, "hosts negotiated X25519MLKEM768", size=22, weight=700, fill=INK)
    svg.text(tx, y_head + 56, "%d did not  ·  %d error" % (n_cl, n_err), size=18, fill=MUTED)
    bar_x, bar_y, bar_w, bar_h = pad, y_head + 86, inner_w, 26
    segs = [("pq", n_pq), ("classical", n_cl - n_12), ("tls12", n_12), ("error", n_err)]
    svg.add('<clipPath id="barclip"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="13"/></clipPath>' % (bar_x, bar_y, bar_w, bar_h))
    xx = bar_x
    svg.add('<g clip-path="url(#barclip)">')
    for k, n in segs:
        w = bar_w * n / total
        svg.rect(xx, bar_y, w, bar_h, STATUS[k][3])
        if k != "pq":
            svg.add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ffffff" stroke-width="2"/>' % (xx, bar_y, xx, bar_y + bar_h))
        xx += w
    svg.add("</g>")
    legend(svg, pad, bar_y + 58, [("pq", "negotiated (%d)" % n_pq),
                                  ("classical", "classical only, TLS 1.3 (%d)" % (n_cl - n_12)),
                                  ("tls12", "classical only, TLS 1.2 only (%d)" % n_12),
                                  ("error", "error (%d)" % n_err)], size=16, gap=34)

    # ---- classical panel
    fill, border, strong, solid = STATUS["classical"]
    svg.rect(inner_x, cl_top, inner_w, cl_h, "#fff8f6", rx=16, stroke="#f3c9c0")
    svg.text(inner_x + 28, cl_top + 44, "Classical only", size=24, weight=700, fill=strong)
    svg.text(inner_x + 28 + text_w("Classical only", 24, bold=True) + 16, cl_top + 44,
             "post-quantum key exchange not negotiated", size=18, fill=strong)
    svg.text(inner_x + inner_w - 28, cl_top + 44, "%d of %d shown" % (len(shown), n_cl), size=16, fill=strong, anchor="end")
    col_bottoms = []
    for ci, groups in enumerate(cols):
        x0 = inner_x + 28 + ci * (col_w + cgap)
        yy = cl_top + head_h
        for gi, (gname, hosts) in enumerate(groups):
            if gi:
                yy += gsep
            svg.text(x0, yy + 6, gname.upper(), size=13, weight=700, fill=MUTED, extra=' letter-spacing="0.8"')
            yy += ghead
            for h in hosts:
                host_row(svg, x0, yy, col_w, h, by_host[h]["tls12"])
                yy += row_h
        col_bottoms.append(yy)
    ms_y = max(col_bottoms) + 6
    svg.rect(inner_x + 16, ms_y, inner_w - 32, ms_h, "#ffffff", rx=12, stroke="#f3c9c0", extra=' stroke-dasharray="6 5"')
    svg.text(inner_x + 28, ms_y + 30, "MICROSOFT, A CO-SIGNER OF THE 2026-12-02 STATEMENT", size=13, weight=700, fill=MUTED, extra=' letter-spacing="0.8"')
    svg.text(inner_x + inner_w - 28, ms_y + 30, "from the signer scan, not one of the 200", size=14, fill=MUTED, anchor="end")
    mx = inner_x + 28
    for h in ms_rows:
        w_ = 28 + mono_w(h, 16) + 14 + text_w("TLS 1.3", 13, bold=True) + 18
        host_row(svg, mx, ms_y + 40 + 26, w_, h, False)
        mx += w_ + 30

    # ---- PQ panel
    fill, border, strong, solid = STATUS["pq"]
    svg.rect(inner_x, pq_top, inner_w, pq_h, "#f4fcf6", rx=16, stroke="#b7e4c2")
    svg.text(inner_x + 28, pq_top + 44, "Negotiated X25519MLKEM768", size=24, weight=700, fill=strong)
    svg.text(inner_x + 28 + text_w("Negotiated X25519MLKEM768", 24, bold=True) + 16, pq_top + 44,
             "selected organisations", size=18, fill=strong)
    yy = pq_top + head_h - 6
    for gi, (g, lines) in enumerate(pq_lines):
        if gi:
            yy += group_gap
        svg.text(inner_x + 28, yy + 6, g.upper(), size=13, weight=700, fill=MUTED, extra=' letter-spacing="0.8"')
        yy += glabel
        for line in lines:
            for disp, cx_ in line:
                chip(svg, inner_x + 28 + cx_, yy - 12, disp)
            yy += chip_pitch

    svg.add('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s"/>' % (pad, H - 64, W - pad, H - 64, RULE))
    svg.text(pad, H - 32, REQUIRED_NOTE_ONE + " One vantage point, one IP per host.", size=15, fill=MUTED)
    return svg.render()


# --------------------------------------------------------------------------
# Graphic C: per-category rate

def graphic_categories(rows):
    W, pad = 1200, 60
    cats = OrderedDict((c, []) for c in CATEGORY_ORDER)
    for r in rows:
        if r["category"] not in cats:
            raise SystemExit("unknown category %s" % r["category"])
        cats[r["category"]].append(r)
    label_w, right_w = 310, 120
    bar_x = pad + label_w
    bar_w = W - pad - right_w - bar_x
    top, row_h, bar_h = 196, 52, 28
    H = int(top + len(cats) * row_h + 86)
    desc = "; ".join("%s: %d of %d negotiated X25519MLKEM768" % (c, sum(r["status"] == "pq" for r in rs), len(rs))
                     for c, rs in cats.items())
    svg = SVG(W, H, "X25519MLKEM768 rate by category, 200 well-known hosts", desc)
    header(svg, "Post-quantum key exchange by category",
           "Hosts that negotiated X25519MLKEM768  ·  scan 2026-12-03 UTC  ·  " + REPO, pad)
    legend(svg, pad, 150, [("pq", "negotiated"), ("classical", "classical only, TLS 1.3"),
                           ("tls12", "classical only, TLS 1.2 only"), ("error", "error")], size=16, gap=34)
    for i, (c, rs) in enumerate(cats.items()):
        y0 = top + i * row_h
        n = len(rs)
        p = sum(r["status"] == "pq" for r in rs)
        cl13 = sum(r["status"] == "classical" and not r["tls12"] for r in rs)
        cl12 = sum(r["tls12"] for r in rs)
        er = sum(r["status"] == "error" for r in rs)
        assert p + cl13 + cl12 + er == n
        svg.text(pad, y0 + bar_h / 2 + 6, c, size=17, weight=600)
        cid = "c%d" % i
        svg.add('<clipPath id="%s"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="7"/></clipPath>' % (cid, bar_x, y0, bar_w, bar_h))
        svg.add('<g clip-path="url(#%s)">' % cid)
        xx = bar_x
        for k, m in [("pq", p), ("classical", cl13), ("tls12", cl12), ("error", er)]:
            if m:
                w = bar_w * m / n
                svg.rect(xx, y0, w, bar_h, STATUS[k][3])
                if k != "pq":
                    svg.add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ffffff" stroke-width="2"/>' % (xx, y0, xx, y0 + bar_h))
                xx += w
        svg.add("</g>")
        svg.text(bar_x + 12, y0 + bar_h / 2 + 6, "%d%%" % round(100.0 * p / n), size=15, weight=700, fill="#ffffff")
        svg.text(W - pad, y0 + bar_h / 2 + 6, "%d / %d" % (p, n), size=17, weight=600, anchor="end", mono=True)
    svg.add('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s"/>' % (pad, H - 64, W - pad, H - 64, RULE))
    svg.text(pad, H - 32, REQUIRED_NOTE_ONE + " One vantage point, one IP per host.", size=15, fill=MUTED)
    return svg.render()


# --------------------------------------------------------------------------
# Graphic D: S&P 500 + Nasdaq-100 homepages

def graphic_index(rows, edges):
    W, pad = 1200, 60
    c = index_counts(rows)
    secs = index_sectors(rows)
    shown = sorted([r for r in rows if r["status"] != "pq" and not r["doubtful"]], key=lambda r: r["rank"])
    doubt = [r for r in rows if r["doubtful"]]
    inner_w = W - 2 * pad
    # sector block
    y_head = 132
    sec_top = y_head + 196
    s_row, s_bar = 34, 22
    sec_h = 50 + len(secs) * s_row
    # list block: three columns
    ncol = 3
    per = -(-len(shown) // ncol)
    l_row = 30
    list_top = sec_top + sec_h + 36
    list_head = 122
    list_h = list_head + per * l_row + 22
    H = int(list_top + list_h + 112)
    cdn, pq = cdn_share(edges)
    desc = ("%d of %d S&P 500 and Nasdaq-100 homepage hosts negotiated X25519MLKEM768; %d did not: %d classical only on TLS 1.3 "
            "and %d TLS 1.2 only. By sector: %s. Did not negotiate it, largest company first (%d shown, %d doubtful rows left out): %s."
            % (c["pq"], c["n"], c["nonpq"], c["c13"], c["c12"],
               "; ".join("%s %d of %d" % (s, p, n) for s, n, p, _, _ in secs), len(shown), len(doubt),
               ", ".join("%s %s%s" % (r["ticker"], r["host"], {"go": " (Go only)", "both": " (no TLS alert)"}.get(r["openssl"], ""))
                         for r in shown)))
    svg = SVG(W, H, "Post-quantum key exchange on S&P 500 and Nasdaq-100 homepages", desc)
    header(svg, "Do S&P 500 and Nasdaq-100 homepages negotiate post-quantum TLS?",
           "X25519MLKEM768 on the homepage host, port 443  ·  scan 2026-12-03 UTC  ·  " + REPO, pad)
    # headline band
    big = "%d" % c["pq"]
    svg.text(pad, y_head + 56, big, size=64, weight=800, fill=STATUS["pq"][2])
    nx = pad + text_w(big, 64, bold=True) - 2
    svg.text(nx, y_head + 56, "/ %d" % c["n"], size=34, weight=600, fill=MUTED)
    tx = nx + text_w("/ %d" % c["n"], 34, bold=True) + 22
    svg.text(tx, y_head + 28, "homepage hosts negotiated X25519MLKEM768", size=22, weight=700, fill=INK)
    svg.text(tx, y_head + 56, "%d did not  ·  %d of the %d that did sit behind a CDN" % (c["nonpq"], cdn, pq), size=18, fill=MUTED)
    bar_x, bar_y, bar_w, bar_h = pad, y_head + 86, inner_w, 26
    svg.add('<clipPath id="ibar"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="13"/></clipPath>' % (bar_x, bar_y, bar_w, bar_h))
    svg.add('<g clip-path="url(#ibar)">')
    xx = bar_x
    for k, n in [("pq", c["pq"]), ("classical", c["c13"]), ("tls12", c["c12"])]:
        w = bar_w * n / c["n"]
        svg.rect(xx, bar_y, w, bar_h, STATUS[k][3])
        if k != "pq":
            svg.add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ffffff" stroke-width="2"/>' % (xx, bar_y, xx, bar_y + bar_h))
        xx += w
    svg.add("</g>")
    legend(svg, pad, bar_y + 58, [("pq", "negotiated (%d)" % c["pq"]),
                                  ("classical", "classical only, TLS 1.3 (%d)" % c["c13"]),
                                  ("tls12", "classical only, TLS 1.2 only (%d)" % c["c12"])], size=16, gap=34)
    # sectors
    svg.text(pad, sec_top + 14, "BY SECTOR (GICS)", size=13, weight=700, fill=MUTED, extra=' letter-spacing="0.8"')
    label_w, right_w = 250, 96
    sbx = pad + label_w
    sbw = W - pad - right_w - sbx
    for i, (s, n, p, c13, c12) in enumerate(secs):
        y0 = sec_top + 36 + i * s_row
        svg.text(pad, y0 + s_bar / 2 + 6, s, size=16, weight=600)
        cid = "s%d" % i
        svg.add('<clipPath id="%s"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="6"/></clipPath>' % (cid, sbx, y0, sbw, s_bar))
        svg.add('<g clip-path="url(#%s)">' % cid)
        xx = sbx
        for k, m in [("pq", p), ("classical", c13), ("tls12", c12)]:
            if m:
                w = sbw * m / n
                svg.rect(xx, y0, w, s_bar, STATUS[k][3])
                if k != "pq":
                    svg.add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ffffff" stroke-width="2"/>' % (xx, y0, xx, y0 + s_bar))
                xx += w
        svg.add("</g>")
        svg.text(sbx + 10, y0 + s_bar / 2 + 5, "%d%%" % round(100.0 * p / n), size=13, weight=700, fill="#ffffff")
        svg.text(W - pad, y0 + s_bar / 2 + 6, "%d / %d" % (p, n), size=15, weight=600, anchor="end", mono=True)
    # list panel
    strong = STATUS["classical"][2]
    svg.rect(pad, list_top, inner_w, list_h, "#fff8f6", rx=16, stroke="#f3c9c0")
    svg.text(pad + 28, list_top + 42, "Did not negotiate X25519MLKEM768", size=22, weight=700, fill=strong)
    svg.text(pad + 28 + text_w("Did not negotiate X25519MLKEM768", 22, bold=True) + 14, list_top + 42,
             "largest company first", size=17, fill=strong)
    svg.text(W - pad - 28, list_top + 42, "%d of %d shown" % (len(shown), c["nonpq"]), size=15, fill=strong, anchor="end")
    lx = pad + 28
    ly = list_top + 70
    for kind, lab in [("classical", "TLS 1.3, classical"), ("tls12", "TLS 1.2 only")]:
        icon(svg, kind, lx + 8, ly - 5, 7.5)
        svg.text(lx + 21, ly, lab, size=14, fill=INK)
        lx += 21 + text_w(lab, 14) + 22
    svg.text(lx + 8, ly, "No tag: a second tool (OpenSSL) confirmed the result.", size=14, fill=INK)
    lx, ly = pad + 28, ly + 26
    tag(svg, lx, ly, "Go only", "go")
    lx += tag_w("Go only") + 6
    svg.text(lx, ly, "not checked with OpenSSL", size=14, fill=MUTED)
    lx += text_w("not checked with OpenSSL", 14) + 22
    tag(svg, lx, ly, "no alert", "both")
    lx += tag_w("no alert") + 6
    svg.text(lx, ly, "both tools saw a classical group chosen; the PQ-only hello got a reset, not a TLS alert", size=14, fill=MUTED)
    cgap = 14
    col_w = (inner_w - 56 - (ncol - 1) * cgap) / ncol
    for i, r in enumerate(shown):
        ci, ri = divmod(i, per)
        x0 = pad + 28 + ci * (col_w + cgap)
        y0 = list_top + list_head + 14 + ri * l_row
        dim = r["openssl"] == "go"
        icon(svg, r["status"], x0 + 8, y0 - 5, 7.5)
        svg.text(x0 + 21, y0, r["ticker"], size=13, weight=700, fill=MUTED if dim else INK)
        svg.text(x0 + 66, y0, r["host"], size=12, mono=True, fill=MUTED if dim else INK)
        if r["openssl"] in ("go", "both") and x0 + 66 + mono_w(r["host"], 12) + 4 > x0 + col_w - tag_w("no alert"):
            raise SystemExit("index graphic: host %s collides with its tag" % r["host"])
        if r["openssl"] in ("go", "both"):
            lab = "Go only" if r["openssl"] == "go" else "no alert"
            tag(svg, x0 + col_w - tag_w(lab), y0, lab, r["openssl"])
    svg.add('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s"/>' % (pad, H - 76, W - pad, H - 76, RULE))
    svg.text(pad, H - 48, "Homepage host only; single scan on 2026-12-03 from one network, one IP per host; classical key exchange is not known to be broken.",
             size=15, fill=MUTED)
    svg.text(pad, H - 24, "%d rows whose host choice is doubtful (%s) are left out here and listed in the table." % (len(doubt), ", ".join(r["ticker"] for r in doubt)),
             size=15, fill=MUTED)
    return svg.render()


def tag_w(label):
    return text_w(label, 11, bold=True) + 12


def tag(svg, x0, y0, label, kind):
    w = tag_w(label)
    dash = ' stroke-dasharray="3 2"' if kind == "go" else ""
    svg.rect(x0, y0 - 13, w, 18, "#ffffff", rx=9, stroke="#8c959f", extra=dash)
    svg.text(x0 + w / 2, y0 - 0.5, label, size=11, weight=600, fill=MUTED, anchor="middle")


# --------------------------------------------------------------------------
# X share cards, 1600 x 900, dark. Content of the two name cards is set in
# scripts/famous-card.json and scripts/index-card.json and checked against the JSON.

FAMOUS_CARD = os.path.join(ROOT, "scripts", "famous-card.json")
INDEX_CARD = os.path.join(ROOT, "scripts", "index-card.json")

DARK = {"bg": "#0d1117", "ink": "#f0f6fc", "muted": "#9198a1", "faint": "#6e7681",
        "pq": ("#0f2e1b", "#3fb950", "#aff5b4", "#3fb950"),
        "classical": ("#3a1714", "#f47067", "#ffc1b8", "#f47067")}


def social_entries(cfg, side, want):
    """Resolve and validate one column of a share card against the JSON."""
    out = []
    for e in cfg[side]:
        files = e["results"] if isinstance(e["results"], list) else [e["results"]]
        for fname in files:
            hosts = social_hosts(e, fname, want)
        out.append((e["label"], sorted(set(t["host"] for t in hosts))))
    return out


def social_hosts(e, fname, want):
    targets = load(fname)["targets"]
    if "org" in e:
        hosts = [t for t in targets if t.get("company") == e["org"]]
        if not hosts:
            raise SystemExit("share card: no hosts for org %r in %s" % (e["org"], fname))
    else:
        hosts = [t for t in targets if t.get("host") in e["hosts"]]
        if sorted(set(t["host"] for t in hosts)) != sorted(set(e["hosts"])):
            raise SystemExit("share card: hosts %r not all found in %s" % (e["hosts"], fname))
    for t in hosts:
        if norm(t["classification"]) != want:
            raise SystemExit("share card: %s (%s) is %s, expected %s" % (e["label"], t["host"], t["classification"], want))
    return hosts


def pills(svg, x0, y0, w, entries, kind, size=32, ph=62, pitch=78, gap=14, fit=1.0):
    """Lay out label pills left to right, wrapping at width w. Returns the bottom y."""
    tint, stroke, text, solid = DARK[kind]
    r = ph * 0.24
    yy, xx = y0, 0
    for label in entries:
        pw = 22 + 2 * r + 14 + text_w(label, size, bold=True) * fit + 24
        if xx + pw > w and xx > 0:
            xx = 0
            yy += pitch
        svg.rect(x0 + xx, yy, pw, ph, tint, rx=ph / 2, stroke=stroke, sw=2)
        sym(svg, kind, x0 + xx + 22 + r, yy + ph / 2, r)
        svg.text(x0 + xx + 22 + 2 * r + 14, yy + ph / 2 + size * 0.35, label, size=size, weight=700, fill=DARK["ink"])
        xx += pw + gap
    return yy + ph


def card_number(svg, x0, y_base, num, den, color, size=128):
    """'62/514'-style number; returns its right edge."""
    a, b = "%d" % num, "/%d" % den
    svg.text(x0, y_base, a, size=size, weight=800, fill=color)
    bx = x0 + text_w(a, size, bold=True) - size * 0.04
    svg.text(bx, y_base, b, size=size * 0.62, weight=700, fill=DARK["muted"])
    return bx + text_w(b, size * 0.62, bold=True)


def graphic_famous_card(cfg):
    W, H, M = 1600, 900, 72
    num = load(cfg["number"]["results"])["targets"]
    st = Counter(norm(t["classification"]) for t in num)
    n_cl, total = st["classical"], len(num)
    left = social_entries(cfg, "classical", "classical")
    right = social_entries(cfg, "pq", "pq")
    desc = ("%d of %d %s. %s Does not negotiate X25519MLKEM768: %s. Negotiates it: %s. %s"
            % (n_cl, total, " ".join(cfg["headline_lines"]), cfg.get("number_note", ""),
               ", ".join(l for l, _ in left), ", ".join(l for l, _ in right), cfg["footer"]))
    svg = SVG(W, H, "%d of %d %s" % (n_cl, total, " ".join(cfg["headline_lines"])), desc,
              bg=DARK["bg"], border=None, radius=0)
    hx = card_number(svg, M, 196, n_cl, total, DARK["classical"][3]) + 36
    lines = cfg["headline_lines"]
    svg.text(hx, 132, lines[0], size=48, weight=700, fill=DARK["ink"])
    svg.text(hx, 190, lines[1], size=48, weight=700, fill=DARK["ink"])

    col_gap = 48
    col_w = (W - 2 * M - col_gap) / 2
    top = 252

    def column(x0, title, entries, kind):
        tint, stroke, text, solid = DARK[kind]
        svg.rect(x0, top, col_w, 3, solid)
        sym(svg, kind, x0 + 20, top + 54, 20)
        svg.text(x0 + 56, top + 68, title[0], size=42, weight=800, fill=text)
        svg.text(x0 + 56, top + 108, title[1], size=30, weight=500, fill=text)
        return pills(svg, x0, top + 136, col_w, [l for l, _ in entries], kind)

    b1 = column(M, cfg["classical_title"], left, "classical")
    b2 = column(M + col_w + col_gap, cfg["pq_title"], right, "pq")
    if max(b1, b2) > H - M - 60:
        raise SystemExit("famous card: names overflow into the footer; shorten the lists")
    svg.text(M, H - M, cfg["footer"], size=24, fill=DARK["muted"])
    return svg.render()


def graphic_index_card(cfg, rows, by_host, edges):
    W, H, M = 1600, 900, 72
    c = index_counts(rows)
    cdn, pq = cdn_share(edges)
    names = []
    for e in cfg["classical"]:
        for h in e["hosts"]:
            r = by_host.get(h)
            if r is None:
                raise SystemExit("index card: %s not in %s" % (h, INDEX_RESULTS))
            if r["classification"] != "classical_only":
                raise SystemExit("index card: %s (%s) is %s; only classical_only rows may be named"
                                 % (e["label"], h, r["classification"]))
            if r["openssl"] != "confirmed" or r["doubtful"]:
                raise SystemExit("index card: %s (%s) is not OpenSSL-confirmed or is doubtful" % (e["label"], h))
        names.append(e["label"])
    green = cfg["pq_line"].format(pq=pq, cdn_pct=int(round(100.0 * cdn / pq)))
    desc = ("%d of %d %s. %s: %s. %s %s"
            % (c["nonpq"], c["n"], " ".join(cfg["headline_lines"]), cfg["classical_title"],
               ", ".join(names), green, cfg["footer"]))
    svg = SVG(W, H, " ".join(cfg["headline_lines"]), desc, bg=DARK["bg"], border=None, radius=0)
    hx = card_number(svg, M, 192, c["nonpq"], c["n"], DARK["classical"][3]) + 40
    svg.text(hx, 128, cfg["headline_lines"][0], size=50, weight=700, fill=DARK["ink"])
    svg.text(hx, 188, cfg["headline_lines"][1], size=50, weight=700, fill=DARK["ink"])
    top = 246
    tint, stroke, text, solid = DARK["classical"]
    svg.rect(M, top, W - 2 * M, 3, solid)
    sym(svg, "classical", M + 20, top + 52, 20)
    svg.text(M + 56, top + 66, cfg["classical_title"], size=40, weight=800, fill=text)
    bottom = pills(svg, M, top + 92, W - 2 * M, names, "classical",
                   size=cfg.get("pill_size", 38), ph=74, pitch=88, gap=16, fit=0.92)
    gy = H - M - 78
    if bottom > gy - 50:
        raise SystemExit("index card: names overflow (bottom %d); shorten the list" % bottom)
    sym(svg, "pq", M + 20, gy - 13, 20)
    svg.text(M + 56, gy, green, size=40, weight=800, fill=DARK["pq"][2])
    svg.text(M, H - M + 4, cfg["footer"], size=23, fill=DARK["muted"])
    return svg.render()


# Bars on the edge card: (label, ANALYSIS edge name). Order is by rate at render time.
EDGE_CARD = [("CloudFront", "CloudFront"), ("Akamai", "Akamai"), ("Fastly", "Fastly"),
             ("Imperva", "Imperva"), ("Cloudflare", "Cloudflare"),
             ("Google Cloud, direct", "Google Cloud (non-CDN)"), ("No CDN detected", "no CDN pattern"),
             ("AWS, direct", "AWS (non-CDN)"), ("Azure, direct", "Azure (non-CDN, Traffic Manager/App Service)")]
EDGE_MIN_HOSTS = 5


def graphic_edge_card(edges):
    W, H, M = 1600, 900, 72
    tab = {e: (n, p) for e, n, p in edges}
    bars = []
    for lab, e in EDGE_CARD:
        n, p = tab[e]
        if n < EDGE_MIN_HOSTS:
            raise SystemExit("edge card: %s has fewer than %d hosts" % (e, EDGE_MIN_HOSTS))
        bars.append((lab, e, n, p))
    bars.sort(key=lambda b: -b[3] / b[2])
    shown = {e for _, e, _, _ in bars}
    rest = [(e, n, p) for e, n, p in edges if n >= EDGE_MIN_HOSTS and e not in shown]
    title = "The CDN did it."
    sub = "S&P 500 + Nasdaq-100 homepages that negotiated X25519MLKEM768, by who answers the handshake"
    rest_txt = "Also 5+ hosts, not shown: " + ", ".join("%s %d/%d" % (e, p, n) for e, n, p in rest) + "."
    foot = REPO + "  ·  homepage host only  ·  one scan, " + SCAN_DATE + "  ·  edge inferred from DNS and published IP ranges"
    desc = (title + " " + sub + ". " + "; ".join("%s: %d of %d (%d%%)" % (l, p, n, round(100.0 * p / n))
                                                  for l, _, n, p in bars) + ". " + rest_txt + " " + foot)
    svg = SVG(W, H, title + " " + sub, desc, bg=DARK["bg"], border=None, radius=0)
    svg.text(M, 118, title, size=72, weight=800, fill=DARK["ink"])
    svg.text(M, 170, sub, size=28, fill=DARK["muted"])
    lab_w, right_w = 380, 230
    bx = M + lab_w
    bw = W - M - right_w - bx
    top, pitch, bh = 216, 59, 38
    for i, (lab, e, n, p) in enumerate(bars):
        y0 = top + i * pitch
        is_cdn = e in CDN_EDGES
        svg.text(M, y0 + bh / 2 + 12, lab, size=34, weight=700 if is_cdn else 600,
                 fill=DARK["ink"])
        svg.rect(bx, y0, bw, bh, "#21262d", rx=8)
        if p:
            svg.rect(bx, y0, max(bw * p / n, 16), bh, DARK["pq"][3], rx=8)
        pct = "%d%%" % round(100.0 * p / n)
        svg.text(bx + bw + 20, y0 + bh / 2 + 13, pct, size=36, weight=800,
                 fill=DARK["pq"][2] if p / n >= 0.9 else (DARK["classical"][2] if p / n < 0.5 else DARK["ink"]))
        svg.text(W - M, y0 + bh / 2 + 11, "n=%d" % n, size=28, fill=DARK["muted"], anchor="end")
    yb = top + len(bars) * pitch + 8
    svg.text(M, yb + 20, rest_txt, size=21, fill=DARK["faint"])
    svg.text(M, H - M + 4, foot, size=23, fill=DARK["muted"])
    if yb + 20 > H - M - 30:
        raise SystemExit("edge card: overflow")
    return svg.render()


def sym(svg, kind, cx, cy, r):
    tint, stroke, text, solid = DARK[kind]
    svg.add('<circle cx="%.1f" cy="%.1f" r="%s" fill="%s"/>' % (cx, cy, r, solid))
    if kind == "pq":
        svg.add('<path d="M%.1f %.1f l%.1f %.1f l%.1f %.1f" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round" stroke-linejoin="round"/>'
                % (cx - r * 0.45, cy + r * 0.02, r * 0.33, r * 0.33, r * 0.6, r * -0.65, DARK["bg"], r * 0.26))
    else:
        svg.add('<path d="M%.1f %.1f h%.1f" stroke="%s" stroke-width="%.1f" stroke-linecap="round"/>'
                % (cx - r * 0.48, cy, r * 0.96, DARK["bg"], r * 0.26))


# --------------------------------------------------------------------------
# Badges

def badge(label, value, kind):
    size = 11
    lw = text_w(label, size) + 14
    vw = text_w(value, size, bold=True) + 14
    w, h = lw + vw, 20
    color = STATUS[kind][2]
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="%s: %s">\n'
            '<title>%s: %s</title>\n'
            '<clipPath id="r"><rect width="%d" height="%d" rx="4"/></clipPath>\n'
            '<g clip-path="url(#r)"><rect width="%.1f" height="%d" fill="#3d444d"/><rect x="%.1f" width="%.1f" height="%d" fill="%s"/></g>\n'
            '<g font-family="%s" font-size="%d" fill="#ffffff">'
            '<text x="%.1f" y="14">%s</text><text x="%.1f" y="14" font-weight="700">%s</text></g>\n</svg>\n'
            % (round(w), h, round(w), h, x(label), x(value), x(label), x(value), round(w), h, lw, h, lw, vw, h, color,
               FONT, size, 7, x(label), lw + 7, x(value)))


# --------------------------------------------------------------------------
# Markdown tables for the README

MARK = {"pq": "🟢 PQ", "classical": "🔴 classical only", "tls12": "🟡 classical only, TLS 1.2 only",
        "na": "⚪ n/a", "untestable": "⚪ not testable", "error": "⚪ error"}


def md_signers(cells, extras):
    out = ["| Company | Homepage | API | Login | Inbound mail (MX, :25) | Mail submission (:587) | Mailbox access (:993) |",
           "|---|---|---|---|---|---|---|"]
    for co in COMPANIES:
        row = [co]
        for key, _, _ in SURFACES:
            c = cells[(co, key)]
            s = MARK[c["status"]]
            if c["host"] and c["status"] != "na":
                hp = c["host"] + (":%d" % c["port"] if c["port"] not in (443, 25, None) else "")
                s += "<br>`%s`" % hp
                if key == "mail" and c["host"] in MX_OPERATOR:
                    s += " (%s)" % MX_OPERATOR[c["host"]]
            row.append(s)
        out.append("| " + " | ".join(row) + " |")
    e = extras[("Microsoft", "api-2")]
    out.append("")
    out.append("Also tested for Microsoft's API: `%s`, %s (selected %s)." % (e["host"], MARK[e["status"]], e["group"]))
    return "\n".join(out)


def md_famous(rows, by_host, ms):
    cnt = Counter(r["status"] for r in rows)
    n_12 = sum(r["tls12"] for r in rows)
    out = ["**%d of %d** hosts negotiated X25519MLKEM768, **%d** did not (%d of them TLS 1.2 only) and **%d** returned an error."
           % (cnt["pq"], len(rows), cnt["classical"], n_12, cnt["error"]), ""]
    out.append("Hosts that did not negotiate X25519MLKEM768, and the error host:")
    out.append("")
    out.append("| Status | Organisation | Host | Selected group | JSON category | In graphic | Note |")
    out.append("|---|---|---|---|---|---|---|")
    for r in rows:
        if r["status"] == "pq":
            continue
        key = "error" if r["status"] == "error" else ("tls12" if r["tls12"] else "classical")
        note = OMITTED.get(r["host"]) or ERROR_NOTE.get(r["host"]) or ""
        shown = "no" if (r["host"] in OMITTED or r["status"] == "error") else "yes"
        grp = r["group"] + (" (%s)" % r["version"] if r["version"] else "") if r["group"] else "-"
        out.append("| %s | %s | `%s` | %s | %s | %s | %s |" % (MARK[key], r["name"], r["host"], grp, r["category"], shown, note))
    out.append("")
    out.append("Also shown in the graphic, from the signer scan (dataset 1), not one of the 200:")
    out.append("")
    out.append("| Status | Organisation | Host | Selected group | Vantages |")
    out.append("|---|---|---|---|---|")
    for h, grp in ms:
        out.append("| %s | Microsoft | `%s` | %s | local and GitHub Actions |" % (MARK["classical"], h, grp))
    out.append("")
    out.append("Organisations in the \"negotiated\" panel (every host tested for each of them negotiated X25519MLKEM768):")
    out.append("")
    out.append("| Status | Group | Organisation | Hosts |")
    out.append("|---|---|---|---|")
    for g, orgs in PQ_GROUPS:
        for disp, names in orgs:
            hs = [r for r in rows if r["name"] in names]
            out.append("| %s | %s | %s | %s |" % (MARK["pq"], g, disp, ", ".join("`%s`" % r["host"] for r in hs)))
    return "\n".join(out)


def md_categories(rows):
    out = ["| Category | Hosts | 🟢 PQ | 🔴 classical only (TLS 1.3) | 🟡 classical only (TLS 1.2 only) | ⚪ error | PQ rate |",
           "|---|---|---|---|---|---|---|"]
    tot = Counter()
    for c in CATEGORY_ORDER:
        rs = [r for r in rows if r["category"] == c]
        v = Counter()
        for r in rs:
            v["n"] += 1
            v["pq"] += r["status"] == "pq"
            v["c13"] += r["status"] == "classical" and not r["tls12"]
            v["c12"] += r["tls12"]
            v["err"] += r["status"] == "error"
        tot.update(v)
        out.append("| %s | %d | %d | %d | %d | %d | %d%% |" % (c, v["n"], v["pq"], v["c13"], v["c12"], v["err"], round(100.0 * v["pq"] / v["n"])))
    out.append("| **All** | %d | %d | %d | %d | %d | %d%% |" % (tot["n"], tot["pq"], tot["c13"], tot["c12"], tot["err"], round(100.0 * tot["pq"] / tot["n"])))
    return "\n".join(out)


OSSL_NOTE = {"confirmed": "confirmed", "both": "classical group chosen by both; no TLS alert (reset)",
             "go": "not checked (Go only)"}


def _status_mark(r):
    if r["status"] == "pq":
        return MARK["pq"]
    return MARK["tls12"] if r["status"] == "tls12" else MARK["classical"]


def md_index_summary(rows, edges):
    def line(label, rs):
        n = len(rs)
        p = sum(r["status"] == "pq" for r in rs)
        c13 = sum(r["status"] == "classical" for r in rs)
        c12 = sum(r["status"] == "tls12" for r in rs)
        return "| %s | %d | %d | %d | %d | %.1f%% |" % (label, n, p, c13, c12, 100.0 * p / n)
    out = ["| Group | Hosts | 🟢 PQ | 🔴 classical only (TLS 1.3) | 🟡 classical only (TLS 1.2 only) | PQ rate |",
           "|---|---|---|---|---|---|"]
    out.append(line("**All**", rows))
    out.append(line("S&P 500", [r for r in rows if "S&P 500" in r["index"]]))
    out.append(line("Nasdaq-100", [r for r in rows if "Nasdaq-100" in r["index"]]))
    out.append(line("Top 100 by market cap", [r for r in rows if r["rank"] is not None and r["rank"] <= 100]))
    out.append("")
    out.append("| Sector (GICS) | Hosts | 🟢 PQ | 🔴 classical only (TLS 1.3) | 🟡 classical only (TLS 1.2 only) | PQ rate |")
    out.append("|---|---|---|---|---|---|")
    for s_, n, p, c13, c12 in index_sectors(rows):
        out.append("| %s | %d | %d | %d | %d | %d%% |" % (s_, n, p, c13, c12, round(100.0 * p / n)))
    out.append("")
    cdn, pq = cdn_share(edges)
    out.append("Edge in front of each host (from `ANALYSIS-index-local.md`; CDNs in bold). %d of the %d hosts that negotiated X25519MLKEM768 (%.1f%%) are behind a CDN."
               % (cdn, pq, 100.0 * cdn / pq))
    out.append("")
    out.append("| Edge | Hosts | 🟢 PQ | PQ rate | On the edge card |")
    out.append("|---|---|---|---|---|")
    on_card = {e for _, e in EDGE_CARD}
    for e, n, p in edges:
        out.append("| %s | %d | %d | %d%% | %s |" % ("**%s**" % e if e in CDN_EDGES else e, n, p, round(100.0 * p / n),
                                                    "yes" if e in on_card else ("no (in footnote)" if n >= EDGE_MIN_HOSTS else "no (fewer than %d hosts)" % EDGE_MIN_HOSTS)))
    return "\n".join(out)


def md_index_table(rows):
    nonpq = sorted([r for r in rows if r["status"] != "pq"], key=lambda r: r["rank"])
    out = ["Every homepage host that did not negotiate X25519MLKEM768, largest company first. \"Second tool\" is the OpenSSL check described under Methodology.", "",
           "| Rank | Ticker | Company | Index | Host | Status | Group selected | Edge | Second tool | In graphic |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in nonpq:
        if r["doubtful"]:
            continue
        idx = "+".join("NDX" if i == "Nasdaq-100" else "S&P" for i in sorted(r["index"], reverse=True))
        out.append("| %d | %s | %s | %s | `%s` | %s | %s (%s) | %s | %s | yes |"
                   % (r["rank"], r["ticker"], r["name"], idx, r["host"], _status_mark(r), r["group"], r["version"],
                      r["edge"], OSSL_NOTE[r["openssl"]]))
    out.append("")
    out.append("Doubtful rows: the measurement stands, but the host may not be what most people reach as the company's homepage. Not in the graphic or the share card.")
    out.append("")
    out.append("| Rank | Ticker | Company | Host | Status | Group selected | Second tool | Why doubtful |")
    out.append("|---|---|---|---|---|---|---|---|")
    for r in nonpq:
        if r["doubtful"]:
            out.append("| %d | %s | %s | `%s` | %s | %s (%s) | %s | %s |"
                       % (r["rank"], r["ticker"], r["name"], r["host"], _status_mark(r), r["group"], r["version"],
                          OSSL_NOTE[r["openssl"]], r["doubtful"]))
    return "\n".join(out)


def inject(readme, name, content):
    pat = re.compile(r"(<!-- BEGIN generated:%s -->\n)(.*?)(<!-- END generated:%s -->)" % (name, name), re.S)
    if not pat.search(readme):
        raise SystemExit("README has no generated:%s block" % name)
    return pat.sub(lambda m: m.group(1) + content.rstrip("\n") + "\n" + m.group(3), readme)


# --------------------------------------------------------------------------

def write(path, s):
    if path.endswith(".svg"):
        minidom.parseString(s.encode("utf-8"))  # fail loudly on malformed XML
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


def main():
    os.makedirs(ASSETS, exist_ok=True)
    cells, extras = signer_matrix()
    d, rows, by_host = famous()

    write(os.path.join(ASSETS, "signers-matrix.svg"), graphic_signers(cells, extras))
    write(os.path.join(ASSETS, "famous-sites.svg"), graphic_famous(rows, by_host, extras, cells))
    write(os.path.join(ASSETS, "famous-categories.svg"), graphic_categories(rows))
    _, irows, iby_host, edges = index_data()
    with open(FAMOUS_CARD, encoding="utf-8") as f:
        write(os.path.join(ASSETS, "famous-card.svg"), graphic_famous_card(json.load(f)))
    with open(INDEX_CARD, encoding="utf-8") as f:
        write(os.path.join(ASSETS, "index-card.svg"), graphic_index_card(json.load(f), irows, iby_host, edges))
    write(os.path.join(ASSETS, "edge-card.svg"), graphic_edge_card(edges))
    write(os.path.join(ASSETS, "index-homepages.svg"), graphic_index(irows, edges))

    cnt = Counter(r["status"] for r in rows)
    write(os.path.join(ASSETS, "badge-scan-date.svg"), badge("scan", SCAN_DATE + " UTC", "na"))
    ic = index_counts(irows)
    write(os.path.join(ASSETS, "badge-index.svg"), badge("X25519MLKEM768", "%d / %d S&P 500 + Nasdaq-100 homepages" % (ic["pq"], ic["n"]), "pq"))
    write(os.path.join(ASSETS, "badge-famous.svg"), badge("X25519MLKEM768", "%d / %d well-known hosts" % (cnt["pq"], len(rows)), "pq"))
    signer_web_all = sum(all(cells[(co, k)]["status"] == "pq" for k in ("homepage", "api", "auth")) for co in COMPANIES)
    write(os.path.join(ASSETS, "badge-signers.svg"), badge("co-signers, all web endpoints PQ", "%d / %d" % (signer_web_all, len(COMPANIES)), "pq"))

    with open(README, encoding="utf-8") as f:
        readme = f.read()
    readme = inject(readme, "signers-table", md_signers(cells, extras))
    readme = inject(readme, "index-summary", md_index_summary(irows, edges))
    readme = inject(readme, "index-table", md_index_table(irows))
    ms = [(h, (cells.get(("Microsoft", k)) or extras[("Microsoft", k)])["group"])
          for k, h in [("auth", "login.microsoftonline.com"), ("api", "graph.microsoft.com"), ("api-2", "management.azure.com")]]
    readme = inject(readme, "famous-table", md_famous(rows, by_host, ms))
    readme = inject(readme, "categories-table", md_categories(rows))
    with open(README, "w", encoding="utf-8", newline="\n") as f:
        f.write(readme)

    # Totals, for checking against prose.
    n_12 = sum(r["tls12"] for r in rows)
    print("famous: %d hosts, %d PQ, %d classical (%d TLS 1.2 only), %d error"
          % (len(rows), cnt["pq"], cnt["classical"], n_12, cnt["error"]))
    for c in CATEGORY_ORDER:
        rs = [r for r in rows if r["category"] == c]
        print("  %-34s %3d/%-3d" % (c, sum(r["status"] == "pq" for r in rs), len(rs)))
    ic = index_counts(irows)
    cdn, pq = cdn_share(edges)
    print("index: %d hosts, %d PQ, %d not (%d classical TLS 1.3, %d TLS 1.2 only); %d of %d PQ hosts behind a CDN (%.1f%%)"
          % (ic["n"], ic["pq"], ic["nonpq"], ic["c13"], ic["c12"], cdn, pq, 100.0 * cdn / pq))
    sc = Counter(cells[k]["status"] for k in cells)
    print("signers: %s; companies with all web endpoints PQ: %d/8" % (dict(sc), signer_web_all))


if __name__ == "__main__":
    sys.exit(main())
