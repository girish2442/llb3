#!/usr/bin/env python3
"""Build the Family Law I website pages from the approved study-system files.

Reads (never writes):
  KSLU_Study_System/data/semesters/1/S1-FAMILY.json            master data (questions, answers, notes)
  KSLU_Study_System/study/family-law-1/unit-2/S1-FAMILY-U2-Study-Roadmap-and-Revision-Sheet.md
  KSLU_Semester_1/...                                         the live website (for pages that get small status edits)

Writes only to:
  KSLU_Study_System/website_integration/overlay/KSLU_Semester_1/...

The overlay mirrors the published folder: every file in it is either a NEW page or a
REPLACEMENT for the file at the same path in KSLU_Semester_1. Answer text is rendered
exactly as stored in the JSON; only presentation is added (headings, badges, tabs, and
highlighting of the dagger and "NOT VERIFIED").

Usage (from the repository root):  pip install markdown beautifulsoup4
                                    python3 KSLU_Study_System/website_integration/build_family_law_pages.py
"""
import html
import json
import re
import shutil
from pathlib import Path

import markdown
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "KSLU_Semester_1"
SS = ROOT / "KSLU_Study_System"
MASTER = SS / "data/semesters/1/S1-FAMILY.json"
ROADMAP = SS / "study/family-law-1/unit-2/S1-FAMILY-U2-Study-Roadmap-and-Revision-Sheet.md"
OUT = SS / "website_integration/overlay/KSLU_Semester_1"
FL = "04_Family_Law_I"

# Status facts recorded in the project but not (yet) in the JSON metadata.
# The JSON is left unchanged; see website_integration/README.md, "Differences found".
U1_STATUS = "Complete · conditionally ready (final quality report, 1 Dec 2026)"
U2_STATUS = "Answer set v1.2 approved for study by Giri, 2 Dec 2026 (question bank v2.2 approved the same day)"

CATEGORY = {
    "verified": "Verified PYQ",
    "repeated-sighted": "Repeated (sighted)",
    "externally-sighted": "Externally sighted",
    "source-claimed": "Source-claimed",
    "expected": "Important expected",
    "practice": "Practice",
}
REVIEW = {"checked": "Checked", "partly-checked": "Partly checked †", "pending": "Pending †"}
AUTH_STATUS = {
    "checked": "Checked", "text-checked": "Text checked", "partly-checked": "Partly checked †",
    "pending": "Pending †", "textbook": "Textbook only †", "external": "External source †",
}

CSS = """*{box-sizing:border-box}body{margin:0;background:#f4f7fb;color:#1f2937;font:16px/1.6 Arial,sans-serif}
header{background:#173b63;color:#fff;padding:24px 18px}header h1{margin:0;font-size:clamp(22px,3.4vw,32px)}header p{margin:6px 0 0;color:#dce8f7}
main{max-width:1050px;margin:22px auto;padding:0 16px}a{color:#1d4ed8}
.crumbs{margin:0 0 12px}.panel,.card{background:#fff;border:1px solid #dbe3ed;border-radius:12px;padding:16px 18px;margin:12px 0}
.notice{background:#fff8e7;border:1px solid #ecd69b;border-left:5px solid #c58b16;border-radius:10px;padding:12px 16px;margin:12px 0}
.notice ul{margin:6px 0;padding-left:20px}.ok{background:#ecfdf5;border-color:#a7f3d0;border-left-color:#059669}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px}
h2{color:#173b63;font-size:20px;margin:6px 0 8px}h3{color:#173b63;font-size:17px}
.status{font-weight:bold;color:#92400e;background:#fff8e7;padding:6px 9px;border-radius:7px;font-size:13px;display:inline-block}
.status.done{color:#065f46;background:#ecfdf5}.status.none{color:#7f1d1d;background:#fef2f2}
.btn{display:inline-block;color:#174a7b;background:#eaf2fa;padding:7px 10px;border-radius:8px;text-decoration:none;font-weight:bold;margin:4px 6px 0 0}
table{border-collapse:collapse;width:100%;font-size:14px;margin:8px 0}td,th{border:1px solid #dbe3ed;padding:7px 8px;vertical-align:top;text-align:left}th{background:#eaf2fa}
.tablewrap{overflow-x:auto}
.badge{display:inline-block;font-size:12px;font-weight:bold;border-radius:999px;padding:2px 9px;margin:2px 4px 2px 0;background:#eef2f7;color:#334155}
.b-cat{background:#e0ecff;color:#1e3a8a}.b-rev-checked{background:#dcfce7;color:#14532d}.b-rev-partly-checked{background:#fef3c7;color:#78350f}.b-rev-pending{background:#fee2e2;color:#7f1d1d}
.q{background:#fff;border:1px solid #dbe3ed;border-radius:12px;padding:14px 18px;margin:14px 0}
.q h3{margin:2px 0 6px;font-size:17px}.qid{color:#64748b;font-size:13px;font-weight:bold;letter-spacing:.03em}
.tabs{margin:10px 0 0;border-bottom:2px solid #dbe3ed}.tabs button{border:1px solid #dbe3ed;border-bottom:0;background:#f1f5f9;color:#173b63;padding:7px 12px;border-radius:8px 8px 0 0;margin-right:4px;cursor:pointer;font-weight:bold;font-size:14px}
.tabs button[aria-selected=true]{background:#245b91;color:#fff;border-color:#245b91}
.ans{padding:6px 2px}.ans[hidden]{display:none}.ans h4{color:#245b91;margin:14px 0 4px;font-size:16px}.meta{color:#64748b;font-size:13px}
details{margin:8px 0}summary{cursor:pointer;color:#245b91;font-weight:bold;font-size:14px}details .inner{font-size:14px;color:#374151}
.dag{color:#b45309;font-weight:bold}mark.nv{background:#fee2e2;color:#7f1d1d;font-weight:bold;padding:0 3px;border-radius:3px}
.toolbar{position:sticky;top:0;z-index:2;background:#f4f7fb;padding:8px 0;border-bottom:1px solid #dbe3ed}
.toolbar input,.toolbar select{padding:8px;border:1px solid #cbd5e1;border-radius:8px;font-size:15px;margin:3px 6px 3px 0}
.toc{columns:2 300px;font-size:14px}.toc li{break-inside:avoid}.muted{color:#64748b;font-size:14px}
footer{text-align:center;padding:24px;color:#64748b;font-size:14px}
@media print{header{background:#fff;color:#111}header p{color:#333}.toolbar,.tabs,.btn,.crumbs{display:none!important}.ans[hidden]{display:block!important}.q,.panel{break-inside:avoid-page}}"""

