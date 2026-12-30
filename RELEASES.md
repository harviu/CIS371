# Weekly publication

The Pages workflow builds a fresh copy of the course on pushes to main, manual runs on main, and Mondays at 12:17 a.m. Detroit time. Each build includes everything due through its local date, so rerunning a missed build catches up. GitHub may delay runs or [disable schedules after 60 days of inactivity in public repositories](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule). Check Actions before the semester and after long breaks.

## Preparing a semester

1. Change the heading in syllabus.md to e.g. `## Tentative Schedule for Fall 2027`. Use the year of the first week.
2. Update the table with consecutive Monday dates in `| 1, MM/DD | ...` format. Include a row for each break. Keep every week on one line.
3. Move a slide, video, quiz, or assignment link to the row when it should appear. Use the existing inline Markdown link format. For files with spaces, wrap paths in angle brackets. Keep all scheduled quizzes and assignments in the myst.yml table of contents. Unscheduled drafts stay out of the table of contents.
4. Review holidays, syllabus PDF, project deadlines, resource headings, and copyright separately. The weekly release process does not rewrite them.
5. Test before pushing. In Actions, use **Run workflow** on main to refresh the site manually.

Future topics remain visible as text. The official syllabus, resources and term project stay available from the start. Avoid linking future materials from those pages. Only the staged project is built for Pages. This controls website publication only. A public repository, previously shared URLs, and Panopto permissions can still expose material independently.

## Preview and test

Running Jupyter Book in the repository root shows the complete instructor version. To preview the student version, use Python 3.10+ with PyYAML and a new output directory each time.

```sh
python3 -m pip install PyYAML==6.0.3
python3 -B scripts/test_release.py
python3 scripts/release.py _release/week3 --as-of 2027-01-25
cd _release/week3
npx --yes --package=jupyter-book@latest jupyter-book start
```

Omit `--as-of` to use today's date in Detroit. Production always uses the current date.
