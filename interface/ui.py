"""TITAN design system: theme CSS, icons and small HTML components.

Pure presentation. Nothing here touches the build, test or repair logic.
All functions return HTML strings that app.py / views.py pass to st.markdown(unsafe_allow_html=True).
Every returned string starts with a block tag and has no blank lines, so Markdown leaves it alone.

Design tokens
  surface   #0B0D12 page, #141822 cards, #1A1F2B raised
  accent    violet #7C5CFF to blue #4C6EF5, cyan #22D3EE as a highlight
  status    green #34D399, amber #FBBF24, red #F87171, blue #60A5FA
  type      Inter (UI) and JetBrains Mono (logs, terminal), falls back to system fonts offline
"""
import html as _h
import math
import re

# ---------------------------------------------------------------- icons (24px, stroke style)

ICONS = {
    "home": '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h5v-6h4v6h5V10"/>',
    "dashboard": '<rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/>',
    "chat": '<path d="M21 15a2 2 0 0 1-2 2H8l-5 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.5 2.5L16 9.5"/>',
    "alert": '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/>',
    "x": '<circle cx="12" cy="12" r="9"/><path d="M9 9l6 6M15 9l-6 6"/>',
    "shield": '<path d="M12 3l8 3v6c0 4.5-3.2 8-8 9-4.8-1-8-4.5-8-9V6z"/>',
    "zap": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    "flask": '<path d="M9 3h6"/><path d="M10 3v6L4.5 19a1.5 1.5 0 0 0 1.3 2h12.4a1.5 1.5 0 0 0 1.3-2L14 9V3"/>',
    "file": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h6"/>',
    "bug": '<rect x="8" y="8" width="8" height="11" rx="4"/><path d="M12 8V5M8 12H4M16 12h4M8 17l-3 2M16 17l3 2M9 5l1.5 2M15 5l-1.5 2"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "phone": '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    "terminal": '<path d="M4 17l6-5-6-5M12 19h8"/>',
    "activity": '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
    "sparkle": '<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "inbox": '<path d="M3 13l3-8h12l3 8v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M3 13h5l1 3h6l1-3h5"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8v.5"/>',
    "code": '<path d="M8 8l-5 4 5 4M16 8l5 4-5 4M14 5l-4 14"/>',
    "wrench": '<path d="M14.7 6.3a4 4 0 0 0 5 5L21 12.6 12.6 21 3 11.4 11.4 3z"/>',
}


def icon(name, size=18, cls=""):
    return ('<svg class="ic %s" width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
            % (cls, size, size, ICONS[name]))


def logo_html(size=30, uid="a", wordmark=True):
    mark = ('<svg width="%d" height="%d" viewBox="0 0 32 32" role="img" aria-label="TITAN logo"><defs>'
            '<linearGradient id="tg%s" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7C5CFF"/>'
            '<stop offset="1" stop-color="#22D3EE"/></linearGradient></defs>'
            '<rect width="32" height="32" rx="9" fill="url(#tg%s)"/>'
            '<path d="M9 10.5h14M16 10.5V23" stroke="#0B0D12" stroke-width="3.2" stroke-linecap="round"/></svg>'
            % (size, size, uid, uid))
    word = '<span class="logo-word">TITAN</span>' if wordmark else ""
    return '<div class="logo">%s%s</div>' % (mark, word)


# ---------------------------------------------------------------- small components

def esc(x):
    return _h.escape(str(x))


def badge(kind, text):
    """kind: good | warn | bad | info | mute"""
    return '<span class="badge %s"><span class="dot"></span>%s</span>' % (kind, esc(text))


def verdict_badge(verdict):
    kind = {"PASS": "good", "PASS WITH WARNINGS": "warn", "FAIL": "bad"}.get(verdict, "mute")
    return badge(kind, {"PASS": "Passing", "PASS WITH WARNINGS": "Passing with warnings", "FAIL": "Failing"}.get(verdict, "Not tested"))


def health_badge(health):
    kind, text = {"pass": ("good", "All checks passing"), "fail": ("bad", "Checks failing")}.get(health, ("mute", "Not checked yet"))
    return badge(kind, text)


def stat_card(label, value, hint="", icon_name="activity", tone=""):
    return ('<div class="stat %s"><div class="stat-top"><span class="stat-label">%s</span><span class="stat-ic">%s</span></div>'
            '<div class="stat-value">%s</div><div class="stat-hint">%s</div></div>'
            % (tone, esc(label), icon(icon_name, 16), esc(value), esc(hint)))


def notice(kind, title, body=""):
    """kind: info | warn | error. Used for error and info states."""
    ic = {"info": "info", "warn": "alert", "error": "x"}[kind]
    role = "alert" if kind in ("warn", "error") else "status"
    return ('<div class="notice %s" role="%s"><span class="notice-ic">%s</span><div><div class="notice-title">%s</div>%s</div></div>'
            % (kind, role, icon(ic, 18), esc(title), ('<div class="notice-body">%s</div>' % esc(body)) if body else ""))