TAB_JS = """<script>
document.querySelectorAll('.q').forEach(function(q){var bs=q.querySelectorAll('.tabs button');bs.forEach(function(b){b.addEventListener('click',function(){show(q,b.dataset.m)})})});
function show(q,m){q.querySelectorAll('.tabs button').forEach(function(b){b.setAttribute('aria-selected',b.dataset.m===m)});q.querySelectorAll('.ans').forEach(function(a){a.hidden=a.dataset.m!==m})}
var fm=document.getElementById('fm'),fc=document.getElementById('fc'),ft=document.getElementById('ft'),cnt=document.getElementById('cnt');
function filt(){var m=fm.value,c=fc.value,t=ft.value.trim().toLowerCase(),n=0;document.querySelectorAll('.q').forEach(function(q){var ok=(!m||q.dataset.marks.split(' ').indexOf(m)>=0)&&(!c||q.dataset.cat===c)&&(t.length<2||q.textContent.toLowerCase().indexOf(t)>=0);q.style.display=ok?'':'none';if(ok){n++;if(m)show(q,m)}});document.querySelectorAll('.topic').forEach(function(s){s.style.display=s.querySelector('.q:not([style*="none"])')?'':'none'});cnt.textContent=n+' question(s) shown'}
[fm,fc].forEach(function(e){e.addEventListener('change',filt)});ft.addEventListener('input',filt);
</script>"""


def esc(s):
    return html.escape(str(s), quote=True)


def mark_flags(h):
    """Make dagger flags and NOT VERIFIED warnings stand out (text unchanged)."""
    h = h.replace("†", '<span class="dag" title="Pending verification, partly checked or textbook-only">†</span>')
    return re.sub(r"NOT VERIFIED", '<mark class="nv">NOT VERIFIED</mark>', h)


def md(text, shift=0):
    """Render Markdown. Only whitespace is adjusted (blank line before lists/tables,
    2-space nested lists to 4 spaces) so python-markdown parses the source as intended."""
    lines, out = text.split("\n"), []
    is_list = lambda s: bool(re.match(r"\s*([-*+]|\d+\.)\s", s))
    for i, line in enumerate(lines):
        m = re.match(r"^( +)([-*+]|\d+\.)\s", line)
        if m and len(m.group(1)) < 4:
            line = " " * (len(m.group(1)) * 2) + line.lstrip(" ")
        prev = out[-1] if out else ""
        if prev.strip() and not is_list(prev) and not prev.lstrip().startswith("|") and (
            is_list(line) or (line.startswith("|") and not prev.startswith("|"))
        ):
            out.append("")
        out.append(line)
    h = markdown.markdown("\n".join(out), extensions=["tables", "sane_lists"])
    h = h.replace("<table>", '<div class="tablewrap"><table>').replace("</table>", "</table></div>")
    if shift:
        h = re.sub(r"<(/?)h([1-5])", lambda m: "<%sh%d" % (m.group(1), int(m.group(2)) + shift), h)
    return mark_flags(h)


