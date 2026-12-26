import unittest
from datetime import date, timedelta
from scripts.production import make_practice


class PracticeTests(unittest.TestCase):
    def test_calendar(self):
        recent, questions = [], set()
        for i in range(366):
            day = (date(2026, 12, 20) + timedelta(days=i)).isoformat()
            result = make_practice(day)
            self.assertEqual(result, make_practice(day))
            self.assertNotIn(result['topic'], recent[-29:])
            recent.append(result['topic'])
            s = result['speaking']
            self.assertEqual([len(s[k]) for k in ['p1', 'p3', 'expressions']], [8, 5, 3])
            self.assertEqual(len(s['p2']['points']), 4)
            self.assertTrue(30 <= len(s['example'].split()) <= 45)
            self.assertEqual(len(set(s['p1'] + s['p3'])), 13)
            self.assertTrue(all(q.endswith('?') for q in s['p1'] + s['p3']))
            w = result['writing']
            self.assertEqual(len(w['rows']), 4)
            for row in w['rows']:
                self.assertEqual(len(row), len(w['headers']))
                self.assertTrue(all(0 < int(n.rstrip('%')) < 100 for n in row[1:]))
            self.assertIn('150 words', w['task1'])
            self.assertIn('250 words', w['task2'])
            pair = (w['task2'], tuple(s['p1']))
            self.assertNotIn(pair, questions)
            questions.add(pair)

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            make_practice('2027-02-29')
