"""English educational excerpts for offline reading, using NASA's public news RSS.

Only the English narrative paragraphs of NASA's own science/news pages are used.
Keep the title, credit, source URL and use notice with each excerpt. No images,
captions, videos, guest posts or third-party republishing rights are included.
Whitespace and HTML formatting are normalised, and excerpts end at a paragraph
boundary. The NASA name is an attribution and does not imply endorsement.
Guidance: https://www.nasa.gov/nasa-brand-center/images-and-media/

A failed fetch yields fewer items (possibly none). The caller retains existing
packs and can draw from its published reading reserve. No API key is required.
"""
from __future__ import annotations

from html import unescape
from html.parser import HTMLParser
import logging
import re
import time
from http.client import HTTPException
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

_FEED = 'https://www.nasa.gov/feed/'
_USE = 'NASA educational use · text excerpt · https://www.nasa.gov/nasa-brand-center/images-and-media/'
_SIZE_LIMIT = 4_000_000
_URL = re.compile(
    r'https://(?:www|science)\.nasa\.gov/(?:missions|earth|aeronautics|science-research|'
    r'solar-system|open-science|humans-in-space|learning-resources|news-release|'
    r'get-involved/citizen-science|centers-and-facilities/(?:johnson|armstrong|ames))/'
    r'[A-Za-z0-9/_-]+'
)
_SKIP_TITLE = re.compile(
    r'^(?:I Am |La NASA|How to |NASA (?:Awards|Names|Invites|Seeks|Welcomes|Selects))'
    r'|status updates|frequently asked|press conference|media advisory|media accreditation|'
    r'how to watch|astronomy picture of the day|^APOD:|honor awards|\bpodcast\b|'
    r'\bDWU:|NASA Design Challenge', re.I
)
_BREAK = re.compile(
    r'^(?:NASA(?:’s)? Earth Observatory (?:image|map|video|animation|illustration|graphic|'
    r'photograph|story)|Astronaut photograph|Image credits?|Story by|Stay up.to.date|'
    r'For (?:more|additional) information|To learn more|Learn more|More information|'
    r'For (?:media|questions)|Media contacts?|For press|Click here|To find out more|'
    r'The following sections|The Roman telescope is managed|The James Webb Space Telescope is the|'
    r'The Hubble Space Telescope has been operating|Managed for NASA by Caltech|For related|'
    r'NASA[’\x27]s Earth Observatory is part|This page was originally|Read more|Visit https)', re.I
)
_SKIP = re.compile(
    r'^(?:Editor.s note|Updated |Read this release|Jump to|Image by|Credit:|By [A-Z]|'
    r'Photo by|Download |Figure \d|Watch |View larger|Listen to|Explore more|'
    r'View the full list|MASTER images by|Banner image caption:|'
    r'NASA\+|Explore the|Read the |Contact:|Tags:|Related Links|For details)', re.I
)
_RIGHTS = re.compile(
    r'©|all rights reserved|reprinted (?:with|from)|reproduced (?:with|from)|'
    r'republished (?:with|from)|used with permission|originally (?:appeared|published) '
    r'(?:at|by|in|on)|guest (?:article|post|author)|copyrighted (?:text|material)', re.I
)


class _Prose(HTMLParser):
    """Ignore embedded media, boilerplate and arbitrary HTML."""
    def __init__(self):
        super().__init__()
        self.paragraphs = []
        self.parts = None
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'figure', 'aside', 'nav', 'table', 'footer'):
            self.hidden += 1
        if self.hidden:
            return
        if tag == 'p':
            classes = (dict(attrs).get('class') or '').split()
            self.parts = [] if 'wp-block-paragraph' in classes else None
        elif tag == 'br':
            self.handle_data(' ')

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'figure', 'aside', 'nav', 'table', 'footer'):
            self.hidden = max(0, self.hidden - 1)
        if not self.hidden and tag == 'p' and self.parts is not None:
            line = ''.join(self.parts).replace('\u200b', '').replace('\xad', '')
            self.paragraphs.append(' '.join(line.split()))
            self.parts = None

    def handle_data(self, data):
        if self.parts is not None and not self.hidden:
            self.parts.append(data)


def _excerpt(body):
    parser = _Prose()
    parser.feed(body)
    parser.close()
    if any(_RIGHTS.search(p) for p in parser.paragraphs):
        return []
    result = []
    count = 0
    for line in parser.paragraphs:
        if _BREAK.search(line):
            break
        length = len(line.split())
        if (length < 6 or _SKIP.search(line) or '@' in line or 'http' in line
                or not re.search(r'[.?!][”’"\')]*$', line) or line in result):
            continue
        if count + length > 1000:
            break
        result.append(line)
        count += length
        if count >= 860:
            break
    text = ' '.join(result)
    if (count < 550 or len(result) < 6 or
            len(re.findall(r'\b(?:the|this|of|a|with|in|for|to)\b', text, re.I)) < count / 14):
        return []
    return result


def _parse_feed(data):
    if len(data) > _SIZE_LIMIT or b'<!DOCTYPE' in data.partition(b'<rss')[0].upper():
        raise ValueError('unexpected RSS document')
    root = ET.fromstring(data)
    for item in root.findall('./channel/item'):
        url = item.findtext('link', '').strip()
        title = ' '.join(unescape(item.findtext('title', '')).split())
        if not _URL.fullmatch(url) or not title or _SKIP_TITLE.search(title):
            continue
        author = ' '.join(item.findtext('{http://purl.org/dc/elements/1.1/}creator', '').split())
        if re.search('Jet Propulsion|Caltech|University|Association|Agency for|Foundation', author, re.I):
            continue
        body = item.findtext('{http://purl.org/rss/1.0/modules/content/}encoded', '')
        paras = _excerpt(body)
        if paras:
            source = 'NASA Science' if 'science.nasa.gov/' in url else 'NASA'
            if author and author != source:
                source += ' · ' + author
            yield dict(title=title, url=url, source=source, license=_USE, paragraphs=paras)


def _download(page, timeout):
    link = _FEED if page == 1 else _FEED + '?paged=' + str(page)
    agent = 'IELTSDailyStudy/1.0 (https://github.com/likeastaraugust-bit/ielts-daily)'
    with urlopen(Request(link, headers={'User-Agent': agent}), timeout=timeout) as response:
        return response.read(_SIZE_LIMIT + 1)


def fetch_articles(limit=6, exclude_urls=()):
    """Return up to limit new articles. Skip known URLs and duplicate headlines."""
    if limit <= 0:
        return []
    seen = set(exclude_urls)
    titles = set()
    articles = []
    errors = 0
    deadline = time.monotonic() + (100 if limit > 12 else 35)
    # Page 1 carries today's news. Vary the backlog so quiet days also pick up
    # older unseen stories without downloading the entire archive on every run.
    offset = 40 + int(time.time() // 86400) % 45 * 8
    pages = range(1, 93) if limit > 12 else [1, 2, 3, *range(offset, offset + 8), *range(4, 11)]
    for page in pages:
        remaining = deadline - time.monotonic()
        if remaining < 1:
            break
        try:
            rows = list(_parse_feed(_download(page, min(8, remaining))))
        except (OSError, HTTPException, ET.ParseError, UnicodeError, ValueError) as exc:
            logging.warning('Reading news page %d unavailable: %s', page, exc)
            errors += 1
            if errors >= 3:
                break
            continue
        for article in rows:
            link = article['url']
            headline = article['title'].casefold()
            if link not in seen and headline not in titles:
                articles.append(article)
                seen.add(link)
                titles.add(headline)
                if len(articles) >= limit:
                    return articles
    return articles