def page(title, h1, sub, body, crumbs, extra=""):
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{esc(title)}</title><style>{CSS}</style></head><body>"
        f"<header><h1>{esc(h1)}</h1><p>{sub}</p></header><main>"
        f'<p class="crumbs">{crumbs}</p>{body}'
        '<p class="muted">Personal study resource, not an official KSLU publication. The prescribed syllabus, '
        "textbooks and bare Acts are the final authority.</p></main>"
        "<footer>KSLU LL.B. Semester I · Family Law – I</footer>" + extra + "</body></html>\n"
    )


CRUMB = '<a href="index.html">← Family Law I index</a> · <a href="../index.html">Central portal</a>'

WARN_COMMON = """<div class="notice"><b>Read before studying.</b><ul>
<li><b>Syllabus applicability: <mark class="nv">NOT VERIFIED</mark>.</b> The unit scope is an approved working copy (vvlc.ac.in reproduction of the KSLU syllabus), not an official KSLU 2026–27 document.</li>
<li><b>2026–27 exam pattern: <mark class="nv">NOT VERIFIED</mark>.</b> Pattern A (80 marks: 10 + 6 per unit) and Pattern B (100 marks: 16-mark questions plus a compulsory Q9 of 20 marks) are both seen in past papers; Pattern B Q9 is unresolved. That is why answers are given at 6, 10 and 16 marks.</li>
<li><b>No question is a Verified PYQ.</b> Labels such as <i>Repeated (sighted)</i> and <i>Externally sighted</i> come from reproductions, not original university papers. They are study priorities, not predictions.</li>
<li><span class="dag">†</span> marks a point that is pending verification, partly checked or textbook-only. Do not write a † point as settled law.</li>
</ul></div>"""

WARN_U2 = """<div class="notice"><b>Unit II verification flags still open.</b><ul>
<li><b>Q019:</b> the commencement date of Karnataka's s.3(1A) of the Prohibition of Child Marriage Act (26 April 2017 vs 3 March 2018) is <mark class="nv">NOT VERIFIED</mark>. Never write either date as settled. (<i>Karibasappa</i>, 24 May 2023, holding the amendment prospective, is checked.)</li>
<li><b>Partly checked:</b> <i>Dastane v Dastane</i> and <i>Bipinchandra v Prabhavati</i> (cruelty, desertion: Q026, Q027), and the Q043 dowry-definition answer.</li>
<li>Legal review across the 64 answers: 18 checked, 45 partly checked, 1 pending. Each answer shows its own status and the items still pending.</li>
</ul></div>"""


def badge(text, cls=""):
    return f'<span class="badge {cls}">{esc(text)}</span>'