def empty_state(icon_name, title, body):
    return ('<div class="empty"><div class="empty-ic">%s</div><div class="empty-title">%s</div><div class="empty-body">%s</div></div>'
            % (icon(icon_name, 22), esc(title), esc(body)))


def skeleton(lines=4):
    return '<div class="skel" aria-label="Loading">%s</div>' % "".join('<div class="skel-line" style="width:%d%%"></div>' % w for w in (92, 78, 86, 60, 70)[:lines])


def section_head(eyebrow, title, body=""):
    return ('<div class="sec-head"><div class="eyebrow">%s</div><h2>%s</h2>%s</div>'
            % (esc(eyebrow), esc(title), ('<p>%s</p>' % esc(body)) if body else ""))


def donut(segments, label="apps"):
    """segments: [(name, count, css color)]. Returns an SVG donut with a legend."""
    total = sum(c for _, c, _ in segments)
    r, C = 42, 2 * math.pi * 42
    arcs, offset = "", 0.0
    for _, count, color in segments:
        if count:
            seg = count / total * C
            arcs += ('<circle cx="60" cy="60" r="%d" fill="none" stroke="%s" stroke-width="14" stroke-dasharray="%.2f %.2f" '
                     'stroke-dashoffset="%.2f" transform="rotate(-90 60 60)"/>' % (r, color, max(seg - 2, 0.5), C, -offset))
            offset += seg
    if not total:
        arcs = '<circle cx="60" cy="60" r="42" fill="none" stroke="#252B3A" stroke-width="14"/>'
    legend = "".join('<div class="lg"><span class="sw" style="background:%s"></span><span>%s</span><b>%d</b></div>' % (color, esc(name), count)
                     for name, count, color in segments)
    desc = ", ".join("%d %s" % (c, n.lower()) for n, c, _ in segments if c) or "no data"
    return ('<div class="donut"><svg width="132" height="132" viewBox="0 0 120 120" role="img" aria-label="Health overview: %s">%s'
            '<text x="60" y="58" text-anchor="middle" class="d-num">%d</text><text x="60" y="76" text-anchor="middle" class="d-lbl">%s</text></svg>'
            '<div class="legend">%s</div></div>' % (esc(desc), arcs, total, esc(label), legend))


def bars(rows):
    """rows: [(name, passed, total)] -> horizontal progress bars."""
    out = []
    for name, passed, total in rows:
        pct = (passed / total * 100) if total else 0
        tone = "good" if total and passed == total else "bad" if total and passed < total / 2 else "warn"
        out.append('<div class="bar-row"><div class="bar-name">%s</div><div class="bar-track"><div class="bar-fill %s" style="width:%.0f%%"></div></div>'
                   '<div class="bar-val">%d/%d</div></div>' % (esc(name), tone, pct, passed, total))
    return '<div class="bars">%s</div>' % "".join(out)


# ---------------------------------------------------------------- progress panel (moved from app.py)

TAGS = {
    "BUILD": ("Build", "info"), "TESTGEN": ("Tests", "info"), "TEST": ("Test", "info"),
    "FAILED": ("Failed", "bad"), "DETECT": ("Found", "bad"), "FIX": ("Fix", "warn"),
    "PASSED": ("Passed", "good"), "READY": ("Ready", "good"), "GAVE UP": ("Gave up", "bad"),
    "BREAK": ("Break", "warn"),
}
CHIP_INDEX = {"BUILD": 1, "TESTGEN": 2, "TEST": 2, "FAILED": 3, "DETECT": 3, "FIX": 3,
              "PASSED": 4, "READY": 4, "GAVE UP": 3}
CHIP_NAMES = ["Understand", "Build", "Test", "Repair", "Ready"]


def readable_failure(text):
    """Turn raw pytest lines into one readable sentence."""
    msg = ""
    m = re.search(r"assert\s+([-\d.]+)\s+in\s+\[([^\]]*)\]", text)
    shown = re.search(r"\(\s*'([^']{1,80})'\s*\)", text)
    if m:
        got = ("the page shows '%s'" % shown.group(1)) if shown else ("it got [%s]" % m.group(2))
        msg = f"Expected {m.group(1)} but {got}."
    else:
        m = re.search(r"where\s+([-\d.]+)\s*=\s*abs\(\(?\s*([-\d.]+)\s*-\s*([-\d.]+)", text)
    if m and not msg:
        msg = f"Got {m.group(2)} but expected {m.group(3)}."
    elif not msg:
        m = re.search(r"expected (.+?), got (.+)", text)
        if m:
            msg = f"Expected {m.group(1)}, got {m.group(2)}."
        else:
            lines = [ln[1:].strip() for ln in text.splitlines() if ln.startswith("E ") and not ln[1:].strip().startswith("+")]
            msg = " ".join(lines[:2])
    names = re.findall(r"FAILED \S+::(\w+)", text)
    if names:
        shown = ", ".join(n.replace("test_", "", 1).replace("_", " ") for n in names[:3])
        msg = (msg + " " if msg else "") + "Failing: " + shown + ("..." if len(names) > 3 else "")
    return msg or text.strip()


