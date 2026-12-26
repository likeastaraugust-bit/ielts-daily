"""Offline tests. Run from the repository root with python -m unittest discover -s tests."""
import re
import unittest
from collections import Counter

from scripts.reading_questions import make_questions


def articles():
    # Original miniature science articles with contrasting data and vocabulary.
    themes = [
        ('turtles', 'beaches', 'hatchlings', 'sand', 'tide', 'shells', 'reptiles'),
        ('orchids', 'meadows', 'seedlings', 'soil', 'rain', 'roots', 'flowers'),
        ('salmon', 'rivers', 'juveniles', 'gravel', 'current', 'scales', 'fish'),
    ]
    output = []
    for animal, site, young, surface, water, part, category in themes:
        output.append({'title': animal, 'paragraphs': [
            f'Each summer a group of volunteers counts {animal} at several locations in the region. '
            f'Their records of {category} provide evidence of a gradual shift in local conditions. '
            f'Dr. Lee measured the temperature of the {surface} for six consecutive weeks. '
            f'Only twice did she record a reading below 12.5 degrees near the {site}.',
            f'The earliest stages of development leave {young} especially vulnerable to sharp temperature changes. '
            f'Cloudy weather brought unexpected benefits to the {animal} during an unusually warm spring. '
            f'The volunteers compared the growth of {part} in the shade with growth in direct sunlight. '
            f'They photographed the {young} at regular intervals with a waterproof digital camera. '
            f'Repeated observations near the {site} helped the volunteers test their predictions.',
            f'One factor in the survival of {animal} was the strength of the {water}. '
            f'In the following months, the {site} experienced a series of powerful storms. '
            f'An independent laboratory examined samples of {surface} from the southern survey area. '
            f'Dr. Lane reported that the {part} had developed unusual markings.',
            f'The field station now receives detailed maps of the {site} from a local agency. '
            f'These maps show the distribution of {category} across three different regions. '
            f'Analysis of their seasonal patterns informs conservation efforts for the {animal}. '
            f'The project plans to observe twice as many {young} over the next four seasons. '
            f'The observed changes in {part} are the subject of a second investigation.'
        ]})
    return output


class ReadingTests(unittest.TestCase):
    def test_quantity_order_and_coverage(self):
        qs = make_questions(articles(), '2026-12-28')
        self.assertEqual([q['passage'] for q in qs], [1]*13 + [2]*13 + [3]*14)
        self.assertEqual(len({q['prompt'].lower() for q in qs}), 40)
        self.assertEqual({q['type'] for q in qs}, {'段落匹配', '句尾配对', '句子填空', '单项选择'})
        for p in range(1, 4):
            items = [q for q in qs if q['passage'] == p]
            self.assertEqual({q['paragraph'] for q in items}, {1, 2, 3, 4})
            self.assertEqual(len({q['evidence'] for q in items}), len(items))

    def test_all_answer_keys_have_evidence(self):
        texts = articles()
        for seed in ['2026-12-28', '2026-12-29', '2027-01-15']:
            for item in make_questions(texts, seed):
                paras = texts[item['passage']-1]['paragraphs']
                prompt, key, quote = (item[k] for k in ('prompt', 'answer', 'evidence'))
                self.assertIn(quote, paras[item['paragraph']-1])
                self.assertLessEqual(len(quote), 230)
                self.assertIsInstance(key, str)
                if item['type'] == '段落匹配':
                    terms = re.findall('“([^”]+)”', prompt)
                    self.assertEqual(len(terms), 2)
                    positions = [str(i) for i, line in enumerate(paras, 1)
                                 if all(re.search(r'\b'+word+r'\b', line, re.I) for word in terms)]
                    self.assertEqual([key], positions)
                    continue
                if item['type'] == '句子填空':
                    self.assertRegex(key, '^[a-zA-Z]{4,22}$')
                    self.assertEqual(quote, prompt.splitlines()[1].replace('____', key))
                    self.assertNotRegex(prompt.splitlines()[1].lower(), r'\b'+key.lower()+r'\b')
                    continue
                _, stem, *opts = prompt.splitlines()
                self.assertEqual([opt[:3] for opt in opts], ['A. ', 'B. ', 'C. '])
                self.assertEqual(len(set(opt[3:] for opt in opts)), 3)
                if item['type'] == '句尾配对':
                    choices = [stem[:-1] + opt[3:] for opt in opts]
                else:
                    choices = [stem.replace('____', opt[3:]) for opt in opts]
                self.assertEqual(choices['ABC'.index(key)], quote)
                self.assertEqual([c for c in choices if c in ' '.join(paras)], [quote])

    def test_stable_generation_and_different_days(self):
        a = make_questions(articles(), '2027-01-01')
        self.assertEqual(a, make_questions(articles(), '2027-01-01'))
        b = make_questions(articles(), '2027-01-02')
        self.assertNotEqual({q['prompt'] for q in a}, {q['prompt'] for q in b})

    def test_single_paragraph_does_not_give_away_matching_answers(self):
        texts = [{'paragraphs': [' '.join(t['paragraphs'])]} for t in articles()]
        qs = make_questions(texts, '2027-01-03')
        self.assertEqual(Counter(q['passage'] for q in qs), {1: 13, 2: 13, 3: 14})
        self.assertNotIn('段落匹配', [q['type'] for q in qs])

    def test_too_little_source_is_rejected(self):
        for paragraphs in [[], ['The weather report.'], ['He was here and they were there.']*20]:
            with self.assertRaisesRegex(ValueError, 'Passage 1'):
                make_questions([{'paragraphs': paragraphs}]*3, '2027-01-01')
        with self.assertRaisesRegex(ValueError, 'three'):
            make_questions(articles()[:2], '2027-01-01')


if __name__ == '__main__':
    unittest.main()