def qa_page(d, unit, title, sub, intro):
    qs = [q for q in d["questions"] if q["unitId"] == unit["id"]]
    answers = {a["id"]: a for a in d["answers"]}
    auth = {a["id"]: a for a in d["authorities"]}
    topics = {t["id"]: t for t in unit["topics"]}
    n_ans = sum(len(q["answerIds"]) for q in qs)
    by_m = {}
    for q in qs:
        for aid in q["answerIds"]:
            by_m[answers[aid]["marks"]] = by_m.get(answers[aid]["marks"], 0) + 1
    cats = sorted({q["category"] for q in qs}, key=list(CATEGORY).index)
    toolbar = (
        '<div class="toolbar"><label>Marks <select id="fm"><option value="">All</option>'
        + "".join(f'<option value="{m}">{m}-mark answers</option>' for m in sorted(by_m))
        + '</select></label> <label>Label <select id="fc"><option value="">All labels</option>'
        + "".join(f'<option value="{c}">{esc(CATEGORY[c])}</option>' for c in cats)
        + '</select></label> <input id="ft" type="search" placeholder="Filter by word, case or section…"> '
        '<span id="cnt" class="muted"></span></div>'
    )
    toc = '<div class="panel"><h2>Contents</h2><ul class="toc">'
    body = ""
    for t in unit["topics"]:
        tq = [q for q in qs if q["topicIds"] and q["topicIds"][0] == t["id"]]
        if not tq:
            continue
        toc += f'<li><a href="#{t["id"].lower()}">{esc(t["ref"])} {esc(t["title"])}</a> ({len(tq)})</li>'
        body += f'<section class="topic" id="{t["id"].lower()}"><h2>{esc(t["ref"])} {esc(t["title"])}</h2>'
        for q in tq:
            alist = sorted((answers[i] for i in q["answerIds"]), key=lambda a: a["marks"])
            marks = " ".join(str(a["marks"]) for a in alist)
            badges = badge(CATEGORY.get(q["category"], q["category"]), "b-cat") + badge(q["type"].replace("-", " ").title())
            badges += badge(q["priority"].title() + " priority")
            refs = ""
            if q["paperRefs"]:
                refs = "<p class='meta'>Seen in: " + "; ".join(
                    esc(f'{r["paperId"]} Q{r.get("questionNo","")} ({r.get("marks","")} marks, {r.get("evidence","")})')
                    for r in q["paperRefs"]) + "</p>"
            variants = ""
            if q.get("variants"):
                variants = "<p class='meta'>Also asked as: " + " | ".join(
                    esc(v if isinstance(v, str) else v.get("wording", json.dumps(v))) for v in q["variants"]) + "</p>"
            tabs = '<div class="tabs" role="tablist">' + "".join(
                f'<button type="button" role="tab" data-m="{a["marks"]}" aria-selected="{str(i == 0).lower()}">{a["marks"]} marks</button>'
                for i, a in enumerate(alist)) + "</div>"
            panes = ""
            for i, a in enumerate(alist):
                lr = a["legalReview"]
                st = lr.get("status", "")
                sec = "".join(f'<h4>{esc(s["heading"])}</h4>{md(s["md"])}' for s in a["sections"])
                checked = "".join(f"<li>{mark_flags(esc(x))}</li>" for x in lr.get("checkedItems", []))
                pending = "".join(f"<li>{mark_flags(esc(x))}</li>" for x in lr.get("pendingItems", []))
                rest = {k: v for k, v in lr.items() if k not in ("status", "reviewedOn", "checkedItems", "pendingItems")}
                extra = "".join(f"<p><b>{esc(k)}:</b> {mark_flags(esc(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)))}</p>" for k, v in rest.items())
                auths = "".join(
                    f'<li>{esc(auth[r]["name"])} <span class="meta">({esc(AUTH_STATUS.get(auth[r]["verification"].get("status"), auth[r]["verification"].get("status")) if isinstance(auth[r].get("verification"), dict) else "")})</span></li>'
                    for r in a["authorityRefs"] if r in auth)
                srcs = "".join(f"<li>{esc(s)}</li>" for s in a.get("sourceRefs", []))
                panes += (
                    f'<div class="ans" data-m="{a["marks"]}" id="{a["id"].lower()}"{"" if i == 0 else " hidden"}>'
                    f'<p class="meta"><b>{a["marks"]}-mark answer</b> · {a.get("wordCount","?")} words (guide {esc(a.get("targetWords",""))}) · '
                    f'{badge("Legal review: " + REVIEW.get(st, st), "b-rev-" + st)} reviewed {esc(lr.get("reviewedOn",""))}</p>'
                    f"{sec}"
                    f'<details><summary>Verification details for this answer</summary><div class="inner">'
                    + (f"<p><b>Checked:</b></p><ul>{checked}</ul>" if checked else "")
                    + (f"<p><b>Still pending <span class='dag'>†</span>:</b></p><ul>{pending}</ul>" if pending else "")
                    + extra
                    + (f"<p><b>Authorities cited (register status):</b></p><ul>{auths}</ul>" if auths else "")
                    + (f"<p><b>Sources used:</b></p><ul>{srcs}</ul>" if srcs else "")
                    + "</div></details></div>"
                )
            notes = ""
            if q.get("coverageNotes"):
                notes = f'<details><summary>Question notes (coverage and evidence)</summary><div class="inner"><p>{mark_flags(esc(q["coverageNotes"]))}</p></div></details>'
            body += (
                f'<article class="q" id="{q["id"].lower()}" data-marks="{marks}" data-cat="{q["category"]}">'
                f'<div class="qid">{esc(q["id"])} · syllabus {esc(q["syllabusRef"])} · marks: {", ".join(str(a["marks"]) for a in alist)}</div>'
                f'<h3>{esc(q["wording"])}</h3><div>{badges}</div>{variants}{refs}{notes}{tabs}{panes}</article>'
            )
        body += "</section>"
    toc += "</ul></div>"
    summary = (
        f'<div class="panel"><p><b>{len(qs)} questions · {n_ans} answers</b> ('
        + ", ".join(f"{by_m[m]} × {m} marks" for m in sorted(by_m))
        + "). Each mark value is a separately written answer, not a cut-down copy. Use the tabs on each question to switch between them, or the Marks filter to see one length for every question. "
        "Printing shows all answers.</p></div>"
    )
    return page(title, title, sub, intro + summary + toc + toolbar + body, CRUMB, TAB_JS)