def log_html(log, running=False):
    if not log:
        if running:
            return skeleton(4)
        return empty_state("terminal", "Nothing running yet",
                           "Build an app, or use the demo controls in the sidebar. Every step shows up here live.")
    rows = []
    for line in log:
        key, sep, rest = line.partition(":")
        key = key.strip()
        if key in TAGS and sep:
            label, kind = TAGS[key]
            body = readable_failure(rest.strip()) if key == "DETECT" else rest.strip()
            rows.append('<div class="logline"><span class="tag %s">%s</span><span class="logtext">%s</span></div>'
                        % (kind, label, esc(body[:400]).replace("\n", "<br>")))
        else:
            body = readable_failure(line) if ("E " in line or "FAILED" in line) else line
            rows.append('<div class="logline"><span class="tag mute">&middot;</span><span class="logtext muted">%s</span></div>'
                        % esc(body[:400]).replace("\n", "<br>"))
    out = '<div class="log">%s</div>' % "".join(rows)
    if not running and any(l.startswith("GAVE UP") for l in log):
        out += notice("error", "TITAN could not finish this step",
                      "The details are in the log above. If Gemini is busy, wait a minute and try again.")
    return out


def chips_html(log, stage, running):
    seen, last = set(), None
    for line in log:
        key = line.split(":")[0].strip()
        if key in CHIP_INDEX:
            seen.add(CHIP_INDEX[key])
            last = CHIP_INDEX[key]
    ended_ok = bool(log) and log[-1].split(":")[0].strip() in ("READY", "PASSED")
    gave_up = any(l.startswith("GAVE UP") for l in log)
    out = []
    for i, name in enumerate(CHIP_NAMES):
        if i == 0:
            state = "active" if stage in ("idea", "clarify", "confirm") else "done"
        elif i not in seen:
            state = "idle"
        elif gave_up and i == 3:
            state = "bad"
        elif running and i == last:
            state = "active"
        elif i == 3 and not ended_ok and not running and last == 3:
            state = "bad"
        else:
            state = "done"
        mark = {"done": icon("check", 14), "bad": icon("x", 14)}.get(state, '<span class="pip"></span>')
        out.append('<span class="chip %s">%s%s</span>' % (state, mark, name))
    return '<div class="chips">%s</div>' % '<span class="arrow">&rsaquo;</span>'.join(out)


# ---------------------------------------------------------------- report panel

_ST = {"pass": ("good", "check"), "warn": ("warn", "alert"), "fail": ("bad", "x")}


def report_html(rep):
    s = rep["summary"]
    out = ['<div class="rep-head">%s<span class="muted">%s</span></div>' % (verdict_badge(rep["verdict"]), esc(rep.get("created", "")))]
    out.append('<div class="stat-grid sm">%s%s%s</div>' % (
        stat_card("Tests passed", "%d / %d" % (s["tests_passed"], s["tests_total"]), "functional tests", "flask", "good" if s["tests_failed"] == 0 else "bad"),
        stat_card("Failures", s["failures"], "need fixing", "x", "bad" if s["failures"] else ""),
        stat_card("Warnings", s["warnings"], "worth a look", "alert", "warn" if s["warnings"] else "")))
    for title, key in (("Functional tests", "functional"), ("Quality checks", "quality"), ("Basic code scan", "code")):
        rows = []
        for r in rep[key]:
            kind, ic = _ST[r["status"]]
            extra = r.get("detail") or r.get("what") or ""
            rows.append('<div class="chk"><span class="chk-ic %s">%s</span><div><div class="chk-name">%s</div>%s</div></div>'
                        % (kind, icon(ic, 16), esc(r["name"]), ('<div class="chk-detail">%s</div>' % esc(extra)) if extra else ""))
        out.append('<div class="chk-group"><div class="chk-title">%s</div>%s</div>' % (esc(title), "".join(rows)))
    return "".join(out)


# ---------------------------------------------------------------- landing page pieces

