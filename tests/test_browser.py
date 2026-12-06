import functools
import os
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class BrowserLookup(unittest.TestCase):
    def test_search_badge_and_evidence_under_a_project_path(self):
        base = os.environ.get("PUBLISHED_SITE_URL")
        if not base:
            root = Path(__file__).resolve().parents[1] / "build"
            server = ThreadingHTTPServer(
                ("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(root))
            )
            self.addCleanup(server.server_close)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            self.addCleanup(server.shutdown)
            base = f"http://127.0.0.1:{server.server_port}/site/"
        base = base.rstrip("/") + "/"
        with sync_playwright() as runner:
            browser = runner.chromium.launch()
            page = browser.new_page(viewport={"width": 390, "height": 844})
            page.goto(base + "guide/")
            expect(
                page.get_by_role("heading", name="Software use in replication code")
            ).to_be_visible()
            expect(
                page.get_by_role("link", name="Download the catalog")
            ).to_have_attribute(
                "href", "https://recite.github.io/software-use/catalog.json"
            )
            page.goto(base + "?q=StArGaZeR")
            for registry in ("CRAN", "PyPI"):
                expect(
                    page.get_by_role("link", name=f"stargazer · {registry}")
                ).to_be_visible()
            search = page.get_by_role("searchbox")
            search.fill("no-such-package-12534")
            expect(page.get_by_role("status")).to_contain_text("No matching packages")
            search.fill("GGPlOt2")
            page.get_by_role("link", name="ggplot2 · CRAN", exact=True).click()
            expect(page.get_by_text("3,252 deposits", exact=True)).to_be_visible()
            self.assertEqual(
                page.get_by_role(
                    "link", name="See the deposit records at Softverse"
                ).get_attribute("href"),
                "https://recite.github.io/softverse/p/cran/ggplot2/",
            )
            badge_url = base + "badges/cran/ggplot2.svg"
            expect(page.get_by_label("Markdown for your README")).to_have_value(
                f"[![Replication deposits]({badge_url})]({base}p/cran/ggplot2/)"
            )
            response = page.request.get(badge_url)
            self.assertEqual(response.status, 200)
            self.assertEqual(
                response.headers["content-type"].split(";")[0], "image/svg+xml"
            )
            self.assertIn("3,252", response.text())
            browser.close()
