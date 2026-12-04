"""Refresh the portal search index (const searchData=[...] in KSLU_Semester_1/index.html) from the HTML pages themselves.
No JSON or Markdown is read.

- Pages marked <meta name="kslu-page" content="unit-complete"> get one entry per <section class="unitpart" id=...>
  (text without the question articles) plus one entry per <article class="q" id=...>, so a hit opens the exact question.
- Pages marked <meta name="kslu-page" content="redirect"> are removed from the index.
- Every other entry is left exactly as it is.
New entries go where the page's old entries were. Usage:
    python3 -I refresh_search_index.py <KSLU_Semester_1 dir> [--check]
--check: report what would change and exit 1 if the index is out of date, without writing."""
import sys, re, json, pathlib
from bs4 import BeautifulSoup as B

site = pathlib.Path(sys.argv[1]); check = "--check" in sys.argv
idx_p = site / "index.html"; idx = idx_p.read_text(encoding="utf-8")
k = idx.index("const searchData=") + len("const searchData="); data, n = json.JSONDecoder().raw_decode(idx[k:])
norm = lambda t: re.sub(r"\s+", " ", t).strip()

complete, redirects = {}, set()
for p in sorted(site.rglob("*.html")):
    rel = p.relative_to(site).as_posix()
    if rel == "index.html": continue
    t = p.read_text(encoding="utf-8", errors="replace"); head = t[:t.find("</head>")] if "</head>" in t else t[:20000]
    mt = B(head, "html.parser").find("meta", attrs={"name": "kslu-page"})
    if not mt: continue
    if mt.get("content") == "redirect": redirects.add(rel)
    elif mt.get("content") == "unit-complete": complete[rel] = p

def entries_for(rel, p):
    s = B(p.read_text(encoding="utf-8"), "html.parser")
    meta = s.find("meta", attrs={"name": "kslu-page"}); label = meta.get("data-unit-label") or norm(s.title.get_text())
    out = []
    for sec in s.select("section.unitpart[id]"):
        c = B(str(sec), "html.parser")
        for a in c.select("article.q"): a.decompose()
        h = sec.find("h2"); t = norm(h.get_text()) if h else sec["id"]
        out.append({"title": f"{label} – {re.sub(r'^[0-9]+[.] ', '', t)}", "url": f"{rel}#{sec['id']}", "text": norm(c.get_text(" "))})
    for art in s.select("article.q[id]"):
        qid = art["id"].upper().split("-")[-1]
        out.append({"title": f"{label} – {qid}: {norm(art.find('h3').get_text())[:110]}", "url": f"{rel}#{art['id']}", "text": norm(art.get_text(" "))})
    return out

base = lambda u: u.split("#")[0]
managed = set(complete) | redirects
new, inserted = [], set()
for e in data:
    b = base(e["url"])
    if b in managed:
        if b in complete and b not in inserted:
            new += entries_for(b, complete[b]); inserted.add(b)
        continue
    new.append(e)
# a complete page with no old entries (or whose old entries were under a redirected URL) goes after its subject's last entry
for rel, p in complete.items():
    if rel in inserted: continue
    folder = rel.split("/")[0]; pos = max([i for i, e in enumerate(new) if e["url"].startswith(folder + "/")], default=len(new) - 1) + 1
    new[pos:pos] = entries_for(rel, p); inserted.add(rel)
changed = new != data
print(json.dumps({"entries_before": len(data), "entries_after": len(new), "complete_pages": sorted(complete), "redirects_removed": sorted(redirects), "changed": changed}))
if check: sys.exit(1 if changed else 0)
if changed: idx_p.write_text(idx[:k] + json.dumps(new, ensure_ascii=False) + idx[k + n:], encoding="utf-8")
