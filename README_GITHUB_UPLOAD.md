# KSLU Study System – GitHub Upload Package

This package combines the original Semester 1 static HTML collection with a separate `KSLU_Study_System` folder containing selected current master data and study artefacts.

## Contents
- `KSLU_Semester_1/` – extracted from the original consolidated ZIP; the original ZIP itself was not modified.
- `KSLU_Study_System/data/semesters/1/` – current Family Law I master JSON and Torts master JSON.
- `KSLU_Study_System/study/family-law-1/unit-2/` – Family Law I Unit II Version 1.2 answers and final roadmap/revision sheet.
- `KSLU_Study_System/review/family-law-1/` – printable Unit II answers HTML.
- `KSLU_Study_System/study/law-of-torts/unit-1/` – Torts Unit I pilot HTML.

## Important deployment note
This is a curated upload bundle, **not a fully integrated or deployment-tested website build**. The new JSON and study files are included as source/content assets, but the legacy HTML pages have not been rewritten to consume these JSON files. Check relative paths and portal integration before publishing as a live site.

## Preserve source and status
- The original consolidated ZIP was extracted without changing its contents.
- Current Family Law I Unit II answer set is Version 1.2; its separate approved answer content is preserved.
- The Unit II revision sheet is the latest corrected copy supplied on 2 December 2026.
- Syllabus applicability and 2026–27 examination pattern remain marked as unverified in the study material.
- Do not treat study-priority labels as confirmed exam predictions or Verified PYQs.
- Torts Unit I is a pilot, not a completed five-unit subject package.

## Suggested GitHub upload
1. Extract this ZIP locally.
2. Open the extracted folder and review the folder structure.
3. Upload the contents of the extracted folder to your GitHub repository (not the ZIP file itself, unless you want to store the archive).
4. Do not overwrite or delete your separate original backup.
