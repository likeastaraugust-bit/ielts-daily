"""Integration tests with the real reserve and no external network or output paths."""
from contextlib import redirect_stdout
from datetime import date, timedelta
import hashlib
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from scripts import build_daily as daily


def files(target):
    return {path.name: path.read_bytes() for path in target.glob('*.json')}


def generate(today, target, fetch, reserve=daily.RESERVE):
    with patch.dict(os.environ, GITHUB_STEP_SUMMARY=''), redirect_stdout(io.StringIO()):
        return daily.build(today, target=target, fetch=fetch, reserve=reserve)


class BuildDailyTests(unittest.TestCase):
    today = date(2026, 12, 26)
    tomorrow = today + timedelta(days=1)
    next_pack = (today + timedelta(days=daily.FORWARD + 1)).isoformat()

    @classmethod
    def setUpClass(cls):
        # Run the full cold start once. Each test gets a private copy of the result.
        cls.offline = Mock(side_effect=OSError('offline'))
        with TemporaryDirectory() as temp:
            cls.manifest = generate(cls.today, Path(temp), cls.offline)
            cls.initial = files(Path(temp))
        cls.seen = [a for d in cls.manifest['days']
                    for a in json.loads(cls.initial[d['date'] + '.json'])['articles']]
        urls = {a['url'] for a in cls.seen}
        cls.unseen = [a for a in json.loads(daily.RESERVE.read_bytes()) if a['url'] not in urls]

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.reserve = Path(temp.name) / 'reserve.json'
        self.folder = Path(temp.name) / 'packs'
        self.folder.mkdir()
        for name, body in self.initial.items():
            (self.folder / name).write_bytes(body)

    def next_day(self, fetch, reserve=daily.RESERVE):
        manifest = generate(self.tomorrow, self.folder, fetch, reserve)
        self.assertEqual(manifest['through'], self.next_pack)
        return json.loads((self.folder / (self.next_pack + '.json')).read_bytes())

    def test_offline_start(self):
        self.offline.assert_called_once()
        self.assertEqual(len(self.manifest['days']), 16)
        self.assertEqual(len({a['url'] for a in self.seen}), 48)
        for i, item in enumerate(self.manifest['days']):
            self.assertEqual(item['date'], (self.today + timedelta(days=i)).isoformat())
            content = self.initial[item['date'] + '.json']
            self.assertEqual(item['sha256'], hashlib.sha256(content).hexdigest())
            pack = json.loads(content)
            self.assertEqual((pack['fresh'], pack['reused']), (0, 0))
            self.assertEqual(len(pack['questions']), 40)

    def test_no_change_no_feed_request(self):
        feed = Mock()
        self.assertEqual(generate(self.today, self.folder, feed), self.manifest)
        feed.assert_not_called()
        self.assertEqual(files(self.folder), self.initial)

    def test_new_day_uses_feed_and_preserves_cached_packs(self):
        feed = Mock(return_value=[self.seen[0], *self.unseen[:3]])
        pack = self.next_day(feed)
        feed.assert_called_once()
        self.assertEqual(set(feed.call_args.kwargs['exclude_urls']), {a['url'] for a in self.seen})
        self.assertEqual(pack['fresh'], 3)
        self.assertEqual(pack['articles'], self.unseen[:3])
        after = files(self.folder)
        for name, body in self.initial.items():
            if name != 'manifest.json':
                self.assertEqual(after[name], body)

    def test_rolling_review_and_expiry(self):
        # Limit the reserve so that only the oldest articles can be reused.
        self.reserve.write_bytes(daily.encoded(self.seen))
        pack = self.next_day(lambda **kw: [], self.reserve)
        self.assertEqual(pack['reused'], 3)
        self.assertEqual({a['url'] for a in pack['articles']}, {a['url'] for a in self.seen[:3]})
        later = self.today + timedelta(days=15)
        manifest = generate(later, self.folder, lambda **kw: [], self.reserve)
        self.assertFalse((self.folder / f'{self.today}.json').exists())
        self.assertEqual(len(manifest['days']), 30)
        last_seen = {}
        for day in manifest['days']:
            stamp = date.fromisoformat(day['date'])
            pack = json.loads((self.folder / (day['date'] + '.json')).read_bytes())
            for article in pack['articles']:
                url = article['url']
                if url in last_seen:
                    self.assertGreater((stamp - last_seen[url]).days, 14)
                last_seen[url] = stamp

    def test_invalid_and_unusable_material_is_replaced(self):
        bad = dict(self.unseen[3], paragraphs=['the ' * 600])
        feed = Mock(return_value=[None, {}, dict(bad, url='file:///tmp/bad'),
                                  dict(bad, paragraphs=['Too short.']), bad, *self.unseen[:3]])
        pack = self.next_day(feed)
        self.assertEqual(pack['articles'], self.unseen[:3])
        self.assertEqual(pack['fresh'], 3)

    def test_duplicate_questions_are_replaced(self):
        original = daily.make_questions
        bad = self.unseen[3]

        def duplicate(articles, day):
            qs = original(articles, day)
            if bad in articles:
                qs[1]['prompt'] = '  ' + qs[0]['prompt'].upper() + '  '
            return qs

        feed = Mock(return_value=[self.unseen[0], bad, *self.unseen[1:3]])
        with patch.object(daily, 'make_questions', duplicate):
            pack = self.next_day(feed)
        self.assertEqual(pack['articles'], self.unseen[:3])
        self.assertEqual(len({q['prompt'] for q in pack['questions']}), 40)

    def test_exhaustion_keeps_last_good_batch(self):
        self.reserve.write_bytes(b'[]')
        with self.assertRaisesRegex(ValueError, 'Insufficient distinct material'):
            generate(self.today + timedelta(days=2), self.folder,
                     lambda **kw: self.unseen[:3], self.reserve)
        self.assertEqual(files(self.folder), self.initial)
