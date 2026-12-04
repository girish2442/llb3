#!/usr/bin/env python3
"""Student-friendly, mobile-first presentation layer for an HTML-only unit page (Giri's direction of 4 Dec 2026).

PRESENTATION ONLY. It adds a stylesheet, unit-to-unit navigation, a floating Sections/Top control, "revise this topic"
links after each topic, colour-coded mark tabs and labelled IRAC headings. It never changes or removes existing text,
answers, numbering, warnings or † markers. Every element it adds carries data-layout="1", so the original page text can
be recovered exactly (see --check). Running it twice is harmless (idempotent).

Usage: python3 apply_study_layout.py <unit page.html> <unit number 1-5> [--subject-index index.html] [--check <original.html>]"""
import sys, re, argparse, pathlib
from bs4 import BeautifulSoup as B

CSS = """
/* study-layout v1 (4 Dec 2026): presentation only */
:root{--ink:#1f2937;--navy:#173b63;--blue:#245b91;--m6:#0f766e;--m10:#1d4ed8;--m16:#7c3aed}
body{font-size:17px;line-height:1.7;-webkit-text-size-adjust:100%;text-size-adjust:100%}
main{max-width:980px}
.q h3{font-size:18px;line-height:1.45}
.ans p,.ans li,.sn .inner p,.sn .inner li{max-width:72ch}
.ans h4{font-size:17px;border-left:4px solid #cfe0f3;padding-left:8px;margin-top:18px}
.ans strong,.panel strong{color:#0f2f52}
.ans ul,.ans ol{padding-left:22px}.ans li{margin:3px 0}
.ans>.meta:first-child{background:#f1f5f9;border-radius:8px;padding:6px 10px}
/* mark tabs: one colour per answer length */
.tabs{display:flex;flex-wrap:wrap;gap:6px;border-bottom:3px solid #dbe3ed}
.tabs button{min-height:44px;min-width:92px;margin:0;font-size:15px;border-width:2px}
.tabs button[data-m="6"]{color:var(--m6)}.tabs button[data-m="10"]{color:var(--m10)}.tabs button[data-m="16"]{color:var(--m16)}
.tabs button[data-m="6"][aria-selected=true]{background:var(--m6);border-color:var(--m6);color:#fff}
.tabs button[data-m="10"][aria-selected=true]{background:var(--m10);border-color:var(--m10);color:#fff}
.tabs button[data-m="16"][aria-selected=true]{background:var(--m16);border-color:var(--m16);color:#fff}
.ans[data-m="6"]{border-left:4px solid var(--m6);padding-left:12px}.ans[data-m="10"]{border-left:4px solid var(--m10);padding-left:12px}.ans[data-m="16"]{border-left:4px solid var(--m16);padding-left:12px}
.tabs button .tl{display:block;font-size:11px;font-weight:normal;opacity:.85}
/* IRAC labels in problem answers */
.ans h4.irac{display:inline-block;border:0;border-radius:6px;padding:3px 10px;color:#fff;margin-top:16px}
.irac-f{background:#475569}.irac-i{background:#b45309}.irac-r{background:#1d4ed8}.irac-a{background:#047857}.irac-c{background:#7c3aed}
/* tables never widen the page */
.tablewrap{max-width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch}
table{font-size:15px}
/* touch-friendly controls */
summary{padding:8px 0;min-height:40px}
.chip{padding:6px 10px;margin:3px;min-width:44px;text-align:center}
.unitnav li{margin:4px 0}.unitnav a{display:inline-block;padding:6px 0}
.qnav a{display:inline-block;padding:8px 4px}
.toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:6px}
.toolbar label{display:flex;align-items:center;gap:6px}
.toolbar input,.toolbar select{min-height:44px;font-size:16px;margin:0}
.toolbar input{flex:1 1 220px}
/* unit-to-unit navigation and topic revision links (added) */
.unitswitch{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.unitswitch a{flex:1 1 140px;text-align:center;background:#fff;border:1px solid #cbd5e1;border-radius:10px;padding:10px 12px;text-decoration:none;font-weight:bold;min-height:44px}
.unitswitch a.cur{background:var(--navy);color:#fff;border-color:var(--navy)}
.topicrev{background:#ecfdf5;border:1px solid #a7f3d0;border-radius:10px;padding:10px 14px;margin:8px 0 22px;font-size:15px}
.topicrev a{display:inline-block;padding:6px 4px}
.fab{position:fixed;right:12px;bottom:14px;z-index:5;display:flex;flex-direction:column;gap:8px}
.fab a{display:flex;align-items:center;justify-content:center;min-width:52px;min-height:44px;padding:0 10px;border-radius:22px;background:var(--navy);color:#fff;text-decoration:none;font-weight:bold;font-size:14px;box-shadow:0 2px 8px rgba(0,0,0,.25)}
section.topic>h2{background:#eaf2fa;border-radius:8px;padding:8px 12px}
@media (max-width:640px){
 body{font-size:17px}
 header{padding:18px 14px}
 main{padding:0 10px;margin-top:14px}
 .panel,.card,.q,.notice{padding:12px;border-radius:10px}
 .q h3{font-size:17px}
 .unitnav ol,.toc{columns:1}
 table{font-size:14px}td,th{padding:6px}
 .toolbar{position:static}
 .toolbar label{flex:1 1 45%;font-size:15px}.toolbar select{flex:1;min-width:0}
 .fab{right:8px;bottom:10px;flex-direction:row;opacity:.92}.fab a{min-width:44px;font-size:13px}
 .tabs button{flex:1 1 0;min-width:0}
 .ans[data-m]{padding-left:9px}
 .ans p,.ans li{max-width:none}
}
@media print{.fab,.unitswitch,.topicrev{display:none!important}.ans[data-m]{border-left:0;padding-left:0}.ans h4.irac{color:#111;background:none;border:1px solid #999}
 body{font-size:12pt}.ans[hidden]::before{content:attr(data-m) "-mark answer";display:block;font-weight:bold;margin-top:10px}}
"""
TL = {"6": "short note", "10": "medium answer", "16": "long answer"}
IRAC = [(re.compile(r"^(facts|facts in brief)\b", re.I), "irac-f"), (re.compile(r"^(issue|issues)\b", re.I), "irac-i"),
        (re.compile(r"^(rule|rules|law|relevant law|legal provisions)\b", re.I), "irac-r"),
        (re.compile(r"^(application|analysis)\b", re.I), "irac-a"),
        (re.compile(r"^(conclusion|advice|conclusion / advice|answer)\b", re.I), "irac-c")]