def terminal_html():
    lines = [
        ("good", "Understand", "attendance calculator"),
        ("good", "Build", "apps/attendance-calculator/app.html"),
        ("good", "Test", "4 of 4 checks passed"),
        ("bad", "Break", "formula changed: 75% became 0.75"),
        ("bad", "Found", "expected 75.0, the page shows 0.75%"),
        ("warn", "Fix", "asking the AI for a patch"),
        ("good", "Passed", "fixed after 1 attempt"),
    ]
    rows = "".join('<div class="t-line"><span class="tag %s">%s</span><span>%s</span></div>' % (k, esc(a), esc(b)) for k, a, b in lines)
    return ('<div class="terminal" role="img" aria-label="Example TITAN run: build, break, detect, fix, pass">'
            '<div class="t-bar"><span></span><span></span><span></span><b>titan run</b></div><div class="t-body mono">%s</div></div>' % rows)


PIPELINE = [
    ("chat", "Clarify", "Asks 3 short questions and pushes back on vague answers."),
    ("sparkle", "Build", "Writes a minimal single-page app from your answers."),
    ("flask", "Test", "Writes its own tests and runs them in a real browser."),
    ("wrench", "Repair", "Reads failures and patches the code, up to 3 tries."),
    ("file", "Report", "Gives you a clear pass, warning or fail report."),
]


def pipeline_html():
    steps = "".join('<div class="step"><div class="step-n">%d</div><div class="step-ic">%s</div><div class="step-t">%s</div><div class="step-d">%s</div></div>'
                    % (i + 1, icon(ic, 20), esc(t), esc(d)) for i, (ic, t, d) in enumerate(PIPELINE))
    return '<div class="pipeline">%s</div>' % steps


FEATURES = [
    ("sparkle", "Idea to app", "Describe what you want in plain English. TITAN writes a working single-page web app."),
    ("chat", "Asks before it builds", "Short, concrete questions with examples. Vague answers get a polite pushback."),
    ("flask", "Tests itself", "Every app gets generated tests plus general checks, run in a real headless browser."),
    ("wrench", "Self-repair", "When a check fails, TITAN sends the failure to the AI, applies the patch and tests again."),
    ("file", "Clear reports", "A readable verdict with tests, quality checks and a basic code scan you can download."),
    ("phone", "Phone-ready checks", "Checks the layout at phone width, labels, load time and console errors."),
]


def features_html():
    cards = "".join('<div class="feat"><div class="feat-ic">%s</div><div class="feat-t">%s</div><div class="feat-d">%s</div></div>'
                    % (icon(ic, 20), esc(t), esc(d)) for ic, t, d in FEATURES)
    return '<div class="feat-grid">%s</div>' % cards


def footer_html(repo_url):
    return ('<div class="footer"><div class="foot-left">%s<p>Type an idea. Get a tested, working app.</p></div>'
            '<div class="foot-right"><a href="%s" target="_blank" rel="noopener noreferrer">%s GitHub</a>'
            '<span>Group G31 &middot; Guide: Prof. Bhagav Gor</span></div></div>' % (logo_html(26, "f"), esc(repo_url), icon("code", 16)))


# ---------------------------------------------------------------- theme CSS

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
:root{--bg:#0B0D12;--bg2:#0F1218;--card:#141822;--card2:#1A1F2B;--border:#252B3A;--border2:#343C52;--text:#E8EBF3;--muted:#9AA3B8;
--accent:#7C5CFF;--accent2:#4C6EF5;--cyan:#22D3EE;--good:#34D399;--warn:#FBBF24;--bad:#F87171;--info:#60A5FA;--radius:14px;
--font:'Inter',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;--mono:'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.stApp{background:radial-gradient(900px 420px at 78% -8%,rgba(124,92,255,.16),transparent 62%),radial-gradient(700px 360px at -5% 0%,rgba(34,211,238,.07),transparent 60%),var(--bg);color:var(--text)}
.stApp,.stApp *:not([data-testid="stIconMaterial"]):not([class*="material"]):not(code):not(pre):not(.mono):not(.mono *){font-family:var(--font)}
.mono,.mono *{font-family:var(--mono)}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="stStatusWidget"]{display:none!important}
[data-testid="stHeader"]{background:transparent}
.block-container,[data-testid="stMainBlockContainer"]{max-width:1240px;padding:0 1.5rem 3rem}
h1,h2,h3{letter-spacing:-.02em;color:var(--text)}
a{color:var(--cyan)}
:focus-visible{outline:2px solid var(--cyan)!important;outline-offset:2px}
::selection{background:rgba(124,92,255,.45)}
*{scrollbar-width:thin;scrollbar-color:var(--border2) transparent}
.muted{color:var(--muted)}
.ic{flex:none;vertical-align:-3px}

/* navbar */
[data-testid="stLayoutWrapper"]:has(>.st-key-navbar){position:sticky;top:0;z-index:50}
.st-key-navbar{position:relative;background:rgba(11,13,18,.82);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);
 border-bottom:1px solid var(--border);margin:0 -1.5rem 1.4rem;padding:.55rem 1.5rem}
