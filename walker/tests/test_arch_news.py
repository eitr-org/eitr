from datetime import datetime, timezone
from email.message import Message
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import urllib.error
import urllib.request
import urllib.response

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("arch_news", ROOT / "walker/scripts/actions/system/arch-news.py")
news = importlib.util.module_from_spec(spec)
spec.loader.exec_module(news)

FEED = b"""<?xml version="1.0" encoding="utf-8"?><rss version="2.0"><channel>
<item><title>Newest: manual intervention</title><link>https://archlinux.org/news/newest/</link>
<pubDate>Fri, 16 Oct 2026 10:00:00 +0000</pubDate></item>
<item><title>Older news</title><link>https://archlinux.org/news/older/</link>
<pubDate>Mon, 21 Sep 2026 09:00:00 +0000</pubDate></item>
<item><title>Undated</title><link>x</link></item>
</channel></rss>"""


class ArchNewsTests(unittest.TestCase):
    def log(self, text):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "pacman.log"
        path.write_text(text)
        return path

    def test_the_last_full_upgrade_comes_from_pacmans_log(self):
        log = self.log("[2026-09-01T10:00:00-0300] [PACMAN] starting full system upgrade\n"
                       "[2026-09-01T10:01:00-0300] [ALPM] transaction completed\n"
                       "[2026-10-01T08:30:00-0300] [PACMAN] starting full system upgrade\n"
                       "[2026-10-02T09:00:00-0300] [PACMAN] Running 'pacman -S foo'\n"
                       "[2026-10-02T09:00:01-0300] [ALPM] transaction completed\n")
        self.assertEqual(news.last_upgrade(log), datetime(2026, 9, 1, 13, 1, tzinfo=timezone.utc))
        self.assertIsNone(news.last_upgrade(self.log("nothing here\n")))
        self.assertIsNone(news.last_upgrade(Path("/nonexistent/pacman.log")))

    def test_only_news_after_the_last_upgrade_is_listed_newest_first(self):
        items = news.news_since(FEED, datetime(2026, 10, 1, tzinfo=timezone.utc))
        self.assertEqual([title for _, title, _ in items], ["Newest: manual intervention"])
        self.assertEqual(len(news.news_since(FEED, datetime(2026, 1, 1, tzinfo=timezone.utc))), 2)

    def test_unreachable_feed_or_no_history_never_holds_up_an_update(self):
        with patch.object(news, "last_upgrade", return_value=datetime(2026, 1, 1, tzinfo=timezone.utc)), \
                patch.object(news, "fetch", side_effect=OSError("offline")):
            self.assertEqual(news.main(), 11)
        with patch.object(news, "last_upgrade", return_value=None), patch.object(news, "fetch", return_value=FEED):
            self.assertEqual(news.main(), 10)

    def test_news_is_printed_and_reported_with_exit_ten(self):
        with patch.object(news, "last_upgrade", return_value=datetime(2026, 10, 1, tzinfo=timezone.utc)), \
                patch.object(news, "fetch", return_value=FEED), patch("builtins.print") as printed:
            self.assertEqual(news.main(), 10)
        output = "\n".join(call.args[0] for call in printed.call_args_list)
        self.assertIn("Arch posted news since your last update:", output)
        self.assertIn("Newest: manual intervention (https://archlinux.org/news/newest/)", output)
        self.assertNotIn("Older news", output)

    def test_fetch_caps_response_at_512_kib(self):
        read_sizes = []

        class FakeResponse(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *details):
                return False

            def read(self, size=-1):
                read_sizes.append(size)
                return super().read(size)

        exact = b"a" * (512 * 1024)
        self.assertEqual(news.fetch(opener=lambda request, timeout: FakeResponse(exact)), exact)
        self.assertEqual(read_sizes[-1], 512 * 1024 + 1)
        oversize = b"a" * (512 * 1024 + 10)
        with self.assertRaises(ValueError):
            news.fetch(opener=lambda request, timeout: FakeResponse(oversize))

    def test_fetch_refuses_redirects(self):
        seen = []

        def fake_https_open(handler, request):
            seen.append(request.full_url)
            headers = Message()
            headers["Location"] = "https://evil.example/news/"
            response = urllib.response.addinfourl(io.BytesIO(b""), headers, request.full_url, 302)
            response.msg = "Found"
            return response

        with patch.object(urllib.request.HTTPSHandler, "https_open", fake_https_open):
            with self.assertRaises(urllib.error.HTTPError) as raised:
                news.fetch()
        try:
            self.assertEqual(raised.exception.code, 302)
        finally:
            raised.exception.close()
        self.assertEqual(seen, [news.FEED])

    def test_only_https_links_are_printed_and_control_characters_are_stripped(self):
        unsafe_feed = (
            '<?xml version="1.0" encoding="utf-8"?><rss version="2.0"><channel>'
            '<item><title>Safe\t\n title\x7f\x85\x9b2J</title>'
            '<link>https://archlinux.org/news/safe/\x7f\x9b</link>'
            '<pubDate>Fri, 16 Oct 2026 10:00:00 +0000</pubDate></item>'
            '<item><title>Plain HTTP item</title><link>http://archlinux.org/news/plain/</link>'
            '<pubDate>Thu, 15 Oct 2026 10:00:00 +0000</pubDate></item>'
            '<item><title>Script link item</title><link>javascript:alert(1)</link>'
            '<pubDate>Wed, 14 Oct 2026 10:00:00 +0000</pubDate></item>'
            '</channel></rss>'
        ).encode("utf-8")
        with patch.object(news, "last_upgrade", return_value=datetime(2026, 10, 1, tzinfo=timezone.utc)), \
                patch.object(news, "fetch", return_value=unsafe_feed), patch("builtins.print") as printed:
            self.assertEqual(news.main(), 10)
        lines = [call.args[0] for call in printed.call_args_list]
        for line in lines:
            self.assertFalse(any(ord(character) < 32 or 127 <= ord(character) <= 159 for character in line), repr(line))
        output = "\n".join(lines)
        self.assertIn("Safe title2J (https://archlinux.org/news/safe/)", output)
        self.assertIn("• Plain HTTP item", output)
        self.assertNotIn("http://", output)
        self.assertNotIn("javascript:", output)
        self.assertNotIn("()", output)
        # Also verify ASCII ESC (\x1b) is stripped when passed directly into main().
        injected = [(datetime(2026, 10, 16, tzinfo=timezone.utc), "\x1b[31mRed\x07\x9b", "https://archlinux.org/\x1b]8;;")]
        with patch.object(news, "last_upgrade", return_value=datetime(2026, 10, 1, tzinfo=timezone.utc)), \
                patch.object(news, "fetch", return_value=b""), \
                patch.object(news, "news_since", return_value=injected), patch("builtins.print") as printed:
            self.assertEqual(news.main(), 10)
        escaped_lines = [call.args[0] for call in printed.call_args_list]
        for line in escaped_lines:
            self.assertFalse(any(ord(character) < 32 or 127 <= ord(character) <= 159 for character in line), repr(line))
        self.assertIn("[31mRed (https://archlinux.org/]8;;)", "\n".join(escaped_lines))


if __name__ == "__main__":
    unittest.main()
