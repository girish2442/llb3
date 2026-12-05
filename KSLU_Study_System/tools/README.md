# HTML-only unit pages: tools

Since December 2026 each converted unit is one self-contained HTML page. The page is the authoritative study content, and no JSON or Markdown copy is kept for new units. The first converted unit is `KSLU_Semester_1/04_Family_Law_I/unit-2.html`.

A converted page carries `<meta name="kslu-page" content="unit-complete" data-unit-label="...">`. Its old addresses become small pages marked `<meta name="kslu-page" content="redirect">`.

| Tool | What it does |
|---|---|
| `refresh_search_index.py <KSLU_Semester_1>` | Rebuilds the portal search (`searchData` in `KSLU_Semester_1/index.html`) from the HTML pages: one entry per page section and one per question, and none for redirect pages. Other entries are left untouched. With `--check`, it reports whether the index is out of date and writes nothing. |
| `validate_unit_page.py <KSLU_Semester_1> <page> [--questions N --answers N --six N --ten N --sixteen N --problems N --daggers N]` | Checks the page before publishing. It confirms ids are unique, links and anchors resolve, there are no external files, and mark tabs match answers. It also checks the expected counts and that the search index has every question and section. |
| `browser_check_unit2.js <repo root> <screenshot dir>` | Playwright checks for Family Law I Unit II: phone and desktop layout, tabs, filters, checklist, redirects and search. |
| `browser_check_contract_units.js <repo root> <screenshot dir>` | Playwright checks for the five Contract I unit pages (`02_Contract_I/unit-1.html` … `unit-5.html`): no horizontal scroll at phone and desktop width, every 6/10/16-mark and IRAC tab, mark filters, checklist, in-page anchors, a link opening a 16-mark answer, and portal search. |
| `browser_check_torts_units.js <repo root> <screenshot dir>` | Playwright checks for the five Law of Torts unit pages (`03_Law_of_Torts/unit-1.html` … `unit-5.html`): no horizontal scroll on Android, iPhone and desktop sizes, question/answer counts, every mark tab, mark filters, checklist, in-page anchors, unit links, a link opening an answer, print layout (Unit V PDF), subject-page links, the portal card and portal search. |
| `browser_check_criminal_units.js <repo root> <screenshot dir>` | Playwright checks for the five Criminal Law I unit pages (`05_Criminal_Law_I/unit-1.html` … `unit-5.html`): the same checks as the Law of Torts script (horizontal scroll on Android, iPhone and desktop sizes, counts, every mark tab, filters, checklist, anchors, unit links, a link opening an answer, Unit V print layout, subject-page links, portal card and portal search). |
| `browser_check_conlaw_units.js <repo root> <screenshot dir>` | Playwright checks for the five Constitutional Law I unit pages (`01_Constitutional_Law_I/unit-1.html` … `unit-5.html`): no horizontal scroll on Android, iPhone and desktop sizes, question/answer counts, every mark tab, mark filters, checklist, in-page anchors, unit links, a link opening an answer, print layout (Unit V PDF), subject-page links, the portal card and portal search. |

After editing a unit page, run `refresh_search_index.py`, then `validate_unit_page.py`, before committing.

`../website_integration/convert_unit2_html_only.py` is the one-time script that merged the three old Unit II pages into the single page. It is kept as a record of how the page was produced.