def frag(html): return B(html, "html.parser")


def apply(path, n, check=None):
    p = pathlib.Path(path); s = B(p.read_text(encoding="utf-8"), "html.parser")
    for x in s.select('[data-layout="1"]'): x.decompose()          # idempotent: drop an earlier layer
    for x in s.select(".tabs button .tl"): x.decompose()
    for h in s.select("h4.irac"): h["class"] = [c for c in h.get("class", []) if c != "irac" and not c.startswith("irac-")] or None
    old = s.find("style", id="study-layout")
    if old: old.decompose()
    st = s.new_tag("style", id="study-layout"); st.string = CSS; s.head.append(st)
    main = s.find("main")
    names = {1: "Unit I", 2: "Unit II", 3: "Unit III", 4: "Unit IV", 5: "Unit V"}
    links = []
    links.append(f'<a href="unit-{n-1}.html">← {names[n-1]}</a>' if n > 1 else '<a href="index.html">← Subject index</a>')
    links.append(f'<a class="cur" href="#unit-top" aria-current="page">{names[n]} (this unit)</a>')
    links.append(f'<a href="unit-{n+1}.html">{names[n+1]} →</a>' if n < 5 else '<a href="index.html">Subject index →</a>')
    bar = '<nav class="unitswitch" data-layout="1" aria-label="Family Law I units">' + "".join(links) + "</nav>"
    crumbs = main.find("p", class_="crumbs")
    if crumbs: crumbs.insert_after(frag(bar))
    else: main.insert(0, frag(bar))
    main.append(frag(bar))
    nav = s.select_one(".unitnav")
    if nav and not nav.get("id"): nav["id"] = "unit-sections"
    navid = nav["id"] if nav else "unit-top"
    s.body.append(frag(f'<div class="fab" data-layout="1"><a href="#{navid}" aria-label="Unit sections">☰ Sections</a><a href="#unit-top" aria-label="Back to top">↑ Top</a></div>'))
    if not s.find(id="unit-top"): main.insert(0, frag('<span id="unit-top" data-layout="1"></span>'))
    # colour-coded tab labels
    for b in s.select(".tabs button"):
        m = b.get("data-m")
        if m in TL: b.append(frag(f'<span class="tl" data-layout="1">{TL[m]}</span>'))
    # IRAC headings in problem answers
    for q in s.select("article.q"):
        h3 = q.find("h3"); w = h3.get_text(" ", strip=True).lower() if h3 else ""
        if not (w.startswith("problem") or (q.get("data-cat") == "practice" and q.select(".ans h4") and any(re.match(r"(issue|facts)", h.get_text(strip=True), re.I) for h in q.select(".ans h4")))): continue
        for h in q.select(".ans h4"):
            t = h.get_text(" ", strip=True)
            for rx, c in IRAC:
                if rx.search(t): h["class"] = (h.get("class") or []) + ["irac", c]; break
    # "revise this topic" after each topic block of answers
    notes_ids = [x["id"] for x in s.select("#notes h3[id]")]
    for k, t in enumerate(s.select("section.topic")):
        ref = t.find("h2").get_text(" ", strip=True).split(" ")[0] if t.find("h2") else ""
        nlink = f'<a href="#{notes_ids[k]}">Topic {ref} notes</a> · ' if k < len(notes_ids) else ""
        t.append(frag(f'<div class="topicrev" data-layout="1"><b>Revise topic {ref}:</b> {nlink}<a href="#revision">Key principles and distinctions</a> · '
                      f'<a href="#checklist">Checklist</a> · <a href="#question-bank">All questions</a></div>'))
    out = str(s); p.write_text(out, encoding="utf-8")
    return out


def strip_layer(html):
    s = B(html, "html.parser")
    for x in s.select('[data-layout="1"], style#study-layout'): x.decompose()
    for h in s.select("h4.irac"): h["class"] = [c for c in h["class"] if c != "irac" and not c.startswith("irac-")]
    m = s.find("main")
    return re.sub(r"\s+", " ", m.get_text(" ")), s.get_text().count("†"), len(s.select("mark.nv")), len(s.select(".ans")), len(s.select("article.q"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("page"); ap.add_argument("unit", type=int); ap.add_argument("--check")
    a = ap.parse_args()
    orig = pathlib.Path(a.check).read_text(encoding="utf-8") if a.check else None
    out = apply(a.page, a.unit)
    if orig is not None:
        o, n = strip_layer(orig), strip_layer(out)
        same = o == n
        print({"page": a.page, "content_identical_after_removing_layer": same, "daggers": o[1], "notverified": o[2], "answers": o[3], "questions": o[4]})
        if not same:
            import difflib
            for l in list(difflib.unified_diff(o[0].split(". "), n[0].split(". "), lineterm="", n=0))[:20]: print(l)
            sys.exit(1)
