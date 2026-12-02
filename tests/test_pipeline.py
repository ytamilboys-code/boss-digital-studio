import json
import os
import tempfile
import unittest

from scripts.article_repurposer import repurpose_date
from scripts.build_digital_products import build_ebook_pdf, collect_topics
from scripts.build_freelance_tamil_guide_pdf import build_freelance_guide
from scripts.revenue_calculator import compute_projections
from scripts.update_funnel_ctas import generate_ctas


class GoogleMoneyEarningTests(unittest.TestCase):
    def test_revenue_projections_positive_and_ordered(self):
        res = compute_projections()
        totals = res["monthly_totals_inr"]
        self.assertEqual(len(res["streams"]), 5)
        self.assertLess(totals["conservative"], totals["moderate"])
        self.assertLess(totals["moderate"], totals["growth"])
        self.assertGreater(totals["conservative"], 10000)

    def test_repurpose_real_2026_12_02_manifest(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            summary = repurpose_date("2026-12-02", out_root=tmpdir)
            self.assertEqual(summary["article_count"], 8)
            self.assertTrue(os.path.isfile(os.path.join(tmpdir, "2026-12-02", "index.json")))
            for art in summary["articles"]:
                self.assertTrue(os.path.isfile(art["file"]))
                with open(art["file"], "r", encoding="utf-8") as f:
                    body = f.read()
                self.assertIn("Google AdSense", body)

    def test_collect_all_8_days_and_build_ebook(self):
        days = collect_topics()
        self.assertEqual(len(days), 8)
        with tempfile.TemporaryDirectory() as tmpdir:
            res = build_ebook_pdf(out_dir=tmpdir, copy_to_downloads=False)
            self.assertEqual(res["total_topics"], 64)
            self.assertEqual(res["page_count"], 17)
            self.assertTrue(os.path.isfile(res["pdf_path"]))
            self.assertGreater(res["pdf_bytes"], 100_000)

    def test_generate_funnel_ctas(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ctas = generate_ctas(store_url="https://example.pages.dev", out_dir=tmpdir)
            self.assertIn("https://example.pages.dev/#store", ctas["youtube_pinned_comment_ta"])
            self.assertIn("https://example.pages.dev/#store", ctas["facebook_store_cta_ta"])
            self.assertTrue(os.path.isfile(os.path.join(tmpdir, "funnel_ctas.json")))

    def test_storefront_and_freelance_assets_exist(self):
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        for rel in (
            "storefront/index.html",
            "storefront/app.js",
            "config/store_config.json",
            "freelance_pack/portfolio/index.html",
            "freelance_pack/upwork_and_outreach_kit.md",
        ):
            self.assertTrue(os.path.isfile(os.path.join(base, rel)), rel)


if __name__ == "__main__":
    unittest.main()
