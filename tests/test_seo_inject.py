import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path


SPEC = importlib.util.spec_from_file_location(
    "seo_inject", Path(__file__).resolve().parents[1] / "seo-inject.py"
)
SEO = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SEO)


class ExecutiveSEOTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        previous_root = SEO.ROOT
        self.addCleanup(setattr, SEO, "ROOT", previous_root)
        SEO.ROOT = Path(self.temp.name)

    def write_page(self, filename, head="<title>Old</title>"):
        path = SEO.ROOT / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"<html><head>{head}</head><body>Content</body></html>", encoding="utf-8")
        return path

    def schemas(self, path):
        return [json.loads(value) for value in re.findall(
            r'<script type="application/ld\+json">(.*?)</script>',
            path.read_text(encoding="utf-8"), flags=re.S,
        )]

    def test_repeated_generation_preserves_identity(self):
        path = self.write_page("index.html")
        for _ in range(3):
            self.assertTrue(SEO.process_page("index.html", SEO.PAGES["index.html"]))
            html = path.read_text(encoding="utf-8")
            self.assertEqual(html.count("<!-- PRODUCTION-SEO -->"), 1)
            self.assertEqual(html.count('rel="canonical"'), 1)
            blocks = self.schemas(path)
            self.assertEqual(len(blocks), 1)
            graph = blocks[0]["@graph"]
            person = next(node for node in graph if node["@type"] == "Person")
            org = next(node for node in graph if node["@type"] == "Organization")
            self.assertEqual(person["jobTitle"], "Founder and Chief Executive Officer")
            self.assertEqual(person["worksFor"]["@id"], org["@id"])
            self.assertEqual(org["founder"]["@id"], person["@id"])

    def test_independent_schema_is_preserved(self):
        independent = {"@context": "https://schema.org", "@type": "WebPage", "name": "Independent"}
        path = self.write_page("index.html", '<script type="application/ld+json">' + json.dumps(independent) + '</script>')
        for _ in range(2):
            self.assertTrue(SEO.process_page("index.html", SEO.PAGES["index.html"]))
            self.assertEqual(self.schemas(path), [independent])

    def test_metadata_is_html_escaped(self):
        path = self.write_page("index.html")
        meta = dict(SEO.PAGES["index.html"], title='Founder & CEO "Leadership"', description='Security < intelligence & trust')
        self.assertTrue(SEO.process_page("index.html", meta))
        html = path.read_text(encoding="utf-8")
        self.assertIn('Founder &amp; CEO &quot;Leadership&quot;', html)
        self.assertIn('Security &lt; intelligence &amp; trust', html)
        self.assertEqual(self.schemas(path)[0]["@graph"][2]["@type"], "WebSite")

    def test_all_managed_pages_have_consistent_person(self):
        for filename, meta in SEO.PAGES.items():
            with self.subTest(filename=filename):
                path = self.write_page(filename)
                self.assertTrue(SEO.process_page(filename, meta))
                graph = self.schemas(path)[0]["@graph"]
                person = next(node for node in graph if node["@type"] == "Person")
                self.assertEqual(person["@id"], SEO.PERSON_ID)
                self.assertEqual(person["jobTitle"], "Founder and Chief Executive Officer")
                self.assertEqual(person["worksFor"]["@id"], "https://aegisguardian.dev/#organization")

    def test_redirect_remains_noindex(self):
        path = self.write_page("about.html", '<meta http-equiv="refresh" content="0;url=old.html">')
        for _ in range(2):
            self.assertTrue(SEO.process_redirect("about.html", "overview.html"))
            html = path.read_text(encoding="utf-8")
            self.assertIn('content="0;url=overview.html"', html)
            self.assertEqual(html.count('name="robots"'), 1)
            self.assertIn('content="noindex,follow"', html)


if __name__ == "__main__":
    unittest.main()
