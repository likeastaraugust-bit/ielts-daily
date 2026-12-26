"""Offline RSS fixtures for the daily reading importer."""
import unittest
from unittest.mock import patch

from scripts import reading_feed as feed


def paragraph(text):
    return f'<p class="wp-block-paragraph">{text}</p>'


PROSE = ''.join(paragraph(
    f'In year {year}, researchers measured the depth of a lake surrounded by forest. '
    'Samples of <em>water</em> from the shore and the middle of the lake were collected. '
    'The team spent several days analysing the results before presenting a report to the community. '
    'In the autumn a second group of scientists returned to the lake to monitor changes in the water level.'
) for year in range(2000, 2010))


def item(slug='lake', title='Lakes &amp; rivers', body=PROSE, author='Jane Doe'):
    return (
        f'<item><title>{title}</title><dc:creator>{author}</dc:creator>'
        f'<link>https://science.nasa.gov/earth/{slug}/</link>'
        f'<content:encoded><![CDATA[{body}]]></content:encoded></item>'
    )


def rss(*items):
    return (
        '<rss xmlns:dc="http://purl.org/dc/elements/1.1/" '
        'xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel>'
        + ''.join(items) + '</channel></rss>'
    ).encode()


class ReadingFeedTests(unittest.TestCase):
    def test_extracts_plain_text_with_origin_and_without_metadata(self):
        body = (
            '<p class>Malformed footer.</p><figure>' + paragraph('A caption about the water in the lake.')
            + '</figure>' + PROSE + paragraph('Stay up-to-date with our next discovery.')
            + paragraph('A link to another reading item is here.')
        )
        article, = feed._parse_feed(rss(item(body=body)))
        self.assertEqual(article['title'], 'Lakes & rivers')
        self.assertEqual(article['source'], 'NASA Science · Jane Doe')
        self.assertEqual(article['url'], 'https://science.nasa.gov/earth/lake/')
        self.assertIn('nasa-brand-center', article['license'])
        self.assertEqual(len(article['paragraphs']), 10)
        self.assertIn('Samples of water', article['paragraphs'][0])
        self.assertNotIn('<', ''.join(article['paragraphs']))

    def test_respects_length_and_paragraph_boundaries(self):
        body = PROSE + PROSE.replace('200', '201')
        article, = feed._parse_feed(rss(item(body=body)))
        self.assertTrue(550 <= len(' '.join(article['paragraphs']).split()) <= 1000)
        self.assertTrue(article['paragraphs'][-1].endswith('the water level.'))
        self.assertEqual(list(feed._parse_feed(rss(item(body=paragraph('Just a small initial introduction.'))))), [])

    def test_filters_unrelated_and_restricted_material(self):
        rejected = rss(
            item().replace('science.nasa.gov', 'science.nasa.gov.example.com'),
            item(title='NASA Awards a Contract'),
            item(author='Caltech'),
            item(body=PROSE + paragraph('© Third party.')),
            item(body=paragraph('Reprinted with permission.') + PROSE),
            item(body=PROSE.replace(' the ', ' los ').replace(' of ', ' de ')
                 .replace(' a ', ' la ').replace(' to ', ' el ').replace(' in ', ' en ')),
        )
        self.assertEqual(list(feed._parse_feed(rejected)), [])

    def test_skips_known_links_and_duplicate_titles(self):
        first = rss(item(), item('delta', 'A delta'), item('delta', 'Another title'))
        second = rss(item('river', 'A DELTA'), item('plains', 'A plain'))
        with patch.object(feed, '_download', side_effect=[first, second]):
            items = feed.fetch_articles(2, ['https://science.nasa.gov/earth/lake/'])
        self.assertEqual([row['title'] for row in items], ['A delta', 'A plain'])

    def test_failure_is_bounded_and_keeps_valid_items(self):
        pages = [rss(item()), b'<!DOCTYPE rss><rss/>', TimeoutError(), b'not XML']
        with patch.object(feed, '_download', side_effect=pages) as download:
            self.assertEqual(feed.fetch_articles(0), [])
            with self.assertLogs(level='WARNING'):
                self.assertEqual(len(feed.fetch_articles()), 1)
            self.assertEqual(download.call_count, 4)
