"""Deterministic, extractive practice questions for three English passages.

Every key has an exact textual witness. These exercises train scanning, locating
evidence and close reading. They do not attempt to infer claims or invent
True/False labels from the absence of a string.
"""
from __future__ import annotations

import random
import re
from collections import Counter, defaultdict
from itertools import combinations


_WORD = re.compile(r"[^\W\d_]+(?:['’\-][^\W\d_]+)*|\d+(?:[.,]\d+)*")
_BOUNDARY = re.compile(r"""(?<=[.!?])\s+(?=[“"‘'A-Z0-9])""")
_ABBR = re.compile(r"(?i)(?:\b[A-Z]|\b(?:prof|dr|mr|mrs|ms|st|mt|etc|fig|approx|vs|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec))\.$")
# Exclude filler, auxiliary verbs, reporting verbs and article boilerplate.
_STOP = frozenset("""
about above across after again against almost along already also although always among
another around asked away back because been before began being below between both
brief came called come could comes continues control copyright credit credits
despite does doing done down during each early even ever every example except
first from further gave give given gives going good great have having help helped
here high however image images into including includes include inside just keep
known large last later least less like likely little long look made make makes
many might more most much must name near nearly need never next often once only
other others over part past people photo read really researchers said same says
second several show shown shows since small some something sometimes still such
take taken than that their them then there these they this those though three
through throughout thus time times today together took under until upon used using
very want well went were what when where whether which while will with within
without work world would year years your found study studies according team
research scientist scientists enough alongside along began become became
changing change changes making administration subscribe observatory department university colleges
center centre national international institution institute management chairman launched image data
month months being based following while example until around NASA
""".lower().split())


def _sentences(paragraph):
    """Keep evidence as literal substrings, including the punctuation in numbers."""
    start = 0
    for boundary in _BOUNDARY.finditer(paragraph):
        end = boundary.start()
        if not _ABBR.search(paragraph[max(0, end - 12):end]):
            yield paragraph[start:end].strip()
            start = boundary.end()
    yield paragraph[start:].strip()


