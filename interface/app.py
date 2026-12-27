"""TITAN interface (redesigned): Home, Build workspace and Dashboard in one Streamlit app.

Files in interface/:   app.py (this controller + all TITAN logic),  ui.py (design system),  views.py (Home, Dashboard)
Also needed:           .streamlit/config.toml in the TITAN root (dark theme).
Run from the TITAN root with the venv active:   streamlit run interface/app.py

The chat flow, build / break / check / fix / restore and the report all call the same titan.py and
report.py as before. Only presentation and navigation changed.
"""
import base64
import html as htmllib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT, ROOT / "generator", Path(__file__).resolve().parent):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import titan  # noqa: E402
import ui  # noqa: E402
import views  # noqa: E402
from llm import ask  # noqa: E402

REPO_URL = "https://github.com/dyvx06/TITAN"

APPS = ROOT / "apps"
LABELS = ["What the user enters", "What the app shows", "Special rule"]

QUESTION_PROMPT = """You are TITAN's interviewer. A user wants a small single-page web app.
Idea: {idea}
Write exactly 3 short questions that make the idea concrete:
1. what the user types or selects
2. what result the app shows
3. one rule or edge case (for example what happens with invalid input)
For each question give one concrete example answer.
Reply with ONLY JSON, no markdown:
{{"questions": [{{"question": "...", "example": "..."}}, {{"question": "...", "example": "..."}}, {{"question": "...", "example": "..."}}]}}"""

FALLBACK_QUESTIONS = [
    {"question": "What should the user type or select?",
     "example": "classes attended and total classes"},
    {"question": "What should the app show as the result?",
     "example": "the attendance percentage, like 75%"},
    {"question": "Is there a rule for wrong or empty input?",
     "example": "total classes must be more than 0, otherwise show an error message"},
]

# ---------------------------------------------------------------- vague answers

VAGUE_WORDS = {"idk", "dunno", "anything", "something", "whatever", "maybe", "stuff", "things", "normal",
               "simple", "basic", "any", "some", "nothing", "na", "ok", "okay", "yes", "no", "nice", "good",
               "default", "sure", "random", "etc", "whatever"}
STOP_WORDS = {"a", "an", "the", "to", "of", "it", "is", "and", "or", "for", "in", "on", "i", "my", "me", "we",
              "be", "as", "that", "this", "just", "like", "so"}
VAGUE_PHRASES = ("not sure", "don't know", "dont know", "no idea", "up to you", "you decide", "anything is fine",
                 "whatever you", "any thing", "as you like")


def is_vague(text: str) -> bool:
    t = text.strip().lower()
    if not t:
        return True
    if any(ph in t for ph in VAGUE_PHRASES):
        return True
    words = re.findall(r"[\w']+", t)
    content = [w for w in words if w not in VAGUE_WORDS and w not in STOP_WORDS]
    has_vague = any(w in VAGUE_WORDS for w in words)
    return len(content) == 0 or (has_vague and len(content) <= 1)


# ---------------------------------------------------------------- state

S = st.session_state
DEFAULTS = dict(messages=[], stage="idea", idea="", questions=[], answers=[], pushes=0, spec="",
                app=None, log=[], health=None, action=None, running=False, bug_kind="logic",
                view="home", pending=None, report=None)


def init_state():
    for k, v in DEFAULTS.items():
        if k not in S:
            S[k] = list(v) if isinstance(v, list) else v
    if not S.messages:
        bot("Hi, I'm TITAN. Tell me an app idea in one sentence, for example: **attendance calculator**.")


def bot(text):
    S.messages.append({"role": "assistant", "text": text})


def me(text):
    S.messages.append({"role": "user", "text": text})


def reset():
    for k, v in DEFAULTS.items():
        S[k] = list(v) if isinstance(v, list) else v
    S.view = "build"
    bot("Hi, I'm TITAN. Tell me an app idea in one sentence, for example: **attendance calculator**.")


# ---------------------------------------------------------------- chat flow

def make_questions(idea):
    try:
        reply = ask(QUESTION_PROMPT.format(idea=idea), role="generator")
        data = json.loads(reply[reply.index("{"): reply.rindex("}") + 1])["questions"]
        qs = [{"question": str(q["question"]), "example": str(q["example"])} for q in data][:3]
        if len(qs) == 3:
            return qs
    except Exception:  # Gemini busy or reply not JSON: use the built-in questions
        pass
    return FALLBACK_QUESTIONS


def ask_current():
    q = S.questions[len(S.answers)]
    bot("**Question %d of %d.** %s\n\n*For example: %s*" % (len(S.answers) + 1, len(S.questions), q["question"], q["example"]))