def coverage_table(unit, qa_href):
    rows = "".join(
        f'<tr><td>{esc(c["syllabusRef"])}</td><td>{esc(c["topic"])}</td><td>'
        + ", ".join(f'<a href="{qa_href}#{x.lower()}">{esc(x.split("-")[-1])}</a>' for x in c["questionIds"])
        + f'</td><td>{esc(c["status"])}</td><td>{mark_flags(esc(c.get("gaps","")))}</td></tr>'
        for c in unit["coverage"])
    return ('<div class="panel"><h2>Syllabus coverage</h2><div class="tablewrap"><table><tr><th>Ref</th><th>Topic</th>'
            f"<th>Questions</th><th>Status</th><th>Evidence and gaps</th></tr>{rows}</table></div></div>")


def unit1_page(d, u):
    qa = "unit-1-qa.html"
    notes = "".join(f'<h3>{esc(n["heading"])}</h3>{md(n["md"])}' for n in u["revisionNotes"])
    cases = "".join(
        f'<tr><td><b>{esc(c["name"])}</b><br><span class="meta">{esc(c.get("courtYearCitation",""))}</span></td>'
        f'<td>{mark_flags(esc(c.get("principle","")))}</td><td>{esc(c.get("usedIn",""))}</td><td>{mark_flags(esc(c.get("verification","")))}</td></tr>'
        for c in u["caseSummary"])
    stats = "".join(
        f'<tr><td><b>{esc(s["provision"])}</b></td><td>{mark_flags(esc(s.get("summary","")))}</td><td>{esc(s.get("verification",""))}</td></tr>'
        for s in u["statuteSummary"])
    checklist = "".join(f'<label style="display:block;padding:5px 0"><input type="checkbox" data-id="u1-{i}"> {esc(x)}</label>' for i, x in enumerate(u["checklist"]))
    papers = ""
    for p in u["practicePapers"]:
        items = "".join(
            f'<tr><td>{esc(it[0])}</td><td>{esc(it[1])}</td><td>'
            + re.sub(r"Q\d{3}", lambda m: f'<a href="{qa}#fl1-u1-{m.group(0).lower()}">{m.group(0)}</a>', esc(it[2]))
            + f'</td><td>{esc(it[3])}</td></tr>'
            for it in p["items"])
        papers += (f'<h3>{esc(p["title"])}</h3><p class="meta">{esc(p.get("maxMarks",""))} marks · {esc(p.get("durationHours",""))} hours · '
                   f'{esc(p.get("patternId",""))} (not confirmed for 2026–27)</p><p>{esc(p.get("note",""))}</p><p><i>{esc(p.get("instructions",""))}</i></p>'
                   f'<div class="tablewrap"><table><tr><th>Q</th><th>Marks</th><th>Answer</th><th>Question</th></tr>{items}</table></div>')
    body = (
        f'<div class="notice ok"><b>Status: {esc(U1_STATUS)}.</b> 31 questions with 45 separate answers (25 × 6, 13 × 10, 7 × 16 marks), revision notes, '
        "case and statute summaries, a checklist and two practice papers. Conditional because some citation details still rest on secondary sources (marked in the verification columns).</div>"
        + WARN_COMMON
        + f'<div class="notice"><b>Topic 1.3 "Shastra on legislation":</b> {esc(u["topic13Interpretation"])}</div>'
        + f'<div class="panel"><h2>Study this unit</h2><a class="btn" href="{qa}">Questions and mark-wise answers →</a> '
        '<a class="btn" href="#notes">Revision notes</a> <a class="btn" href="#cases">Cases</a> <a class="btn" href="#statutes">Statutes</a> '
        '<a class="btn" href="#checklist">Checklist</a> <a class="btn" href="#practice">Practice papers</a></div>'
        + coverage_table(u, qa)
        + f'<div class="panel" id="notes"><h2>Revision notes</h2>{notes}</div>'
        + f'<div class="panel" id="cases"><h2>Case summary</h2><div class="tablewrap"><table><tr><th>Case</th><th>Principle</th><th>Used in</th><th>Verification</th></tr>{cases}</table></div></div>'
        + f'<div class="panel" id="statutes"><h2>Statute summary</h2><div class="tablewrap"><table><tr><th>Provision</th><th>Summary</th><th>Verification</th></tr>{stats}</table></div></div>'
        + f'<div class="panel" id="checklist"><h2>Revision checklist</h2><p class="muted">Ticks are saved in this browser only.</p>{checklist}</div>'
        + f'<div class="panel" id="practice"><h2>Practice papers</h2>{papers}</div>'
    )
    js = ("<script>(function(){var k='kslu-fl1-u1-checklist',s={};try{s=JSON.parse(localStorage.getItem(k)||'{}')}catch(e){}"
          "document.querySelectorAll('#checklist input').forEach(function(b){b.checked=!!s[b.dataset.id];b.addEventListener('change',function(){s[b.dataset.id]=b.checked;try{localStorage.setItem(k,JSON.stringify(s))}catch(e){}})})})();</script>")
    return page("Unit I – Sources and Schools of Hindu Law – Family Law I", "Unit I – Sources and Schools of Hindu Law",
                "KSLU · LL.B. Semester I · Family Law – I", body, CRUMB, js)