.st-key-navbar [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;align-items:center;gap:.3rem}
.st-key-navbar [data-testid="stColumn"]{flex:0 0 auto!important;width:auto!important;min-width:0!important}
.st-key-navbar [data-testid="stColumn"]:nth-child(5){flex:1 1 auto!important}
.logo{display:flex;align-items:center;gap:10px}.logo-word{font-weight:700;letter-spacing:.14em;font-size:15px;color:var(--text)}
div[class*="st-key-nav_"] button{background:transparent!important;border:1px solid transparent!important;color:var(--muted)!important;font-weight:500;box-shadow:none!important}
div[class*="st-key-nav_"] button:hover{color:var(--text)!important;background:var(--card)!important}
div[class*="st-key-nav_"][class*="_on"] button{color:var(--text)!important;background:var(--card2)!important;border-color:var(--border)!important}

/* buttons */
.stButton>button,.stDownloadButton>button,.stLinkButton>a{border-radius:10px;border:1px solid var(--border);background:var(--card);color:var(--text);font-weight:500;
 transition:border-color .18s,background .18s,transform .18s,box-shadow .18s}
.stButton>button:hover,.stDownloadButton>button:hover,.stLinkButton>a:hover{border-color:var(--accent);background:var(--card2);color:var(--text);transform:translateY(-1px)}
.stButton>button:active{transform:translateY(0)}
.stButton>button:disabled{opacity:.45;transform:none}
.stButton>button[kind="primary"],[data-testid="stBaseButton-primary"]{background:linear-gradient(135deg,#6B4CF0,#4C6EF5)!important;border:1px solid rgba(255,255,255,.12)!important;color:#fff!important;
 box-shadow:0 6px 20px -8px rgba(108,76,240,.7)}
[data-testid="stBaseButton-primary"]:hover{filter:brightness(1.1);box-shadow:0 8px 24px -8px rgba(108,76,240,.9)}

/* cards, inputs, chat, tabs */
[data-testid="stVerticalBlockBorderWrapper"]{border-radius:var(--radius)!important;border-color:var(--border)!important;background:rgba(20,24,34,.72)}
[data-baseweb="select"]>div,[data-testid="stTextInput"] input,textarea{border-radius:10px!important;background:var(--bg2)!important;border-color:var(--border)!important}
[data-baseweb="select"]>div:focus-within,textarea:focus{border-color:var(--accent)!important}
[data-testid="stChatInput"]{border-radius:14px!important;border:1px solid var(--border2)!important;background:var(--card)!important;transition:border-color .18s,box-shadow .18s}
[data-testid="stChatInput"]:focus-within{border-color:var(--accent)!important;box-shadow:0 0 0 3px rgba(124,92,255,.22)}
[data-testid="stChatMessage"]{background:transparent;padding:.35rem .25rem;animation:fadeUp .3s ease both}
[data-testid="stChatMessageAvatarAssistant"]{background:linear-gradient(135deg,#7C5CFF,#22D3EE)!important;color:#0B0D12!important}
[data-testid="stChatMessageAvatarUser"]{background:var(--card2)!important;color:var(--text)!important}
[data-baseweb="tab-list"]{gap:4px;border-bottom:1px solid var(--border)}
[data-baseweb="tab"]{background:transparent!important;color:var(--muted)!important;border-radius:8px 8px 0 0;font-weight:500}
[data-baseweb="tab"][aria-selected="true"]{color:var(--text)!important}
[data-baseweb="tab-highlight"]{background:linear-gradient(90deg,var(--accent),var(--cyan))!important;height:2px!important}
iframe{border:1px solid var(--border)!important;border-radius:0 0 12px 12px;background:#fff}

/* sidebar */
[data-testid="stSidebar"]{background:#0D1016;border-right:1px solid var(--border)}
.side-h{font-size:11px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin:.4rem 0 .5rem}
div[class*="st-key-app_"] button{justify-content:flex-start;width:100%;background:transparent;border-color:transparent;color:var(--muted);padding:.35rem .6rem}
div[class*="st-key-app_"] button:hover{background:var(--card);color:var(--text);border-color:var(--border)}
div[class*="st-key-app_"] button::before{content:"";flex:none;width:7px;height:7px;border-radius:50%;margin-right:9px;background:var(--border2)}
div[class*="st-key-app_"][class*="_on"] button{background:var(--card2);color:var(--text);border-color:var(--border);box-shadow:inset 2px 0 0 var(--accent)}
.sys{display:flex;align-items:center;gap:8px;font-size:12px;color:var(--muted);padding:.4rem 0}
.sys .dot{width:7px;height:7px;border-radius:50%;background:var(--good)}.sys.off .dot{background:var(--warn)}

/* badges, chips, log */
.badge{display:inline-flex;align-items:center;gap:7px;padding:4px 12px;border-radius:999px;font-size:12.5px;font-weight:600;border:1px solid transparent;white-space:nowrap}
.badge .dot{width:6px;height:6px;border-radius:50%;background:currentColor}
.badge.good{color:var(--good);background:rgba(52,211,153,.12);border-color:rgba(52,211,153,.3)}
.badge.warn{color:var(--warn);background:rgba(251,191,36,.12);border-color:rgba(251,191,36,.3)}
.badge.bad{color:var(--bad);background:rgba(248,113,113,.12);border-color:rgba(248,113,113,.3)}
.badge.info{color:var(--info);background:rgba(96,165,250,.12);border-color:rgba(96,165,250,.3)}
.badge.mute{color:var(--muted);background:rgba(154,163,184,.1);border-color:var(--border)}
.chips{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:.3rem 0 1rem}
.chip{display:inline-flex;align-items:center;gap:6px;padding:5px 12px;border-radius:999px;font-size:12.5px;font-weight:600;border:1px solid var(--border);color:var(--muted);background:var(--bg2)}
.chip .pip{width:6px;height:6px;border-radius:50%;background:var(--border2)}
.chip.done{color:var(--good);border-color:rgba(52,211,153,.4);background:rgba(52,211,153,.08)}
.chip.bad{color:var(--bad);border-color:rgba(248,113,113,.4);background:rgba(248,113,113,.08)}
.chip.active{color:var(--info);border-color:rgba(96,165,250,.5);background:rgba(96,165,250,.1)}
.chip.active .pip{background:var(--info);animation:pulse 1.4s ease-in-out infinite}
.arrow{color:var(--border2)}
.log{display:flex;flex-direction:column}
.logline{display:flex;gap:12px;align-items:flex-start;padding:8px 0;border-bottom:1px solid var(--border);font-size:13.5px;line-height:1.5;animation:fadeUp .25s ease both}
.logline:last-child{border-bottom:0}.logtext{font-family:var(--mono);font-size:12.5px;word-break:break-word}
.tag{flex:0 0 64px;text-align:center;padding:1px 6px;border-radius:6px;font-size:11.5px;font-weight:700;letter-spacing:.02em}
.tag.info{background:rgba(96,165,250,.14);color:var(--info)}.tag.good{background:rgba(52,211,153,.14);color:var(--good)}
.tag.bad{background:rgba(248,113,113,.14);color:var(--bad)}.tag.warn{background:rgba(251,191,36,.14);color:var(--warn)}.tag.mute{color:var(--muted)}

/* states */
.notice{display:flex;gap:12px;padding:12px 14px;border-radius:12px;border:1px solid var(--border);margin:.6rem 0;font-size:14px}
.notice-title{font-weight:600}.notice-body{color:var(--muted);margin-top:2px}
.notice.info{background:rgba(96,165,250,.08);border-color:rgba(96,165,250,.3)}.notice.info .notice-ic{color:var(--info)}
.notice.warn{background:rgba(251,191,36,.08);border-color:rgba(251,191,36,.3)}.notice.warn .notice-ic{color:var(--warn)}
.notice.error{background:rgba(248,113,113,.08);border-color:rgba(248,113,113,.3)}.notice.error .notice-ic{color:var(--bad)}
.empty{display:flex;flex-direction:column;align-items:center;text-align:center;padding:34px 18px;border:1px dashed var(--border2);border-radius:14px;color:var(--muted)}
.empty-ic{width:46px;height:46px;border-radius:12px;display:grid;place-items:center;background:var(--card2);color:var(--cyan);margin-bottom:12px}
.empty-title{color:var(--text);font-weight:600;margin-bottom:4px}.empty-body{max-width:34ch;font-size:13.5px}
.skel{display:flex;flex-direction:column;gap:12px;padding:6px 0}
.skel-line{height:14px;border-radius:7px;background:linear-gradient(90deg,var(--card2),#252B3A,var(--card2));background-size:200% 100%;animation:shimmer 1.4s linear infinite}

/* stats, charts, report */
.stat-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:16px}.stat-grid.sm{grid-template-columns:repeat(3,1fr);gap:8px}
.stat{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:16px 18px;transition:border-color .18s,transform .18s}
.stat:hover{border-color:var(--border2);transform:translateY(-1px)}
.stat-top{display:flex;justify-content:space-between;align-items:center;color:var(--muted);font-size:13px;font-weight:500}
.stat-ic{display:grid;place-items:center;width:28px;height:28px;border-radius:8px;background:var(--card2)}
.stat-value{font-size:30px;font-weight:700;letter-spacing:-.02em;margin-top:8px}.stat-hint{color:var(--muted);font-size:12.5px;margin-top:2px}
.stat.good .stat-value{color:var(--good)}.stat.bad .stat-value{color:var(--bad)}.stat.warn .stat-value{color:var(--warn)}
.sm .stat{padding:12px 14px}.sm .stat-value{font-size:22px;margin-top:4px}.sm .stat-ic{display:none}
.panel{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:18px 20px;height:100%}
.panel-t{font-weight:600;margin-bottom:12px}
.donut{display:flex;align-items:center;gap:22px;flex-wrap:wrap}.d-num{fill:var(--text);font-size:24px;font-weight:700}.d-lbl{fill:var(--muted);font-size:9px}
.legend{display:flex;flex-direction:column;gap:8px;font-size:13.5px;min-width:150px}.lg{display:flex;align-items:center;gap:8px;color:var(--muted)}.lg b{margin-left:auto;color:var(--text)}
.sw{width:10px;height:10px;border-radius:3px}
.bars{display:flex;flex-direction:column;gap:12px}.bar-row{display:grid;grid-template-columns:minmax(80px,1.2fr) 3fr auto;gap:12px;align-items:center;font-size:13px}
.bar-name{color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.bar-track{height:8px;border-radius:99px;background:var(--card2);overflow:hidden}
.bar-fill{height:100%;border-radius:99px;transition:width .5s ease}.bar-fill.good{background:var(--good)}.bar-fill.warn{background:var(--warn)}.bar-fill.bad{background:var(--bad)}.bar-val{font-variant-numeric:tabular-nums}
.rep-head{display:flex;justify-content:space-between;align-items:center;margin:.3rem 0 .8rem;font-size:13px}
.chk-group{margin-top:14px}.chk-title{font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin-bottom:6px}
.chk{display:flex;gap:10px;padding:8px 0;border-bottom:1px solid var(--border);font-size:13.5px}.chk:last-child{border-bottom:0}
.chk-ic.good{color:var(--good)}.chk-ic.warn{color:var(--warn)}.chk-ic.bad{color:var(--bad)}.chk-name{font-weight:500}.chk-detail{color:var(--muted);font-size:12.5px;word-break:break-word}
.app-row{display:flex;align-items:center;gap:16px;flex-wrap:wrap;background:var(--card);border:1px solid var(--border);border-radius:12px;padding:12px 16px;transition:border-color .18s,transform .18s}
.app-row:hover{border-color:var(--border2)}.app-main{flex:1 1 220px;min-width:0}.app-name{font-weight:600}.app-idea{color:var(--muted);font-size:13px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.app-meta{display:flex;gap:18px;color:var(--muted);font-size:13px;align-items:center;flex-wrap:wrap}.app-meta b{color:var(--text);font-weight:600}
.frame-bar{display:flex;align-items:center;gap:6px;padding:8px 12px;border:1px solid var(--border);border-bottom:0;border-radius:12px 12px 0 0;background:var(--card2);font-size:12px;color:var(--muted)}
.frame-bar i{width:9px;height:9px;border-radius:50%;background:var(--border2);display:inline-block}.frame-bar span{margin-left:8px;font-family:var(--mono)}

/* page headers */
.page-h{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:1rem}
.page-h h1{font-size:28px;font-weight:700;margin:0}.page-h p{color:var(--muted);margin:.2rem 0 0}

/* landing */
.hero-eyebrow,.eyebrow{display:inline-flex;align-items:center;gap:8px;font-size:12.5px;font-weight:600;color:var(--cyan);letter-spacing:.04em}
.hero-eyebrow{padding:5px 12px;border:1px solid rgba(34,211,238,.3);border-radius:999px;background:rgba(34,211,238,.07)}
.hero h1{font-size:clamp(2.2rem,5vw,3.7rem);line-height:1.05;font-weight:700;margin:18px 0 14px;animation:fadeUp .5s ease both}
.grad{background:linear-gradient(90deg,#A78BFA,#60A5FA 55%,#22D3EE);-webkit-background-clip:text;background-clip:text;color:transparent}
.hero p{color:var(--muted);font-size:1.1rem;line-height:1.6;max-width:52ch;margin:0 0 6px}
.hero-note{color:var(--muted);font-size:13px;margin-top:6px}
.terminal{background:#0A0C11;border:1px solid var(--border2);border-radius:14px;box-shadow:0 30px 60px -30px rgba(124,92,255,.45);overflow:hidden;animation:fadeUp .6s ease both}
.t-bar{display:flex;align-items:center;gap:6px;padding:10px 14px;border-bottom:1px solid var(--border);background:#0F1218}
.t-bar span{width:10px;height:10px;border-radius:50%;background:var(--border2)}.t-bar b{margin-left:10px;font-size:12px;font-weight:500;color:var(--muted);font-family:var(--mono)}
.t-body{padding:14px 16px;display:flex;flex-direction:column;gap:9px;font-size:12.5px}.t-line{display:flex;gap:12px;align-items:flex-start}
.sec-head{margin:3.2rem 0 1.2rem}.sec-head h2{font-size:clamp(1.5rem,3vw,2.1rem);margin:.4rem 0 .3rem;font-weight:700}.sec-head p{color:var(--muted);max-width:60ch;margin:0}
.pipeline{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px}
.step{position:relative;background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:18px;transition:border-color .18s,transform .18s}
.step:hover,.feat:hover{border-color:var(--accent);transform:translateY(-2px)}
.step-n{position:absolute;top:14px;right:16px;font-family:var(--mono);font-size:12px;color:var(--muted)}
.step-ic,.feat-ic{width:38px;height:38px;border-radius:10px;display:grid;place-items:center;background:linear-gradient(135deg,rgba(124,92,255,.22),rgba(34,211,238,.12));color:#C4B5FD;margin-bottom:12px}
.step-t,.feat-t{font-weight:600;margin-bottom:4px}.step-d,.feat-d{color:var(--muted);font-size:13.5px;line-height:1.55}
.feat-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}
.feat{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:20px;transition:border-color .18s,transform .18s}
.cta-band{margin:3.2rem 0 1rem;padding:34px;border:1px solid var(--border2);border-radius:18px;text-align:center;background:radial-gradient(500px 200px at 50% 0%,rgba(124,92,255,.22),transparent 70%),var(--card)}
.cta-band h2{font-size:clamp(1.4rem,3vw,2rem);margin:0 0 6px}.cta-band p{color:var(--muted);margin:0 0 4px}
.footer{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;align-items:center;margin-top:2.4rem;padding-top:22px;border-top:1px solid var(--border);color:var(--muted);font-size:13px}
.footer p{margin:6px 0 0}.foot-right{display:flex;gap:18px;align-items:center;flex-wrap:wrap}.foot-right a{text-decoration:none;display:inline-flex;gap:6px;align-items:center}
.st-key-hero_cta [data-testid="stHorizontalBlock"],.st-key-cta_band [data-testid="stHorizontalBlock"]{flex-wrap:wrap!important;gap:.6rem}
.st-key-hero_cta [data-testid="stColumn"],.st-key-cta_band [data-testid="stColumn"]{flex:0 0 auto!important;width:auto!important;min-width:0!important}
.st-key-cta_band [data-testid="stHorizontalBlock"]{justify-content:center}
div[class*="st-key-sugg_"] button{border-radius:999px;font-size:13px;padding:.2rem .8rem;color:var(--muted)}

@keyframes fadeUp{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}
@keyframes shimmer{from{background-position:200% 0}to{background-position:-200% 0}}
@media (max-width:900px){.block-container,[data-testid="stMainBlockContainer"]{padding:.5rem 1rem 3rem}.st-key-navbar{margin:0 -1rem 1rem;padding:.5rem 1rem}}
@media (max-width:640px){
 .logo-word{display:none}
 .st-key-navbar button p{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
 .st-key-navbar button{padding:.4rem .55rem}
 .stat-grid.sm{grid-template-columns:1fr}.cta-band{padding:24px 16px}.page-h h1{font-size:23px}
}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
/* polish */
div[class*="st-key-app_"] button{justify-content:flex-start!important}
div[class*="st-key-app_"] button>div,div[class*="st-key-app_"] button>div>span,div[class*="st-key-app_"] button>div>span>span{width:100%;min-width:0;display:block;text-align:left}
div[class*="st-key-app_"] button [data-testid="stMarkdownContainer"]{text-align:left}
div[class*="st-key-app_"] button p{text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hero-note{margin-top:.9rem}
.st-key-hero_cta{margin-top:1.2rem}
.app-row{margin:0}
@media (max-width:640px){
 .st-key-navbar [data-testid="stColumn"]:nth-child(6){display:none!important}
 .st-key-navbar{padding-left:.6rem;padding-right:.6rem}
 .st-key-navbar [data-testid="stHorizontalBlock"]{gap:.15rem}
 .st-key-navbar button{padding:.35rem .45rem}
}
</style>
"""


def app_dot_css(apps):
    """One small rule per app so its sidebar button shows a status dot. apps: [(name, verdict)]."""
    color = {"PASS": "var(--good)", "PASS WITH WARNINGS": "var(--warn)", "FAIL": "var(--bad)"}
    rules = []
    for name, verdict in apps:
        key = re.sub(r"[^A-Za-z0-9_-]", "-", "app_" + name)
        c = color.get(verdict, "var(--border2)")
        rules.append('div[class~="st-key-%s"] button::before,div[class~="st-key-%s_on"] button::before{background:%s!important}' % (key, key, c))
    return "<style>%s</style>" % "".join(rules)