def take_answer(text):
    """Called with a typed answer or a clicked example."""
    q = S.questions[len(S.answers)]
    me(text)
    if is_vague(text):
        S.pushes += 1
        bot("That's still broad. I need something concrete I can build from, for example: *%s*" % q["example"])
        return
    S.answers.append(text.strip())
    S.pushes = 0
    if len(S.answers) < len(S.questions):
        ask_current()
    else:
        S.stage = "confirm"
        lines = ["Here's what I understood:", "", "**App:** %s" % S.idea]
        for label, ans in zip(LABELS, S.answers):
            lines.append("- **%s:** %s" % (label, ans))
        lines += ["", "Shall I build it?"]
        bot("\n".join(lines))
        S.spec = "%s: %s" % (S.idea, "; ".join(S.answers))


def use_example():
    take_answer(S.questions[len(S.answers)]["example"])


def start_idea(text):
    S.idea = re.sub(r"[.!?\s]+$", "", text.strip())
    me(text)
    with st.spinner("Thinking of the right questions..."):
        S.questions = make_questions(S.idea)
    S.answers, S.pushes, S.stage = [], 0, "clarify"
    bot("Nice. I have 3 quick questions so I build the right thing.")
    ask_current()


def handle_message(text):
    if S.stage == "idea":
        start_idea(text)
    elif S.stage == "clarify":
        take_answer(text)
    elif S.stage == "confirm":
        me(text)
        bot("Press **Build it** to start, or **Start over** to change the idea.")
    elif S.stage == "ready":
        reset()
        start_idea(text)


def request(action):
    S.action = action


# ---------------------------------------------------------------- actions

def app_dir():
    return APPS / S.app if S.app else None


def rename_to_idea(d):
    """titan.build names the folder after the long spec. Give it the short idea name."""
    target = APPS / titan.slugify(S.idea)
    n = 2
    while target.exists() and target != d:
        target = APPS / ("%s-%d" % (titan.slugify(S.idea), n))
        n += 1
    if target != d:
        shutil.move(str(d), str(target))
    return target


def run_action():
    act, S.action = S.action, None
    S.running = True
    S.log = []
    d = app_dir()

    def say(msg):
        S.log.append(str(msg))
        render_progress()

    try:
        if act == "build":
            S.stage = "building"
            started = time.time()
            built = titan.build(S.spec, say=say)
            good = built / "app.good.html"
            if good.exists() and good.stat().st_mtime >= started - 1:
                final = rename_to_idea(built)
                S.app, S.health, S.stage = final.name, "pass", "ready"
                bot("Your app is ready and its checks pass. Use the **App** tab to try it and the **Report** tab for the full test report. "
                    "Use the sidebar to break it on purpose and watch me fix it.")
            else:
                S.stage = "confirm"
                bot("I built the page but it did not pass its checks, even after repair. The progress panel shows what went wrong. "
                    "Press **Build it** to try again.")
        elif act == "break":
            titan.break_app(d, S.bug_kind, say=say)
            S.health = "pass" if any("still PASS" in l for l in S.log) else "fail"
            if not any("planted" in l for l in S.log):
                S.health = None
            bot("I planted a **%s** bug. Press **Run check** to see me detect it, then **Fix it**." % S.bug_kind)
        elif act == "check":
            say("TEST: running checks...")
            ok, out = titan.run_tests(d)
            S.health = "pass" if ok else "fail"
            if ok:
                say("PASSED: all checks green.")
            else:
                say("FAILED: the app has a problem.")
                say("DETECT: " + titan.short_failure(out))
        elif act == "fix":
            S.health = "pass" if titan.repair(d, say=say) else "fail"
            bot("Repair finished: the app now **%s** its checks." % ("passes" if S.health == "pass" else "still fails"))
        elif act == "restore":
            shutil.copy(d / "app.good.html", d / "app.html")
            say("READY: restored the last working version.")
            ok, _ = titan.run_tests(d)
            S.health = "pass" if ok else "fail"
    except Exception as e:  # Gemini down, missing file...
        say("GAVE UP: %s" % str(e).splitlines()[0][:200])
        if act == "build":
            S.stage = "confirm"
        bot("Something went wrong: `%s`. If it says the models are busy, wait a minute and try again." % str(e).splitlines()[0][:200])
    S.running = False
    st.rerun()


def render_progress():
    chips_ph.markdown(ui.chips_html(S.log, S.stage, S.running), unsafe_allow_html=True)
    log_ph.markdown(ui.log_html(S.log, S.running), unsafe_allow_html=True)