def unit2_page(d, u):
    qa = "unit-2-qa.html"
    sd = "".join(f"<li>{esc(x)}</li>" for x in u.get("scopeDecisions", []))
    body = (
        f'<div class="notice ok"><b>Status: {esc(U2_STATUS)}.</b> 45 questions with 64 separate answers (34 × 6, 21 × 10, 9 × 16 marks), '
        "plus a study roadmap and quick revision sheet.</div>"
        + WARN_COMMON + WARN_U2
        + f'<div class="panel"><h2>Study this unit</h2><a class="btn" href="{qa}">Questions and mark-wise answers →</a> '
        '<a class="btn" href="unit-2-roadmap.html">Study roadmap and revision sheet →</a></div>'
        + coverage_table(u, qa)
        + f'<div class="panel"><h2>Approved scope decisions</h2><ul>{sd}</ul></div>'
    )
    return page("Unit II – Marriage and Kinship – Family Law I", "Unit II – Marriage and Kinship",
                "KSLU · LL.B. Semester I · Family Law – I", body, CRUMB)


def roadmap_page():
    text = ROADMAP.read_text(encoding="utf-8")
    h = md(text, shift=1)
    soup = BeautifulSoup(h, "html.parser")
    first = soup.find("h2")
    if first and first.get_text().startswith("Family Law I, Unit II"):
        first.decompose()  # same as the page header
    toc = ""
    for i, hd in enumerate(soup.find_all(["h2", "h3"])):
        hd["id"] = f"s{i}"
        if hd.name == "h2" or hd.get_text().startswith("Topic") or hd.find_previous("h2") and "PART" in hd.find_previous("h2").get_text():
            toc += f'<li><a href="#s{i}">{esc(hd.get_text())}</a></li>'
    body = (f'<p><a class="btn" href="unit-2.html">Unit II overview</a> <a class="btn" href="unit-2-qa.html">Questions and answers</a></p>'
            f'<div class="panel"><h2>Contents</h2><ul class="toc">{toc}</ul></div><div class="panel">{soup}</div>')
    return page("Unit II – Study Roadmap and Revision Sheet – Family Law I", "Unit II – Study Roadmap and Revision Sheet",
                "KSLU · LL.B. Semester I · Family Law – I · Marriage and Kinship", body, CRUMB + ' · <a href="unit-2.html">Unit II</a>')


