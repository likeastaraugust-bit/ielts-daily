"""Generate an immutable rolling collection of study dates. No credentials required."""
from __future__ import annotations
from datetime import date, datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
import random
import re
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

if __package__:
    from .production import make_practice
    from .reading_questions import make_questions
    from .reading_feed import fetch_articles
    from .listening import make_listening
else:
    from production import make_practice
    from reading_questions import make_questions
    from reading_feed import fetch_articles
    from listening import make_listening

BASE = Path(__file__).resolve().parents[1]
TARGET = BASE / 'docs/packs'
RESERVE = BASE / 'scripts/reserve.json'
# A spare day covers the interval before the next scheduled run.
FORWARD, BACK = 15, 14
EPOCH = date(2026, 12, 26)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, separators=(',', ':'), allow_nan=False)+'\n').encode()


def validate_article(a):
    require(all(isinstance(a.get(k), str) and a[k].strip() for k in ('title','url','source','license')), 'Missing source')
    u=urlparse(a['url'])
    require(u.scheme=='https' and u.hostname and not u.username, 'Bad article URL')
    require(isinstance(a['paragraphs'],list) and all(isinstance(p,str) and p.strip() for p in a['paragraphs']), 'Empty paragraph')
    size=len(' '.join(a['paragraphs']).split())
    require(300<=size<=2500, f'Article length {size}')


def validate_reading(articles, qs):
    require(len(articles)==len({a['url'] for a in articles})==3,'Three different articles required')
    for a in articles:
        validate_article(a)
    require([q['passage'] for q in qs]==[1]*13+[2]*13+[3]*14, 'Reading split')
    for q in qs:
        require(1<=q['paragraph']<=len(articles[q['passage']-1]['paragraphs']),'Bad evidence pointer')
        require(all(isinstance(q[k], str) and q[k].strip() for k in ('type','prompt','answer','evidence')), 'Empty question field')
    require(len({' '.join(q['prompt'].casefold().split()) for q in qs})==40, 'Duplicate prompt')


def validate(pack, day):
    require(pack['date']==day and pack['schema']==1,'Wrong date or schema')
    validate_reading(pack['articles'], pack['questions'])
    s=pack['speaking']
    require(len(s['p1'])>=8 and len(s['p2']['points'])==4 and s['p2']['topic'] and len(s['p3'])>=5 and s['example'] and s['expressions'], 'Speaking required')
    w=pack['writing']
    require(w['task1'] and w['task2'] and w['tips'] and w['rows'] and all(len(row)==len(w['headers']) for row in w['rows']), 'Writing required')
    require(len(pack['listening'])==4,'Need four listening parts')
    for p in pack['listening']:
        require(len(p['items'])==10 and len(p['script'])>150, 'Missing listening items')
        for prompt,answer in p['items']:
            require(prompt and answer.casefold() in p['script'].casefold(), 'Answer absent from listening text')
    require(len(pack['units'])==5 and max(pack['units'])<60, 'Vocabulary required')
    require(len(encoded(pack))<450000,'Unexpected payload size')


def lexicon():
    html=(BASE/'docs/index.html').read_text()
    vocab=json.loads(html.split('const lexicon=',1)[1].splitlines()[0])
    require(len(vocab)==60 and all(len(row[2])==42 for row in vocab),'Vocabulary source changed')
    return {entry[0].lower():entry[:3] for _,_,words in vocab for entry in words}


def context_words(articles, vocab):
    # Attach source-specific examples of words from the existing bilingual lexicon.
    seen=set()
    out=[]
    for n,article in enumerate(articles,1):
        examples={}
        for k,p in enumerate(article['paragraphs'],1):
            for sentence in re.split(r'(?<=[.!?])\s+',p):
                if not 40<=len(sentence)<=240:
                    continue
                for word in re.findall(r"\b[a-z]{5,}\b",sentence.lower()):
                    if word in vocab and word not in seen:
                        examples.setdefault(word,[*vocab[word],sentence,n,k])
        for key in sorted(examples,key=len,reverse=True)[:5]:
            out.append(examples[key])
            seen.add(key)
    return out


def unique_articles(candidates, used):
    chosen=[]
    for a in candidates:
        try:
            validate_article(a)
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
        if a['url'] in used or a['title'].casefold() in used:
            continue
        used.update((a['url'],a['title'].casefold()))
        chosen.append(a)
    return chosen


