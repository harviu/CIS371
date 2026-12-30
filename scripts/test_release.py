from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from release import calendar, ROOT, ROW, stage


class ReleaseTests(unittest.TestCase):
    def test_each_week(self):
        source = (ROOT / "syllabus.md").read_text()
        weeks = calendar(source)
        rows = ROW.findall(source)
        for index in range(len(weeks) + 1):
            with self.subTest(week=index), TemporaryDirectory() as tmp:
                out = Path(tmp) / "site"
                stage(out, weeks[0] + timedelta(weeks=index - 1, days=6))
                rendered = (out / "syllabus.md").read_text()
                toc = (out / "myst.yml").read_text()
                for position, row in enumerate(ROW.findall(rendered)):
                    if position < index:
                        self.assertEqual(rows[position], row)
                    else:
                        self.assertNotRegex(row[-1], r"panopto|assets/pdf/|assignments/|quizzes/|schedule-video-icon")
                for directory in ("assignments", "quizzes"):
                    for page in (ROOT / directory).glob("*.md"):
                        path = page.relative_to(ROOT)
                        self.assertEqual((out / path).exists(), str(path) in rendered)
                        self.assertEqual(str(path) in toc, str(path) in rendered)
                for slide in (ROOT / "assets/pdf").glob("*.pdf"):
                    self.assertEqual((out / slide.relative_to(ROOT)).exists(), slide.name in rendered)
                if index == len(weeks):
                    self.assertEqual(rendered, source)

    def test_new_year(self):
        text = "## Tentative Schedule for Winter 2027\n| 1, 12/27 | A |\n| 2, 01/03 | B |"
        self.assertEqual(calendar(text)[1], date(2028, 1, 3))
        with self.assertRaises(ValueError):
            calendar(text.replace("01/03", "01/04"))


if __name__ == "__main__":
    unittest.main()
