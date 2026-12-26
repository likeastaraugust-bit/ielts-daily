"""Export the daily word list and study links. Python 3.8+, no dependencies."""
import argparse
import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path


def lesson(day):
    page = Path(__file__).resolve().parents[1] / 'assets/index.html'
    html = page.read_text(encoding='utf-8')
    rows = html.split('const lessons=`', 1)[1].split('`', 1)[0].splitlines()
    words, exams = [json.loads(html.split('const ' + key + '=', 1)[1].splitlines()[0])
                    for key in ('words', 'exams')]
    n = (day - date(2026, 12, 26)).days
    row = rows[n % len(rows)].split('|')
    vocab = [re.sub('^([a-z]+)', r'\1 ', words[(n*67+i) % len(words)]) for i in range(210)]
    return dict(date=day.isoformat(), study_page=page.as_uri(),
                listening='https://ielts.idp.com/about/ielts-familiarisation-tests',
                full_mock='https://takeielts.britishcouncil.org/prepare/ielts-free-practice-mock-tests/ielts-familiarisation-test',
                extra_listening_task_key_transcript=exams[n % len(exams)],
                reading=re.findall(r"https://(?:www.nationalgeographic.com|www.smithsonianmag.com|science.nasa.gov)/[^']+", html),
                topic=row[1], speaking_warmup=row[3], writing_discussion=row[6],
                vocabulary=[vocab[i:i+30] for i in range(0, 210, 30)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('day', nargs='?', type=date.fromisoformat, metavar='YYYY-MM-DD',
                        default=datetime.now(timezone(timedelta(hours=8))).date())
    print(json.dumps(lesson(parser.parse_args().day), ensure_ascii=False, indent=2))
