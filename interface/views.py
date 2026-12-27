"""TITAN pages that are not the workspace: Home (landing) and Dashboard.

Pure presentation plus read-only data loading. The workspace (chat, build, repair) stays in app.py.
Callbacks (go, open_app, ...) are passed in, so this file never touches TITAN's logic.
"""
import json
import time
from pathlib import Path

import streamlit as st

import ui


def load_apps(apps_dir: Path):
    """Read-only summary of every built app. Newest first."""
    out = []
    for html_file in apps_dir.glob("*/app.html"):
        d = html_file.parent
        try:
            idea = json.loads((d / "spec.json").read_text(encoding="utf-8")).get("idea", "")
        except Exception:
            idea = ""
        rep = None
        try:
            rep = json.loads((d / "report.json").read_text(encoding="utf-8"))
        except Exception:
            pass
        out.append(dict(name=d.name, idea=(idea or d.name.replace("-", " ")), mtime=html_file.stat().st_mtime, report=rep,
                        verdict=rep.get("verdict") if rep else None))
    return sorted(out, key=lambda a: a["mtime"], reverse=True)


def ago(ts):
    s = max(0, time.time() - ts)
    for limit, unit, div in ((60, "just now", None), (3600, "min", 60), (86400, "h", 3600), (86400 * 30, "d", 86400)):
        if s < limit:
            return unit if div is None else "%d %s ago" % (s // div, unit)
    return time.strftime("%d %b %Y", time.localtime(ts))


# ---------------------------------------------------------------- Home

def home_view(apps, go, start_new, repo_url):
    left, right = st.columns([1.05, 1], gap="large", vertical_alignment="center")
    with left:
        st.markdown(
            '<div class="hero"><span class="hero-eyebrow">%s Idea, app, tests, report</span>'
            '<h1>Type an idea.<br><span class="grad">Get a tested, working app.</span></h1>'
            "<p>TITAN turns a plain-English idea into a small web app, writes its own tests, runs them in a real browser "
            "and fixes what breaks. You get a clear report at the end.</p></div>" % ui.icon("sparkle", 14),
            unsafe_allow_html=True)
        with st.container(key="hero_cta"):
            c1, c2 = st.columns(2)
            c1.button("Start building", type="primary", icon=":material/arrow_forward:", on_click=start_new, key="hero_start")
            c2.button("View dashboard", icon=":material/dashboard:", on_click=go, args=("dashboard",), key="hero_dash")
        note = "No code needed. Runs on your laptop with a free Gemini key."
        if apps:
            note = "%d app%s built so far. %s" % (len(apps), "" if len(apps) == 1 else "s", note)
        st.markdown('<div class="hero-note">%s</div>' % ui.esc(note), unsafe_allow_html=True)
    with right:
        st.markdown(ui.terminal_html(), unsafe_allow_html=True)

    st.markdown(ui.section_head("How it works", "From a sentence to a tested app in five steps",
                                "Every step is visible while it runs, so you always know what TITAN is doing."), unsafe_allow_html=True)
    st.markdown(ui.pipeline_html(), unsafe_allow_html=True)

    st.markdown(ui.section_head("Why TITAN", "Built to be checked, not just generated",
                                "Generating code is easy. Knowing it works is the hard part."), unsafe_allow_html=True)
    st.markdown(ui.features_html(), unsafe_allow_html=True)

    st.markdown('<div class="cta-band"><h2>Build your first app in a minute</h2>'
                "<p>Describe it, answer three questions, and watch it get built and tested.</p></div>", unsafe_allow_html=True)
    with st.container(key="cta_band"):
        c1, c2 = st.columns(2)
        c1.button("Start building", type="primary", icon=":material/arrow_forward:", on_click=start_new, key="cta_start")
        c2.button("Open the dashboard", icon=":material/dashboard:", on_click=go, args=("dashboard",), key="cta_dash")
    st.markdown(ui.footer_html(repo_url), unsafe_allow_html=True)


# ---------------------------------------------------------------- Dashboard

def dashboard_view(apps, open_app, start_new, run_all_reports):
    st.markdown('<div class="page-h"><div><h1>Dashboard</h1><p>Every app TITAN has built, and how healthy it is.</p></div></div>',
                unsafe_allow_html=True)
    if not apps:
        st.markdown(ui.empty_state("inbox", "No apps yet", "Build your first app and it will show up here with its test results."),
                    unsafe_allow_html=True)
        st.button("Build your first app", type="primary", icon=":material/add:", on_click=start_new, key="dash_first")
        return

    reps = [a["report"] for a in apps if a["report"]]
    passing = sum(a["verdict"] in ("PASS", "PASS WITH WARNINGS") for a in apps)
    failing = sum(a["verdict"] == "FAIL" for a in apps)
    untested = sum(a["verdict"] is None for a in apps)
    tp = sum(r["summary"]["tests_passed"] for r in reps)
    tt = sum(r["summary"]["tests_total"] for r in reps)
    warns = sum(r["summary"]["warnings"] for r in reps)

    top_l, top_r = st.columns([3, 1], vertical_alignment="center")
    with top_r:
        if st.button("Run all reports", icon=":material/play_arrow:", key="dash_run_all", help="Tests every app and writes its report. Takes a few seconds per app."):
            with st.spinner("Testing %d app%s..." % (len(apps), "" if len(apps) == 1 else "s")):
                ok, err = run_all_reports()
            if ok:
                st.rerun()
            st.markdown(ui.notice("error", "Could not run the reports", err), unsafe_allow_html=True)
    if untested:
        top_l.markdown(ui.notice("info", "%d app%s not tested yet" % (untested, "" if untested == 1 else "s"),
                                 "Press Run all reports to see their health here."), unsafe_allow_html=True)

    st.markdown('<div class="stat-grid">%s%s%s%s%s</div>' % (
        ui.stat_card("Apps built", len(apps), "in apps/", "layers"),
        ui.stat_card("Passing", passing, "tests green", "check", "good" if passing else ""),
        ui.stat_card("Failing", failing, "need attention", "x", "bad" if failing else ""),
        ui.stat_card("Tests passed", "%d / %d" % (tp, tt) if tt else "none yet", "across tested apps", "flask"),
        ui.stat_card("Warnings", warns, "worth a look", "alert", "warn" if warns else "")), unsafe_allow_html=True)

    c1, c2 = st.columns([1, 1.3], gap="medium")
    with c1:
        st.markdown('<div class="panel"><div class="panel-t">Health overview</div>%s</div>' % ui.donut([
            ("Passing", sum(a["verdict"] == "PASS" for a in apps), "#34D399"),
            ("With warnings", sum(a["verdict"] == "PASS WITH WARNINGS" for a in apps), "#FBBF24"),
            ("Failing", failing, "#F87171"),
            ("Not tested", untested, "#343C52")]), unsafe_allow_html=True)
    with c2:
        rows = [(a["name"], a["report"]["summary"]["tests_passed"], a["report"]["summary"]["tests_total"]) for a in apps if a["report"]][:8]
        body = ui.bars(rows) if rows else ui.empty_state("flask", "No test results yet", "Run the reports to see tests per app.")
        st.markdown('<div class="panel"><div class="panel-t">Tests per app</div>%s</div>' % body, unsafe_allow_html=True)

    st.markdown('<div class="sec-head" style="margin:1.8rem 0 .8rem"><h2 style="font-size:1.2rem;margin:0">All apps</h2></div>', unsafe_allow_html=True)
    for a in apps:
        s = a["report"]["summary"] if a["report"] else None
        meta = ('<span><b>%d/%d</b> tests</span><span><b>%d</b> warnings</span>' % (s["tests_passed"], s["tests_total"], s["warnings"])) if s else ""
        row, btn = st.columns([6, 1], vertical_alignment="center")
        row.markdown('<div class="app-row"><div class="app-main"><div class="app-name">%s</div><div class="app-idea">%s</div></div>'
                     '<div class="app-meta">%s%s<span>%s %s</span></div></div>'
                     % (ui.esc(a["name"]), ui.esc(a["idea"]), ui.verdict_badge(a["verdict"]), meta, ui.icon("clock", 14), ago(a["mtime"])),
                     unsafe_allow_html=True)
        btn.button("Open", icon=":material/arrow_forward:", on_click=open_app, args=(a["name"],), key="open_" + a["name"])