def fl_index(d):
    units = {u["number"]: u for u in d["units"]}
    placeholders = {
        3: ("Unit III – Hindu Joint Family", "HUF; Mitakshara joint family; property under both schools; Karta; debts and pious obligation; partition/reunion; religious and charitable endowments."),
        4: ("Unit IV – Inheritance and Succession", "Traditional inheritance; Hindu Succession Act, 1956; Stridhana; amendments; gifts and testamentary succession/wills."),
        5: ("Unit V – Minority, Guardianship, Adoption and Maintenance", "Hindu Minority and Guardianship; kinds, duties and powers of guardians; Hindu Adoption and Maintenance Act, 1956; maintenance."),
    }
    cards = (
        '<article class="card"><h2>Unit I – Sources and Schools of Hindu Law</h2><p>Dharma; sources of Hindu Law; Dharma Shastra; Mitakshara and Dayabhaga; application of Hindu Law.</p>'
        f'<p class="status done">{esc(U1_STATUS)}</p><p class="meta">31 questions · 45 answers (25 × 6, 13 × 10, 7 × 16) · notes, cases, statutes, checklist, practice papers</p>'
        '<a class="btn" href="unit-1.html">Unit overview and notes</a><a class="btn" href="unit-1-qa.html">Questions and answers</a></article>'
        '<article class="card"><h2>Unit II – Marriage and Kinship</h2><p>Evolution of marriage and family; pre-HMA law; Hindu Marriage Act, 1955; matrimonial remedies; maintenance/alimony; Dowry Prohibition.</p>'
        '<p class="status done">Answer set v1.2 approved for study (2 Dec 2026)</p><p class="meta">45 questions · 64 answers (34 × 6, 21 × 10, 9 × 16) · study roadmap and revision sheet</p>'
        '<a class="btn" href="unit-2.html">Unit overview</a><a class="btn" href="unit-2-qa.html">Questions and answers</a><a class="btn" href="unit-2-roadmap.html">Roadmap and revision sheet</a></article>'
    )
    for n in (3, 4, 5):
        t, s = placeholders[n]
        cards += (f'<article class="card"><h2>{esc(t)}</h2><p>{esc(s)}</p><p class="status none">Not yet prepared ({esc(units[n]["status"])})</p>'
                  f'<a class="btn" href="unit-{n}.html">Syllabus scope (placeholder)</a></article>')
    body = (
        '<p class="crumbs"><a href="revision-checklist.html">Revision checklist</a></p>'
        '<div class="notice"><b>Subject status: 2 of 5 units prepared. Not complete.</b> Unit I is complete and conditionally ready; the Unit II answer set (v1.2) is approved for study. '
        "Units III–V are not yet prepared: their pages are syllabus-scope placeholders only.</div>"
        + WARN_COMMON + f'<div class="grid">{cards}</div>'
        + '<p class="muted">Content source: KSLU_Study_System master file S1-FAMILY.json and the Unit II roadmap. Paper code seen: 4004 (sighted, 2024).</p>'
    )
    return page("Family Law I – KSLU", "Family Law – I", "KSLU · 3-Year LL.B. · Semester I · Hindu Law", body, '<a href="../index.html">← Central Semester I Portal</a>')


def fl_readme():
    return ("<h1>Family Law I – Status</h1><p>Unit I (Sources and Schools of Hindu Law) is complete and conditionally ready. "
            "Unit II (Marriage and Kinship) answer set v1.2 is approved for study, with a study roadmap and revision sheet. "
            "Units III–V are not yet prepared; their pages are syllabus-scope placeholders. Syllabus applicability and the 2026–27 exam pattern are not verified, "
            'and no question is a Verified PYQ. See <a href="index.html">the Family Law I index</a>.</p>\n')


def fl_checklist():
    src = (SITE / FL / "revision-checklist.html").read_text(encoding="utf-8")
    new = {
        "Unit 1: prepare and verify complete notes, statutes, cases, questions and answers":
            'Unit 1: revised notes, cases, statutes and mark-wise answers (<a href="unit-1.html#checklist">detailed Unit I checklist</a>)',
        "Unit 2: prepare and verify complete notes, statutes, cases, questions and answers":
            'Unit 2: revised mark-wise answers and the <a href="unit-2-roadmap.html">roadmap and revision sheet</a>',
        "Unit 3: prepare and verify complete notes, statutes, cases, questions and answers": "Unit 3: not yet prepared",
        "Unit 4: prepare and verify complete notes, statutes, cases, questions and answers": "Unit 4: not yet prepared",
        "Unit 5: prepare and verify complete notes, statutes, cases, questions and answers": "Unit 5: not yet prepared",
    }
    for old, rep in new.items():
        assert old in src, old
        src = src.replace(old, rep)
    return src


def replace_once(src, old, new, name):
    assert src.count(old) == 1, f"{name}: expected one match for {old[:60]!r}"
    return src.replace(old, new)


def dashboard(index_entries):
    src = (SITE / "index.html").read_text(encoding="utf-8")
    src = replace_once(src, "Family Law I currently has only syllabus-scope placeholders.",
                       "Family Law I has Units I–II prepared (syllabus and exam pattern not verified; no Verified PYQs); Units III–V are not yet prepared.", "index")
    src = replace_once(
        src,
        "<p>Five syllabus-scope pages only; substantive study content remains to be created.</p><p class=\"status\">0/5 completed units · NOT COMPLETE</p><a class=\"open\" href=\"04_Family_Law_I/index.html\">Open subject portal →</a><small>Prepare all five units.</small>",
        "<p>Unit I notes and mark-wise Q&amp;A; Unit II mark-wise answers, roadmap and revision sheet.</p><p class=\"status\">2/5 units prepared · Units III–V not yet prepared</p><a class=\"open\" href=\"04_Family_Law_I/index.html\">Open subject portal →</a><small>Unit I conditionally ready · Unit II answers v1.2 approved for study (2 Dec 2026) · syllabus not verified.</small>",
        "index")
    i = src.index("const searchData=") + len("const searchData=")
    j = src.index("];const units=", i) + 1
    data = json.loads(src[i:j])
    kept = [e for e in data if not e["url"].startswith(FL + "/")]
    old_fl = [e["url"] for e in data if e["url"].startswith(FL + "/")]
    pos = next((k for k, e in enumerate(data) if e["url"].startswith(FL + "/")), len(data))
    pos = sum(1 for e in data[:pos] if not e["url"].startswith(FL + "/"))
    merged = kept[:pos] + index_entries + kept[pos:]
    src = src[:i] + json.dumps(merged, ensure_ascii=False) + src[j:]
    return src, old_fl


