"""Validate a complete (HTML-only) unit page before publishing. Reads only HTML.
Usage: python3 -I validate_unit_page.py <KSLU_Semester_1 dir> <relative page path>
       [--questions N] [--answers N] [--six N] [--ten N] [--sixteen N] [--problems N] [--daggers N]
Exits 1 on any failure. Checks:
 - page marked <meta name="kslu-page" content="unit-complete">, has viewport meta, no external scripts or stylesheets
 - all ids unique; every in-page (#) link resolves; every relative link resolves to an existing file (anchors checked too)
 - each question article has tabs whose marks match its answers one to one, and no empty answer
 - expected counts (questions, answers by marks, problems, † markers) when given
 - the portal search index has one entry per question (url#id) and per section, and no entry for a redirect page
 - pages that link to the old URLs are only redirect pages that exist"""
import sys, re, json, pathlib, argparse
from bs4 import BeautifulSoup as B
ap = argparse.ArgumentParser(); ap.add_argument("site"); ap.add_argument("page")
for k in ("questions", "answers", "six", "ten", "sixteen", "problems", "daggers"): ap.add_argument("--" + k, type=int)
a = ap.parse_args(); site = pathlib.Path(a.site); pp = site / a.page
html = pp.read_text(encoding="utf-8"); s = B(html, "html.parser"); fails, info = [], {}
def need(c, msg):
    if not c: fails.append(msg)
need(s.find("meta", attrs={"name": "kslu-page", "content": "unit-complete"}), "missing kslu-page unit-complete marker")
need(s.find("meta", attrs={"name": "viewport"}), "missing viewport meta")
need(not s.select('script[src], link[rel=stylesheet]'), "external script or stylesheet found")
ids = [t["id"] for t in s.find_all(id=True)]; dup = sorted({i for i in ids if ids.count(i) > 1}); need(not dup, f"duplicate ids: {dup[:10]}")
idset = set(ids); cache = {}
def is_redirect(p):
    if not p.exists(): return False
    t = p.read_text(encoding="utf-8", errors="replace"); h = t[:t.find("</head>")] if "</head>" in t else t[:20000]
    m = B(h, "html.parser").find("meta", attrs={"name": "kslu-page"}); return bool(m and m.get("content") == "redirect")
def ids_of(p):
    if p not in cache: cache[p] = {t["id"] for t in B(p.read_text(encoding="utf-8"), "html.parser").find_all(id=True)} if p.exists() else None
    return cache[p]
bad = []
for l in s.find_all("a", href=True):
    h = l["href"]
    if re.match(r"^(https?:|mailto:|tel:|javascript:)", h): continue
    path, _, frag = h.partition("#")
    if not path:
        if frag and frag not in idset: bad.append(h)
        continue
    tgt = (pp.parent / path).resolve(); t_ids = ids_of(tgt)
    if t_ids is None: bad.append(h)
    elif frag and frag not in t_ids and not is_redirect(tgt): bad.append(h)
need(not bad, f"broken links: {bad[:10]}")
arts = s.select("article.q"); marks = {6: 0, 10: 0, 16: 0}; tabbad, empty, probs = [], [], 0
for art in arts:
    tabs = sorted(int(b["data-m"]) for b in art.select(".tabs button"))
    panes = art.select("div.ans"); pm = sorted(int(p["data-m"]) for p in panes)
    if tabs != pm: tabbad.append(art["id"])
    for p in panes:
        marks[int(p["data-m"])] = marks.get(int(p["data-m"]), 0) + 1
        if len(p.get_text(" ", strip=True).split()) < (12 if p["data-m"] == "2" else 50): empty.append(p.get("id"))
    if "Problem" in " ".join(b.get_text() for b in art.select("span.badge")): probs += 1
need(not tabbad, f"tabs do not match answers: {tabbad[:10]}"); need(not empty, f"empty or stub answers: {empty[:10]}")
main = s.find("main"); dag = main.get_text().count("†")
info.update(questions=len(arts), answers=sum(marks.values()), by_marks=marks, problems=probs, daggers=dag, bytes=len(html.encode()))
for k, v in (("questions", len(arts)), ("answers", sum(marks.values())), ("six", marks[6]), ("ten", marks[10]), ("sixteen", marks[16]), ("problems", probs), ("daggers", dag)):
    exp = getattr(a, k)
    if exp is not None: need(v == exp, f"{k}: expected {exp}, found {v}")
idx = (site / "index.html").read_text(encoding="utf-8"); k = idx.index("const searchData=") + len("const searchData=")
data, _ = json.JSONDecoder().raw_decode(idx[k:]); urls = {e["url"] for e in data}
miss_q = [x["id"] for x in arts if f"{a.page}#{x['id']}" not in urls]; need(not miss_q, f"questions missing from search index: {miss_q[:10]}")
miss_s = [x["id"] for x in s.select("section.unitpart[id]") if f"{a.page}#{x['id']}" not in urls]; need(not miss_s, f"sections missing from search index: {miss_s}")
redir = [e["url"] for e in data if is_redirect(site / e["url"].split("#")[0])]
need(not redir, f"search index points at redirect pages: {redir[:5]}")
info["search_entries_for_page"] = sum(1 for e in data if e["url"].split("#")[0] == a.page)
print(json.dumps({"ok": not fails, "failures": fails, **info}, ensure_ascii=False, indent=1))
sys.exit(1 if fails else 0)
