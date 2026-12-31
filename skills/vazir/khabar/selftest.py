"""KHABAR ki offline jaanch: asli internet ki zarurat nahin."""
import io
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import URLError
import vazir_khabar as m

RSS = b'<rss version="2.0"><channel><item><title>Pehli &amp; khabar</title><link>https://example.org/1</link><pubDate>today</pubDate></item><item><title>Pehli</title><link>https://example.org/1</link></item><item><description>be unwan</description></item></channel></rss>'
ATOM = b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>one</id><title>Doosri khabar</title><link rel="self" href="https://example.org/feed"/><link href="https://example.org/2"/><updated>2026-12-31</updated></entry></feed>'
URL = 'https://example.org/feed'


class Tests(unittest.TestCase):
    """Mock feeds aur temporary cache se rawayya jaancho."""
    def test_formats(self):
        """RSS, Atom, namespace aur duplicate ki jaanch karo."""
        rows = m.parse_feed(RSS)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['title'], 'Pehli & khabar')
        atom = m.parse_feed(ATOM)[0]
        self.assertEqual(atom['link'], 'https://example.org/2')
        self.assertEqual(atom['published'], '2026-12-31')
        self.assertEqual(m.parse_feed(b'<rss><channel/></rss>'), [])
        for raw in (b'<html/>', b'broken', b'x' * (m.MAX_BYTES + 1)):
            with self.assertRaises((ValueError, m.ET.ParseError)):
                m.parse_feed(raw)

    def test_cache_restart_and_fallback(self):
        """Dobara network na lage aur offline mein wahi khabrein milen."""
        with tempfile.TemporaryDirectory() as folder:
            reader = m.Khabar(folder)
            with patch.object(m.request, 'urlopen', return_value=io.BytesIO(RSS)) as net:
                result = reader.read(URL)
                self.assertTrue(result['ok'])
                self.assertEqual(result['source'], 'network')
                net.assert_called_once()
            with patch.object(m.request, 'urlopen', side_effect=URLError('offline')) as net:
                restarted = m.Khabar(folder)
                self.assertEqual(restarted.read(URL)['source'], 'cache')
                self.assertEqual(restarted.read(URL, offline=True)['headlines'], result['headlines'])
                net.assert_not_called()
                fallback = restarted.read(URL, refresh=True)
                self.assertTrue(fallback['ok'])
                self.assertEqual(fallback['source'], 'cache')
                self.assertIn('offline', fallback['warning'])
            with patch.object(m.request, 'urlopen', return_value=io.BytesIO(ATOM)):
                self.assertEqual(reader.read(URL, refresh=True)['headlines'][0]['title'], 'Doosri khabar')
            with patch.object(m.request, 'urlopen', return_value=io.BytesIO(b'bad xml')):
                self.assertEqual(reader.read(URL, refresh=True)['source'], 'cache')
            self.assertEqual(reader.read(URL, offline=True)['headlines'][0]['title'], 'Doosri khabar')

    def test_missing_corrupt_and_validation(self):
        """Cache na ho, kharab ho ya input ghalat ho to saaf nateeja do."""
        with tempfile.TemporaryDirectory() as folder:
            reader = m.Khabar(folder)
            with patch.object(m.request, 'urlopen') as net:
                self.assertFalse(reader.read(URL, offline=True)['ok'])
                net.assert_not_called()
            with patch.object(m.request, 'urlopen', side_effect=URLError('offline')):
                self.assertFalse(reader.read(URL)['ok'])
            path = m.Path(folder) / (m.hashlib.sha256(URL.encode()).hexdigest() + '.xml')
            path.write_bytes(b'broken')
            self.assertFalse(reader.read(URL, offline=True)['ok'])
            with patch.object(m.request, 'urlopen', return_value=io.BytesIO(RSS)):
                self.assertTrue(reader.read(URL)['ok'])
            for url in ('file:///tmp/news', 'ftp://example.org/feed', 'https://user:pass@example.org'):
                with self.assertRaises(ValueError):
                    reader.read(url)
            for limit in (0, -1, True, 1.5, 1001):
                with self.assertRaises(ValueError):
                    reader.read(URL, limit=limit)
            for timeout in (0, -1, float('inf'), True):
                with self.assertRaises(ValueError):
                    m.Khabar(folder, timeout)


    def test_filter_case(self):
        """Casefold aur kisi bhi lafz ka milan limit se pehle jaancho."""
        rows = [{'title': 'Purani', 'link': '1', 'published': ''},
                {'title': 'Science KHABAR', 'link': '2', 'published': ''}]
        self.assertEqual(m.filter_headlines(rows, ['SCIENCE', 'missing']), rows[1:])
        self.assertEqual(m.filter_headlines(rows, 'kHaBaR'), rows[1:])
        self.assertEqual(m.filter_headlines(rows, []), rows)
        self.assertEqual(m.filter_headlines(rows, '   '), rows)
        self.assertEqual(m.filter_headlines(rows, 'no match'), [])
        with tempfile.TemporaryDirectory() as folder:
            reader = m.Khabar(folder)
            with patch.object(reader, '_read', return_value={'ok': True, 'headlines': rows}):
                self.assertEqual(reader.read(URL, limit=1, keywords=iter(['science']))['headlines'], rows[1:])
        with self.assertRaises(ValueError):
            m.filter_headlines(rows, [5])

    def test_multi_feed_case(self):
        """RSS aur Atom ko saath mila kar cache aur adhoori nakami jaancho."""
        second = URL + '2'
        def response(req, **kwargs):
            return io.BytesIO(ATOM if req.full_url == second else RSS)
        with tempfile.TemporaryDirectory() as folder:
            reader = m.Khabar(folder)
            with patch.object(m.request, 'urlopen', side_effect=response) as net:
                result = reader.read_many([URL, second, URL])
                self.assertTrue(result['ok'])
                self.assertEqual(net.call_count, 2)
                self.assertEqual([r['title'] for r in result['headlines']], ['Doosri khabar', 'Pehli & khabar'])
                self.assertEqual(len(result['feeds']), 2)
            with patch.object(m.request, 'urlopen') as net:
                again = reader.read_many([URL, second], offline=True, refresh=True, keywords='DOOSRI')
                self.assertEqual(len(again['headlines']), 1)
                partial = reader.read_many([URL, URL + 'missing'], offline=True)
                self.assertFalse(partial['ok'])
                self.assertEqual(len(partial['headlines']), 1)
                self.assertIsNotNone(partial['warning'])
                net.assert_not_called()
            with patch.object(m.request, 'urlopen', side_effect=lambda *a, **k: io.BytesIO(RSS)):
                merged = reader.read_many([URL, URL + 'duplicate'])
                self.assertEqual(len(merged['headlines']), 1)
            with self.assertRaises(ValueError):
                reader.read_many([])

    def test_top_case(self):
        """Asli waqt, timezone, barabar waqt aur na-maloom tareekh ki tartib jaancho."""
        def row(title, published):
            return {'title': title, 'link': title, 'published': published}
        rows = [row('unknown', 'bad'), row('old', 'Wed, 30 Dec 2026 23:00:00 GMT'),
                row('new', '2026-12-31T01:00:00Z'), row('tie', '2026-12-31T06:30:00+05:30'),
                row('offset', '2026-12-31T02:00:00+05:30')]
        self.assertEqual([r['title'] for r in m.top(rows, 4)], ['new', 'tie', 'old', 'offset'])
        self.assertEqual(m.top(rows, 0), [])
        self.assertEqual(len(m.top(rows, 1000)), 5)
        self.assertEqual(rows[0]['title'], 'unknown')
        for n in (-1, True, 1.5, 1001):
            with self.assertRaises(ValueError):
                m.top(rows, n)
        with tempfile.TemporaryDirectory() as folder:
            reader = m.Khabar(folder)
            big = [row(str(i), '2020-01-01') for i in range(1001)] + [rows[2]]
            value = {'ok': True, 'url': URL, 'headlines': big, 'source': 'cache', 'warning': None}
            with patch.object(reader, '_read', return_value=value):
                self.assertEqual(reader.top(1, [URL])['headlines'], rows[2:3])
                self.assertEqual(reader.top(0, [URL])['headlines'], [])

    def test_legacy_case(self):
        """Purana positional API, nateeja aur feed ki asal tartib mehfooz rakho."""
        xml = b'<rss><channel><item><title>Old</title><pubDate>2020-01-01</pubDate></item><item><title>New</title><pubDate>2026-01-01</pubDate></item></channel></rss>'
        with tempfile.TemporaryDirectory() as folder:
            reader = m.Khabar(folder)
            with patch.object(m.request, 'urlopen', return_value=io.BytesIO(xml)):
                value = reader.read(URL, False, False, 1)
            self.assertEqual(value['headlines'][0]['title'], 'Old')
            self.assertEqual(set(value), {'ok', 'url', 'headlines', 'source', 'warning'})
            with patch.object(m.request, 'urlopen') as net:
                self.assertEqual(reader.read(URL, False, True, 1)['headlines'], value['headlines'])
                net.assert_not_called()


def run():
    """Tamam offline tests chala kar exit code do."""
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    raise SystemExit(run())
