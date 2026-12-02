# Family Law I website integration (staging, for review)

Prepared 2 December 2026. **Nothing in the published folder `KSLU_Semester_1/` has been changed.** Every new or updated page is staged in
`KSLU_Study_System/website_integration/overlay/KSLU_Semester_1/`, laid out exactly like the published folder, so Render keeps serving the current site until the overlay is copied across.

## What the integration does

- Family Law I subject index: real status (2 of 5 units prepared), the standing warnings, and cards for each unit.
- **Unit I**: overview page with syllabus coverage, revision notes, case summary, statute summary, revision checklist and the two practice papers; a separate Q&A page with all 31 questions and 45 answers.
- **Unit II**: overview page with coverage and approved scope decisions; a Q&A page with all 45 questions and 64 answers; the study roadmap and quick revision sheet.
- Q&A pages: each question shows its label (Repeated (sighted), Externally sighted, Important expected, Practice), type, priority and sighted papers, then a tab for each separately written answer (6 / 10 / 16 marks). Filters for marks, label and free text. Each answer shows its legal-review status (checked / partly checked † / pending †) and a collapsible list of what was checked, what is still pending, the authorities cited with their register status, and the sources used. Printing shows every answer.
- Units III–V: the existing placeholder pages are kept unchanged and marked **Not yet prepared**.
- Dashboard (`index.html`): Family Law I card and top notice updated to "2/5 units prepared · Units III–V not yet prepared"; the offline search index now covers the new Family Law pages. All other subject cards, links and the progress tracker are unchanged.
- `README.html`, `Syllabus_Coverage_and_Gap_Report.html`, Family Law `README.html` and `revision-checklist.html`: only the Family Law I status lines changed.

Warnings kept visible on every Family Law page: syllabus applicability NOT VERIFIED; 2026–27 exam pattern NOT VERIFIED (Pattern B Q9 unresolved); no question is a Verified PYQ; † meaning. Unit II pages also show the Q019 Karnataka s.3(1A) commencement date as NOT VERIFIED (26 Apr 2017 vs 3 Mar 2018) and the partly checked Dastane, Bipinchandra and Q043 points. All † marks and "NOT VERIFIED" phrases in the answers are kept and highlighted.

## Sources used (read only, not modified)

| Content | File |
|---|---|
| Questions, answers, Unit I notes/cases/statutes/checklist/practice papers, authority register | `KSLU_Study_System/data/semesters/1/S1-FAMILY.json` (master; Unit II answers = approved v1.2) |
| Unit II roadmap and revision sheet | `KSLU_Study_System/study/family-law-1/unit-2/S1-FAMILY-U2-Study-Roadmap-and-Revision-Sheet.md` |
| Pages that receive small status edits | the current files in `KSLU_Semester_1/` |

## Files to add or replace in the published folder

| Action | Path inside `KSLU_Semester_1/` |
|---|---|
| Replace | `index.html` (dashboard) |
| Replace | `README.html` |
| Replace | `Syllabus_Coverage_and_Gap_Report.html` |
| Replace | `04_Family_Law_I/index.html` |
| Replace | `04_Family_Law_I/README.html` |
| Replace | `04_Family_Law_I/revision-checklist.html` |
| Replace | `04_Family_Law_I/unit-1.html` |
| Replace | `04_Family_Law_I/unit-2.html` |
| Add | `04_Family_Law_I/unit-1-qa.html` |
| Add | `04_Family_Law_I/unit-2-qa.html` |
| Add | `04_Family_Law_I/unit-2-roadmap.html` |
| Unchanged | `04_Family_Law_I/unit-3.html`, `unit-4.html`, `unit-5.html` and every other subject folder |

## Checks run

