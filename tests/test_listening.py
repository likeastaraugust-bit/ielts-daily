"""Offline checks for the generated listening scripts."""
from datetime import date, timedelta
import re
import unittest

from scripts.listening import make_listening


class ListeningTests(unittest.TestCase):
    def test_reproducible_daily_sets(self):
        first = date(2026, 12, 26)
        self.assertEqual(make_listening(str(first)), make_listening(str(first)))
        sets = [make_listening(str(first + timedelta(days=n))) for n in range(15)]
        for p in range(4):
            self.assertEqual(len({s[p]['title'] for s in sets}), 15)
            self.assertEqual(len({s[p]['script'] for s in sets}), 15)
            for earlier, later in zip(sets, sets[1:]):
                changed = sum(a != b for (_, a), (_, b) in zip(earlier[p]['items'], later[p]['items']))
                self.assertGreaterEqual(changed, 3)

    def test_year_of_keys_order_and_structure(self):
        first = date(2026, 12, 26)
        for n in range(365):
            sections = make_listening(str(first + timedelta(days=n)))
            self.assertEqual(len(sections), 4)
            for part, section in enumerate(sections, 1):
                text = section['script']
                self.assertGreater(len(text.split()), 170)
                self.assertNotIn('[', text)
                self.assertNotIn(']', text)
                if part in (1, 3):
                    self.assertTrue(all(line.startswith(('A: ', 'B: ')) for line in text.splitlines()))
                    self.assertIn('A: ', text)
                    self.assertIn('B: ', text)
                else:
                    self.assertNotRegex(text, r'(?m)^[AB]: ')
                self.assertEqual(len(section['items']), 10)
                self.assertEqual(len({q for q, _ in section['items']}), 10)
                pos = -1
                words = list(re.finditer(r"[A-Za-zÀ-ž]+", text))
                for item in section['items']:
                    self.assertIsInstance(item, list)
                    q, answer = item
                    self.assertEqual(q.count('___'), 1)
                    self.assertNotRegex(q.lower(), r'\b' + answer.lower() + r'\b')
                    found = [m for m in words if m.group().casefold() == answer.casefold()]
                    self.assertEqual(len(found), 1, answer)
                    self.assertEqual(found[0].group(), answer)
                    self.assertGreater(found[0].start(), pos)
                    pos = found[0].start()


if __name__ == '__main__':
    unittest.main()
