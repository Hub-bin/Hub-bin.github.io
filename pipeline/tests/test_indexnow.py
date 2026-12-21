import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from indexnow_ping import build_indexnow_payload, parse_sitemap_urls


class IndexNowTests(unittest.TestCase):
    def test_parse_sitemap_urls_and_payload(self):
        sample_xml = """<?xml version="1.0" encoding="UTF-8"?>
        <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
          <url><loc>https://hub-bin.github.io/en/tools/leverage-etf/</loc></url>
          <url><loc>https://hub-bin.github.io/en/tools/leverage-etf/</loc></url>
          <url><loc>https://hub-bin.github.io/posts/sample/</loc></url>
          <url><loc>https://other.example.com/ignored/</loc></url>
        </urlset>"""
        urls = parse_sitemap_urls(sample_xml, "hub-bin.github.io")
        self.assertEqual(
            urls,
            [
                "https://hub-bin.github.io/en/tools/leverage-etf/",
                "https://hub-bin.github.io/posts/sample/",
            ],
        )
        payload = build_indexnow_payload("https://hub-bin.github.io/", "abc123", urls)
        self.assertEqual(payload["host"], "hub-bin.github.io")
        self.assertEqual(payload["key"], "abc123")
        self.assertEqual(payload["keyLocation"], "https://hub-bin.github.io/abc123.txt")
        self.assertEqual(len(payload["urlList"]), 2)


if __name__ == "__main__":
    unittest.main()