def readme():
    src = (SITE / "README.html").read_text(encoding="utf-8")
    return replace_once(src, "Family Law I has placeholders only.",
                        "Family Law I has Units I–II prepared; Units III–V are placeholders only.", "README")


def gap_report():
    src = (SITE / "Syllabus_Coverage_and_Gap_Report.html").read_text(encoding="utf-8")
    src = replace_once(src, "<td>Family Law I</td><td>Five syllabus-scope placeholders only</td><td>NOT COMPLETE: no substantive unit notes/Q&A were found.</td>",
                       "<td>Family Law I</td><td>Unit I notes and Q&amp;A; Unit II mark-wise answers, roadmap and revision sheet; Units III–V placeholders</td><td>NOT COMPLETE: Units I–II prepared (Unit I conditionally ready; Unit II answers v1.2 approved for study, 2 Dec 2026). Units III–V not yet prepared. Syllabus and 2026–27 exam pattern not verified; no Verified PYQs.</td>", "gap")
    src = replace_once(src, "<li>Family Law I is materially incomplete and needs all five units developed.</li>",
                       "<li>Family Law I is incomplete: Units III–V still need to be developed; Units I–II carry open verification flags (†).</li>", "gap")
    src = replace_once(src, "Family Law I has only syllabus-scope placeholders.</p>",
                       "Family Law I has Units I–II prepared; Units III–V are placeholders.</p>", "gap")
    return src


def index_entry(rel, html_text):
    soup = BeautifulSoup(html_text, "html.parser")
    for s in soup(["script", "style", "details"]):
        s.decompose()  # verification details stay on the page but are not indexed (keeps index.html small)
    title = soup.title.get_text() if soup.title else rel
    text = re.sub(r"\s+", " ", soup.get_text(" ")).strip()
    return {"title": title, "url": rel, "text": text}


def main():
    d = json.loads(MASTER.read_text(encoding="utf-8"))
    units = {u["number"]: u for u in d["units"]}
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / FL).mkdir(parents=True)
    pages = {
        f"{FL}/index.html": fl_index(d),
        f"{FL}/README.html": fl_readme(),
        f"{FL}/revision-checklist.html": fl_checklist(),
        f"{FL}/unit-1.html": unit1_page(d, units[1]),
        f"{FL}/unit-1-qa.html": qa_page(d, units[1], "Unit I – Questions and Answers – Family Law I", "KSLU · LL.B. Semester I · Family Law – I · Sources and Schools of Hindu Law",
                                        f'<div class="notice ok"><b>Status: {esc(U1_STATUS)}.</b></div>' + WARN_COMMON),
        f"{FL}/unit-2.html": unit2_page(d, units[2]),
        f"{FL}/unit-2-qa.html": qa_page(d, units[2], "Unit II – Questions and Answers – Family Law I", "KSLU · LL.B. Semester I · Family Law – I · Marriage and Kinship",
                                        f'<div class="notice ok"><b>Status: {esc(U2_STATUS)}.</b></div>' + WARN_COMMON + WARN_U2),
        f"{FL}/unit-2-roadmap.html": roadmap_page(),
    }
    # unchanged placeholders (unit-3..5) are re-indexed from the live site so search keeps them
    entries = []
    order = ["index.html", "README.html", "revision-checklist.html", "unit-1.html", "unit-1-qa.html", "unit-2.html", "unit-2-qa.html", "unit-2-roadmap.html", "unit-3.html", "unit-4.html", "unit-5.html"]
    for name in order:
        rel = f"{FL}/{name}"
        text = pages.get(rel) or (SITE / rel).read_text(encoding="utf-8")
        entries.append(index_entry(rel, text))
    dash, old_fl = dashboard(entries)
    pages["index.html"] = dash
    pages["README.html"] = readme()
    pages["Syllabus_Coverage_and_Gap_Report.html"] = gap_report()
    for rel, text in pages.items():
        p = OUT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    for rel in sorted(pages):
        status = "REPLACE" if (SITE / rel).exists() else "ADD"
        print(f"{status:8} KSLU_Semester_1/{rel}  ({(OUT / rel).stat().st_size:,} bytes)")
    print("search index: Family Law entries before", len(old_fl), "after", len(entries))


if __name__ == "__main__":
    main()