def _texts(paragraphs):
    for p, paragraph in enumerate(paragraphs, 1):
        for line in _sentences(paragraph):
            if line.startswith(('Stay up-to-date','Subscribe to','NASA Earth Observatory images by',
                                'NASA Earth Observatory animation by','Astronaut photograph ISS')):
                continue
            if re.search(r'https?://|www\.|@|[<>\[\]{}]|___', line):
                continue
            words = list(_WORD.finditer(line))
            if len(words) < 7:
                continue
            # Break long passages into independent windows, never across paragraph boundaries.
            pieces = 1 if len(line) <= 230 else max(2, (len(words) + 27) // 28)
            for i in range(pieces):
                a, b = len(words) * i // pieces, len(words) * (i + 1) // pieces
                text = line[words[a].start() if a else 0:words[b-1].end() if b < len(words) else None]
                if len(text) > 230 or len(text) < 30 or "\n" in text:
                    continue
                yield p, text, list(_WORD.finditer(text))


def _candidate(token):
    """Prefer concrete terms, rather than verbs, pronouns or arbitrary fragments."""
    return (4 <= len(token) <= 22 and token.isascii() and token.isalpha()
            and token.lower() not in _STOP and not token.lower().endswith('ly'))


def _rank(word, counts):
    base = word.lower()
    return (min(len(word), 10) / 5 + min(counts[base], 3) / 2
            + (1 if base.endswith(('tion', 'ity', 'ment', 'ance', 'ence', 'ology', 'ism', 'ics')) else 0)
            - (1 if base.endswith(('ing', 'ed')) else 0))


def _options(answer, distractors, rng):
    others = rng.sample(list(dict.fromkeys(distractors)), 2)
    slot = rng.randrange(3)
    others.insert(slot, answer)
    return '\n'.join(f'{letter}. {word}' for letter, word in zip('ABC', others)), 'ABC'[slot]


def _paragraph_items(paragraphs, texts, counts, rng):
    """Prefer clues whose intersection, rather than a lone expression, is unique."""
    locations = defaultdict(set)
    for i, para in enumerate(paragraphs, 1):
        for word in _WORD.findall(para.lower()):
            locations[word].add(i)
    if len(paragraphs) < 3:
        return
    for p, text, tokens in texts:
        important = [m for m in tokens if _candidate(m.group())]
        pairs = []
        for a, b in combinations(important, 2):
            one, two = a.group().lower(), b.group().lower()
            if one == two or b.start() - a.end() < 6 or one[:5] == two[:5]:
                continue
            if locations[one] & locations[two] != {p}:
                continue
            weight = _rank(one, counts) + _rank(two, counts) + rng.random()
            weight += (len(locations[one]) > 1) + (len(locations[two]) > 1)
            pairs.append((weight, a, b))
        if pairs:
            score, a, b = max(pairs, key=lambda pair: pair[0])
            prompt = (f'Which paragraph mentions both “{a.group()}” and “{b.group()}”? '
                      'Write the paragraph number.')
            yield score, p, text, prompt, str(p)


def _endings(texts, rng):
    """Match exact sentence endings using genuine alternatives of comparable length."""
    pool = []
    for p, text, tokens in texts:
        if not re.fullmatch(r'[A-Z][^“”"()]+[.?!]', text) or len(tokens) < 11:
            continue
        cuts = [i for i in range(max(6, len(tokens)-9), len(tokens)-3)
                if tokens[i].group().lower() in
                ('for', 'from', 'in', 'to', 'at', 'with', 'by', 'on', 'through', 'during', 'of', 'that', 'as')]
        if not cuts:
            continue
        cut = tokens[rng.choice(cuts)].start()
        pool.append((p, text, text[:cut].rstrip(), text[cut:]))
    for p, text, start, end in pool:
        if sum(prefix == start for _, _, prefix, _ in pool) != 1:
            continue
        choices = [tail for _, _, _, tail in pool if tail != end]
        close = [s for s in choices if s.split()[0] == end.split()[0]]
        if len(set(choices)) < 2:
            continue
        same = len(set(close)) >= 2
        opts, answer = _options(end, close if same else choices, rng)
        prompt = f'Choose the ending that completes the exact sentence in the passage.\n{start} …\n{opts}'
        yield rng.random() + 2 * same, p, text, prompt, answer


def _passage(article, number, quota, rng, used_prompts):
    paragraphs = article['paragraphs']
    texts = list(_texts(paragraphs))
    tokens = [w for para in paragraphs for w in _WORD.findall(para)]
    counts = Counter(w.lower() for w in tokens)
    names = list(dict.fromkeys(w for w in tokens if _candidate(w)))
    all_text = ' '.join(paragraphs).lower()
    chosen, used_texts, used_words = [], set(), set()
    par_usage = Counter()

    def add(kind, p, quote, prompt, answer):
        if prompt.lower() in used_prompts or len(chosen) >= quota:
            return False
        used_prompts.add(prompt.lower())
        used_texts.add(quote)
        par_usage[p] += 1
        chosen.append(dict(passage=number, type=kind, prompt=prompt,
                           answer=answer, paragraph=p, evidence=quote))
        return True

    matched = set()
    for _, p, quote, prompt, answer in sorted(
            _paragraph_items(paragraphs, texts, counts, rng), reverse=True):
        if p not in matched and quote not in used_texts and add('段落匹配', p, quote, prompt, answer):
            matched.add(p)
        if len(matched) == 3:
            break

    pairs = 0
    for _, p, quote, prompt, answer in sorted(_endings(texts, rng), reverse=True):
        if quote not in used_texts and add('句尾配对', p, quote, prompt, answer):
            pairs += 1
        if pairs == 2:
            break

    # Reserve short, unambiguous contexts and keep one gap per extract if possible.
    candidates = []
    for p, quote, matches in texts:
        for i, token in enumerate(matches):
            word = token.group()
            if i < 2 or i >= len(matches)-1 or not _candidate(word):
                continue
            if quote.lower().count(word.lower()) > 1:
                continue
            left, right = quote[:token.start()], quote[token.end():]
            if left[-1] in "'’-" or right[:1] in ("'", "’", "-"):
                continue
            weight = _rank(word, counts) + rng.random() - 1.8 * (not word.islower()) + min(i, len(matches)-i-1, 4) / 3
            candidates.append((weight, p, quote, word, left, right))

    # Spread questions across paragraphs. A shorter text can support a second,
    # distinct gap as a fallback. Never make up an ungrounded answer.
    singles = 0
    for limit in (1, 2, 3):
        while len(chosen) < quota:
            best = max((c for c in candidates if c[3].lower() not in used_words
                        and (limit > 1 or c[2] not in used_texts)
                        and sum(it['evidence'] == c[2] for it in chosen) < limit),
                       key=lambda c: c[0] - 1.4 * par_usage[c[1]], default=None)
            if not best:
                break
            _, p, quote, word, left, right = best
            used_words.add(word.lower())
            sentence = left + '____' + right
            # The surrounding context must point to exactly one passage location.
            if all_text.count(left.lower()) > 1:
                template = re.escape(left.lower()) + r"[a-zA-Z'’\-]+" + re.escape(right.lower())
                if len(set(re.findall(template, all_text))) != 1:
                    continue
            if singles < 3 and word.islower():
                alternatives = [w for w in names if w.islower() and w not in quote.lower()
                                and w.endswith('s') == word.endswith('s')
                                and w.endswith('ing') == word.endswith('ing')
                                and w.endswith('ed') == word.endswith('ed')]
                if len(alternatives) >= 2:
                    opts, answer = _options(word, alternatives, rng)
                    prompt = f'Which word completes the extract?\n{sentence}\n{opts}'
                    if add('单项选择', p, quote, prompt, answer):
                        singles += 1
                    continue
            add('句子填空', p, quote, 'Complete the extract with ONE WORD from the passage.\n' + sentence, word)
    if len(chosen) != quota:
        raise ValueError(f'Passage {number} has too few unambiguous text extracts for {quota} questions')
    # Keep matching out of source order; follow the passage for completion tasks.
    return chosen[:len(matched)] + sorted(chosen[len(matched):], key=lambda q: (
        q['paragraph'], paragraphs[q['paragraph']-1].find(q['evidence'])))


def make_questions(articles, seed):
    """Return 13, 13, 14 exercises, with one-based passage and paragraph numbers."""
    if len(articles) != 3:
        raise ValueError('Exactly three English passages are required')
    used = set()
    return [q for i, article in enumerate(articles, 1)
            for q in _passage(article, i, 14 if i == 3 else 13,
                              random.Random(f'{seed}-{i}'), used)]
