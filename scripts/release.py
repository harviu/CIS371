"""Stage a student-facing MyST project in a new directory."""
import argparse
from datetime import date, datetime, timedelta
from pathlib import Path
import re
import shutil
from zoneinfo import ZoneInfo

import yaml

ROOT = Path(__file__).resolve().parents[1]
ROW = re.compile(r"^\| (\d+), (\d\d)/(\d\d) \| (.*)$", re.M)
LINK = re.compile(r"\[([^\]]*)\]\((<[^>]+>|[^)]+)\)")
MATERIAL = ("assets/pdf/", "assignments/", "quizzes/")


def calendar(text):
    year = int(re.search(r"^## Tentative Schedule .*?(\d{4})\s*$", text, re.M)[1])
    dates = []
    for number, month, day, _ in ROW.findall(text):
        if dates and int(month) < dates[-1].month:
            year += 1
        start = date(year, int(month), int(day))
        if int(number) != len(dates) + 1 or start.weekday() != 0 or (
            dates and start != dates[-1] + timedelta(days=7)
        ):
            raise ValueError(f"Check week {number} ({start}). Use consecutive Mondays including breaks.")
        dates.append(start)
    if not dates:
        raise ValueError("No schedule rows found")
    return dates


def stage(destination, today):
    text = (ROOT / "syllabus.md").read_text()
    dates = calendar(text)
    config = yaml.safe_load((ROOT / "myst.yml").read_text())
    released = set()
    scheduled = set()

    def render_week(row):
        live = dates[int(row[1]) - 1] <= today

        def render_link(link):
            label, url = link.groups()
            url = url.strip("<>")
            if url.startswith(MATERIAL):
                if not (ROOT / url).is_file():
                    raise FileNotFoundError(url)
                scheduled.add(url)
                if live:
                    released.add(url)
            elif url.startswith("project/"):
                return link[0]
            if live:
                return link[0]
            return re.sub(r"\{span [^}]+\}`[^`]*`", "", label).strip()

        return LINK.sub(render_link, row[0]).rstrip()

    rendered = ROW.sub(render_week, text)
    if "panopto.com/" in ROW.sub("", text):
        raise ValueError("Place videos in a dated schedule row")
    toc = config["project"]["toc"]
    pages = set()
    for section in toc[:]:
        if "children" not in section:
            continue
        children = section["children"]
        for entry in children[:]:
            path = entry["file"]
            if path.startswith(MATERIAL):
                if path not in scheduled:
                    raise ValueError(f"Missing schedule link for {path}")
                if path not in released:
                    children.remove(entry)
                    continue
            pages.add(path)
        if not children:
            toc.remove(section)

    # The official syllabus is available even before classes begin.
    for _, target in LINK.findall(ROW.sub("", text)):
        path = target.strip("<>")
        if path.startswith("assets/pdf/") and path not in scheduled:
            released.add(path)

    destination.mkdir(parents=True, exist_ok=False)
    for folder in ("assets/css", "assets/img"):
        shutil.copytree(ROOT / folder, destination / folder, ignore=shutil.ignore_patterns(".DS_Store"))
    for path in pages | released:
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, target)
    (destination / "syllabus.md").write_text(rendered)
    (destination / "myst.yml").write_text(yaml.safe_dump(config, sort_keys=False))
    print(f"{today}: released {sum(d <= today for d in dates)} of {len(dates)} weeks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--as-of", type=date.fromisoformat, default=datetime.now(ZoneInfo("America/Detroit")).date())
    args = parser.parse_args()
    stage(args.destination, args.as_of)