def select_reading(day, pending, bank, existing):
    """Consume only usable material, favouring new articles over the reserve.

    Try replacing each of the three articles separately before retiring a bad
    batch. A bad feed entry therefore cannot exhaust all the good candidates
    by remaining in the same trial set indefinitely.
    """
    last_seen = {key: d for d in sorted(existing) for a in existing[d]['articles']
                 for key in (a['url'], a['title'].casefold())}
    cutoff = (date.fromisoformat(day) - timedelta(days=BACK)).isoformat()

    def seen_at(a):
        return max(last_seen.get(a['url'], ''), last_seen.get(a['title'].casefold(), ''))

    # Articles already counted as fresh or unused cannot enter the review pool.
    review = [('review', a) for a in sorted(bank, key=seen_at)
              if '' < seen_at(a) < cutoff]
    while len(pending) + len(review) >= 3:
        candidates = (pending + review)[:4]
        for skip in ([3, 0, 1, 2] if len(candidates) == 4 else [3]):
            trial = [item for i, item in enumerate(candidates) if i != skip]
            selected = [a for _, a in trial]
            try:
                questions = make_questions(selected, day)
                validate_reading(selected, questions)
            except (ValueError, TypeError, IndexError, KeyError, AttributeError):
                if skip == 3:
                    print(f'::warning::{day} could not produce 40 distinct questions. Trying alternate material.')
                continue
            # On replacement discard the bad item, not just the successful three.
            del pending[:3 if skip == 3 else 4]
            live = sum(origin == 'fresh' for origin, _ in trial)
            reused = sum(origin == 'review' for origin, _ in trial)
            return selected, questions, live, reused
        # Multiple poor candidates. Keep the fourth as the start of a new trial.
        drop_review = max(0, 3 - len(pending))
        del pending[:3]
        del review[:drop_review]
    raise ValueError('Insufficient distinct material: keep the last good deployment')


def build(today, target=TARGET, reserve=RESERVE, fetch=fetch_articles):
    target.mkdir(parents=True,exist_ok=True)
    cutoff=today-timedelta(days=BACK)
    dates=[(today+timedelta(days=i)).isoformat() for i in range(FORWARD+1)]
    existing={}
    previous=target/'manifest.json'
    for path in sorted(target.glob('????-??-??.json')):
        if date.fromisoformat(path.stem)<cutoff:
            continue
        pack=json.loads(path.read_bytes())
        validate(pack,path.stem)
        existing[path.stem]=pack
    missing=[d for d in dates if d not in existing]
    used=set()
    for pack in existing.values():
        for a in pack['articles']:
            used.update((a['url'],a['title'].casefold()))
    bank=unique_articles(json.loads(reserve.read_bytes()), set())
    rng=random.Random(today.isoformat())
    rng.shuffle(bank)
    fresh=[]
    if missing:
        try:
            fresh=unique_articles(fetch(limit=max(6,len(missing)*3),exclude_urls=tuple(sorted(x for x in used if x.startswith('https://')))),used)
        except Exception as error:
            print(f'::warning::Could not refresh article feed ({type(error).__name__}), trying reserve.')
    pending=[('fresh', a) for a in fresh] + [('reserve', a) for a in unique_articles(bank,used)]
    vocab=lexicon()
    staged={}
    for day in missing:
        selected, questions, live, reused = select_reading(day, pending, bank, existing)
        offset=((date.fromisoformat(day)-EPOCH).days%12)*5
        pack=dict(schema=1,date=day,articles=selected,questions=questions,
                  units=list(range(offset,offset+5)),context=context_words(selected,vocab),
                  listening=make_listening(day),fresh=live,reused=reused,**make_practice(day))
        validate(pack,day)
        existing[day]=pack
        staged[day]=encoded(pack)
        print(f'{day} | {pack["topic"]} | fresh {live}, reserve {3-live}, review {reused}')
    for d in dates:
        require(d in existing,'Coverage incomplete')
    require(len({existing[d]['writing']['task2'] for d in dates})==len(dates),'Repeated Task 2')
    require(len({existing[d]['speaking']['p2']['topic'] for d in dates})==len(dates),'Repeated speaking cue')
    manifest={'schema':1,'asOf':today.isoformat(),'through':dates[-1],'days':[]}
    for d in sorted(existing):
        if d>dates[-1]:
            continue
        b=staged[d] if d in staged else (target/(d+'.json')).read_bytes()
        manifest['days'].append(dict(date=d,topic=existing[d]['topic'],sha256=hashlib.sha256(b).hexdigest()))
    # No changes reach the published directory before the whole batch validates.
    for d,b in staged.items():
        (target/(d+'.json')).write_bytes(b)
    for path in target.glob('????-??-??.json'):
        if date.fromisoformat(path.stem)<cutoff:
            path.unlink()
    payload = encoded(manifest)
    if not previous.exists() or previous.read_bytes() != payload:
        previous.write_bytes(payload)
    count=sum(existing[d]['fresh'] for d in missing)
    msg=f"Shanghai {today}: {len(missing)} new dates, {count} newly fetched articles. Ready through {dates[-1]}."
    if missing and not count:
        print('::warning::Daily practice used the offline article reserve.')
    print(msg)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as summary:
            print(msg,file=summary)
    return manifest


if __name__=='__main__':
    build(datetime.now(ZoneInfo('Asia/Shanghai')).date())
