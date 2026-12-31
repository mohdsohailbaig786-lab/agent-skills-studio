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


def run():
    """Tamam offline tests chala kar exit code do."""
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    raise SystemExit(run())