def show_html(page_html, height=480):
    """Show a generated app in an isolated frame. The page is passed as a data: URL, so the
    browser gives it its own origin and it cannot reach the TITAN interface around it."""
    if hasattr(st, "iframe"):
        st.iframe("data:text/html;base64," + base64.b64encode(page_html.encode("utf-8")).decode("ascii"), height=height)
    else:  # older Streamlit
        components.html(page_html, height=height, scrolling=True)


def make_report(d):
    r = subprocess.run([sys.executable, str(ROOT / "report.py"), d.name], capture_output=True, text=True, cwd=ROOT)
    path = d / "report.json"
    if not path.exists():
        raise RuntimeError((r.stderr or r.stdout or "report.py produced nothing")[-400:])
    return json.loads(path.read_text(encoding="utf-8"))



def run_all_reports():
    """Dashboard button: test every app. Returns (ok, error text)."""
    r = subprocess.run([sys.executable, str(ROOT / "report.py"), "--all"], capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0 and not list(APPS.glob("*/report.json")):
        return False, (r.stderr or r.stdout or "report.py produced nothing")[-300:]
    return True, ""


# ---------------------------------------------------------------- navigation

def go(view):
    S.view = view


def start_build():
    S.view = "build"


def new_app():
    reset()


def open_app(name):
    S.app, S.stage, S.health, S.log, S.report, S.view = name, "ready", None, [], None, "build"
    bot("Opened **%s**. Use the demo controls in the sidebar to break it, check it or fix it." % name)


def suggest(text):
    S.pending = text


SUGGESTIONS = ["Attendance calculator", "Tip splitter", "BMI calculator", "Loan EMI calculator"]


def nav_key(view):
    return "nav_%s%s" % (view, "_on" if S.view == view else "")


def safe_key(name, on):
    return re.sub(r"[^A-Za-z0-9_-]", "-", "app_" + name) + ("_on" if on else "")


# ---------------------------------------------------------------- page

st.set_page_config(page_title="TITAN · Idea to tested app", page_icon=":material/bolt:", layout="wide",
                   initial_sidebar_state="expanded")
st.markdown(ui.CSS, unsafe_allow_html=True)
init_state()
apps = views.load_apps(APPS)
st.markdown(ui.app_dot_css([(a["name"], a["verdict"]) for a in apps]), unsafe_allow_html=True)
if S.view == "home":  # the landing page has no sidebar
    st.markdown('<style>[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],[data-testid="stExpandSidebarButton"]{display:none!important}</style>',
                unsafe_allow_html=True)

busy = S.running or S.action is not None or S.stage == "building"

# ---- navbar
with st.container(key="navbar"):
    c = st.columns([1.3, 1, 1, 1.3, 3, 1.2, 1.2], vertical_alignment="center")
    c[0].markdown(ui.logo_html(30, "nav"), unsafe_allow_html=True)
    for col, (view, label, ic) in zip(c[1:4], (("home", "Home", ":material/home:"), ("build", "Build", ":material/bolt:"),
                                               ("dashboard", "Dashboard", ":material/dashboard:"))):
        col.button(label, icon=ic, key=nav_key(view), on_click=go, args=(view,), use_container_width=True,
                   help=None, disabled=False)
    c[5].link_button("GitHub", REPO_URL, icon=":material/code:", use_container_width=True)
    c[6].button("New app", icon=":material/add:", type="primary", on_click=new_app, key="new_app", disabled=busy, use_container_width=True)

# ---- sidebar (workspace + dashboard only)
with st.sidebar:
    st.markdown('<div class="side-h">Recent apps</div>', unsafe_allow_html=True)
    if apps:
        for a in apps[:12]:
            st.button(a["name"], key=safe_key(a["name"], a["name"] == S.app), on_click=open_app, args=(a["name"],),
                      disabled=busy, use_container_width=True)
        if len(apps) > 12:
            st.caption("+%d more in the dashboard" % (len(apps) - 12))
    else:
        st.markdown('<p class="muted" style="font-size:13px">No apps yet. Your first build shows up here.</p>', unsafe_allow_html=True)
    st.button("All apps", icon=":material/dashboard:", on_click=go, args=("dashboard",), key="side_all", use_container_width=True)
    if S.view == "build" and S.app:
        st.divider()
        st.markdown('<div class="side-h">Demo controls</div>', unsafe_allow_html=True)
        st.selectbox("Bug type", ["logic", "js", "ui"], key="bug_kind",
                     help="logic: wrong result. js: a JavaScript error. ui: a button the script cannot find.")
        st.button("1. Break it", on_click=request, args=("break",), disabled=busy, key="b_break", icon=":material/bug_report:", use_container_width=True)
        st.button("2. Run check", on_click=request, args=("check",), disabled=busy, key="b_check", icon=":material/fact_check:", use_container_width=True)
        st.button("3. Fix it", on_click=request, args=("fix",), type="primary", disabled=busy, key="b_fix", icon=":material/build:", use_container_width=True)
        st.button("Restore working version", on_click=request, args=("restore",), disabled=busy, key="b_restore", icon=":material/restore:", use_container_width=True)
    st.divider()
    st.markdown('<div class="sys"><span class="dot"></span>Local mode &middot; apps/ folder</div>', unsafe_allow_html=True)

# ---- pages
if S.view == "home":
    views.home_view(apps, go, start_build, REPO_URL)

elif S.view == "dashboard":
    views.dashboard_view(apps, open_app, start_build, run_all_reports)

else:
    prompt = st.chat_input("Describe your app idea or answer here...", disabled=busy)
    if S.pending and not busy:
        prompt, S.pending = S.pending, None
    if prompt:
        handle_message(prompt)

    head_l, head_r = st.columns([3, 2], vertical_alignment="center")
    head_l.markdown('<div class="page-h"><div><h1>Build</h1><p>Type an idea. Get a working, tested app.</p></div></div>', unsafe_allow_html=True)
    if S.app:
        head_r.markdown('<div style="text-align:right"><span class="muted">%s&nbsp;&nbsp;</span>%s</div>' % (ui.esc(S.app), ui.health_badge(S.health)),
                        unsafe_allow_html=True)

    left, right = st.columns([3, 2], gap="large")
    with left:
        box = st.container(height=520, border=True, key="chatbox")
        with box:
            for m in S.messages:
                with st.chat_message(m["role"], avatar=":material/bolt:" if m["role"] == "assistant" else ":material/person:"):
                    st.markdown(m["text"])
            if S.stage == "idea" and len(S.messages) <= 1 and not busy:
                st.caption("Not sure where to start? Try one:")
                sc = st.columns(2)
                for i, text in enumerate(SUGGESTIONS):
                    sc[i % 2].button(text, key="sugg_%d" % i, on_click=suggest, args=(text,), use_container_width=True)
            if S.stage == "clarify" and S.pushes >= 2:
                st.button("Use the example for me", on_click=use_example, key="use_example", type="primary")
            if S.stage == "confirm" and S.action is None:
                b1, b2, _ = st.columns([1, 1, 2])
                b1.button("Build it", type="primary", on_click=request, args=("build",), key="build_it", icon=":material/bolt:")
                b2.button("Start over", on_click=reset, key="start_over")

    with right:
        tab_progress, tab_app, tab_report = st.tabs(["Progress", "App", "Report"])
        with tab_progress:
            chips_ph = st.empty()
            log_ph = st.empty()
            render_progress()
        with tab_app:
            d = app_dir()
            if d and (d / "app.html").exists():
                st.markdown('<div class="frame-bar"><i></i><i></i><i></i><span>apps/%s/app.html</span></div>' % ui.esc(d.name), unsafe_allow_html=True)
                show_html((d / "app.html").read_text(encoding="utf-8"), height=480)
                st.download_button("Download app (HTML)", (d / "app.html").read_bytes(), file_name="%s.html" % d.name,
                                   mime="text/html", icon=":material/download:")
            else:
                st.markdown(ui.empty_state("layers", "No app yet", "Your app appears here as soon as it is built."), unsafe_allow_html=True)
        with tab_report:
            d = app_dir()
            if d and (d / "app.html").exists():
                if st.button("Run test report", key="run_report", icon=":material/play_arrow:", type="primary"):
                    with st.spinner("Testing the app..."):
                        try:
                            S.report = make_report(d)
                        except Exception as e:
                            st.markdown(ui.notice("error", "Could not run the report", str(e)), unsafe_allow_html=True)
                rep = S.get("report")
                if rep and rep.get("app") == d.name:
                    st.markdown(ui.report_html(rep), unsafe_allow_html=True)
                    html_path = APPS / rep["app"] / "report.html"
                    if html_path.exists():
                        st.download_button("Download full report (HTML)", html_path.read_bytes(), file_name="%s-report.html" % rep["app"],
                                           mime="text/html", icon=":material/download:")
                elif not (d / "report.json").exists():
                    st.markdown(ui.empty_state("flask", "No report yet", "Press Run test report to test the app and see the results."),
                                unsafe_allow_html=True)
            else:
                st.markdown(ui.empty_state("flask", "No report yet", "Build or open an app to see its report."), unsafe_allow_html=True)

    if S.action:
        run_action()