- **Answer text unchanged:** all 109 answers on the two Q&A pages were compared with `S1-FAMILY.json` as text (letters, digits, list numbering and every †): 0 differences. The 64 Unit II answers in the JSON were also compared with the approved `S1-FAMILY-U2-Complete-Answers.md` (v1.2): every section is identical. The roadmap page text matches the roadmap file exactly.
- **Links:** 709 internal links across the merged site checked. All new and changed pages resolve. 20 pre-existing broken in-page anchors in `06_English/` (`#coverage`, `#notes`, etc.) were already there and were not touched.
- **Browser:** pages open without script errors in Chromium at desktop and phone width (no horizontal scroll); mark and text filters work; dashboard search finds Unit II content (e.g. "saptapadi").

## Differences found (reported, not changed)

1. **Repository copies vs project copies:** the six files in this repo's `KSLU_Study_System/` are byte-identical to the project copies (SHA-256 match): S1-FAMILY.json, S1-TORTS.json, the Unit II answers .md and .html, the roadmap .md, and the Torts Unit I pilot.
2. **Approval status in the data files:** Unit II question bank v2.2 and answer set v1.2 were approved on 2 Dec 2026, but the JSON still says `units[1].approval: "not approved; returned for review"` and `units[1].answerSet.approval: "not approved; ready for final approval"`, and the header of the v1.2 answers .md says "ready for final approval, not approved". These approved files were not edited. The website states the approval from the project record (constants `U1_STATUS` / `U2_STATUS` in the build script). Updating the JSON metadata fields is a separate decision.
3. **Unit I files not in the repo:** the repo has no standalone Unit I files (`S1-FAMILY-U1-Complete.html`, Unit I revision notes .md). The Unit I pages are built from `S1-FAMILY.json`, which holds all Unit I questions, answers, notes, cases, statutes, checklist and practice papers.
4. **Outside this task, not changed:** the gap report still says "Admission batch context: 2024–25" (the student batch is 2026–27); the English anchors in item "Links" above.

## Getting this staging folder into GitHub

If this folder is not yet on a branch in the repository, put it there for review without touching the live site in one of these ways:

- **Patch:** on a new branch, run `git am family-law-1-integration.patch` from the repository root (it adds only `KSLU_Study_System/website_integration/`), push, and open a pull request; or
- **Web upload:** on GitHub, create a branch, open `KSLU_Study_System/`, **Add file → Upload files**, and drag in the whole `website_integration` folder.

Neither changes `KSLU_Semester_1/`, so Render does not redeploy anything visible.

## Deployment (after review)

The repository has no `render.yaml`; the site README says Render's publish directory is `KSLU_Semester_1`. Check that in Render (Static Site → Settings → Publish Directory) before deploying.

**Option A: command line**

```bash
git checkout main && git pull
git checkout -b deploy-family-law-1
cp -r KSLU_Study_System/website_integration/overlay/KSLU_Semester_1/. KSLU_Semester_1/
git add KSLU_Semester_1 && git commit -m "Publish Family Law I Units I-II"
git push -u origin deploy-family-law-1     # open a PR, review, merge to main
```

Render redeploys automatically when `main` changes (if auto-deploy is on; otherwise use **Manual Deploy → Deploy latest commit**).

**Option B: GitHub website**: open each folder under `KSLU_Semester_1/` → **Add file → Upload files**, upload the 11 files from the overlay into the same paths (8 replace, 3 add), commit to a new branch, open a pull request, merge.

**After deploying**, open the live site and check: dashboard Family Law I card → subject index → Unit II Q&A (switch 6/10/16 tabs) → roadmap → Unit I practice-paper links; and that Constitutional Law, Contract, Torts, Criminal Law and English still open.

**Rollback:** revert the merge commit on `main` (GitHub: the PR's **Revert** button); Render redeploys the previous site.

## Rebuilding

After an approved change to the JSON or roadmap, regenerate the overlay from the repository root:

```bash
pip install markdown beautifulsoup4
python3 KSLU_Study_System/website_integration/build_family_law_pages.py
```

The script only writes inside `website_integration/overlay/`. It reads the dashboard, README and gap report from `KSLU_Semester_1/`, so run it before copying the overlay across (after deployment those files already contain the edits and the script stops with an "expected one match" error rather than editing twice).
