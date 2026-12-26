"""Export IELTS Daily by study date, chapter or unit. Python 3.8+, standard library."""
import argparse
import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

PAGE = Path(__file__).resolve().parents[1] / "assets/index.html"
FIRST_DAY = date(2026, 12, 26)


def data(html, name):
    return json.loads(html.split("const " + name + "=", 1)[1].splitlines()[0])


def vocabulary(units):
    """The first four fields are always present. A fifth lists other contexts."""
    result = []
    for chapter, unit, words in units:
        entries = []
        for word, pos, meaning, example, *more in words:
            other = [dict(scene=s, pos=p, meaning=m, example=e)
                     for s, p, m, e in (more[0] if more else [])]
            entries.append(dict(word=word, pos=pos, meaning=meaning,
                                example=example, other_contexts=other))
        result.append(dict(chapter=chapter, scene=unit, entries=entries))
    return result


def lesson(day, scene=None, listing=False):
    html = PAGE.read_text(encoding="utf-8")
    units = data(html, "lexicon")
    if listing or scene:
        units += data(html, "supplement")
    if listing:
        chapters = {}
        for chapter, title, entries in units:
            chapters.setdefault(chapter, {})[title] = len(entries)
        return chapters
    if scene:
        selected = [u for u in units if scene.strip() in u[:2]]
        if not selected:
            raise ValueError("没有这个主题或场景。用 --list 查看准确名称。")
        return dict(vocabulary=vocabulary(selected))
    rows = html.split('const lessons=`', 1)[1].split('`', 1)[0].splitlines()
    exams = data(html, "exams")
    n = (day - FIRST_DAY).days
    row = rows[n % len(rows)].split('|')
    cycle_day = n % 12
    groups = vocabulary(units[5 * cycle_day:5 * (cycle_day + 1)])
    return dict(date=day.isoformat(), study_page=PAGE.as_uri(),
                listening='https://ielts.idp.com/about/ielts-familiarisation-tests',
                full_mock='https://takeielts.britishcouncil.org/prepare/ielts-free-practice-mock-tests/ielts-familiarisation-test',
                extra_listening_task_key_transcript=exams[n % len(exams)],
                reading=re.findall(r"https://(?:www.nationalgeographic.com|www.smithsonianmag.com|science.nasa.gov)/[^']+", html),
                topic=row[1], speaking_warmup=row[3], writing_discussion=row[6],
                vocabulary_day=cycle_day + 1, vocabulary=groups)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('day', nargs='?', type=date.fromisoformat, metavar='YYYY-MM-DD',
                        default=datetime.now(timezone(timedelta(hours=8))).date())
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--list', action='store_true', help='列出所有主题及细分场景')
    options.add_argument('--scene', metavar='名称', help='导出指定主题或细分场景')
    args = parser.parse_args()
    try:
        result = lesson(args.day, args.scene, args.list)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))
