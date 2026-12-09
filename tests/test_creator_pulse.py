import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import creator_pulse as cp  # noqa: E402

SAMPLE = Path(__file__).resolve().parent.parent / "examples" / "sample.csv"


def write_csv(text: str) -> Path:
    tmp = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
    tmp.write(text)
    tmp.close()
    return Path(tmp.name)


class CreatorPulseTests(unittest.TestCase):
    def test_engagement_rate(self):
        p = cp.Post("x", views=1000, likes=50, comments=30, shares=20)
        self.assertAlmostEqual(p.engagement_rate, 10.0)

    def test_zero_views_does_not_crash(self):
        self.assertEqual(cp.Post("x", 0, 0, 0, 0).engagement_rate, 0.0)

    def test_load_sample(self):
        posts = cp.load_posts(SAMPLE)
        self.assertEqual(len(posts), 8)
        self.assertEqual(posts[0].platform, "instagram")

    def test_numbers_with_separators(self):
        path = write_csv("Title,Views,Likes,Comments,Shares\nA,\"12,500\",1 000,10,5\n")
        post = cp.load_posts(path)[0]
        self.assertEqual((post.views, post.likes), (12500, 1000))

    def test_missing_column(self):
        path = write_csv("title,views,likes\nA,1,1\n")
        with self.assertRaisesRegex(ValueError, "comments"):
            cp.load_posts(path)

    def test_bad_number(self):
        path = write_csv("title,views,likes,comments,shares\nA,lots,1,1,1\n")
        with self.assertRaisesRegex(ValueError, "line 2"):
            cp.load_posts(path)

    def test_report_sections(self):
        report = cp.build_report(cp.load_posts(SAMPLE), top=3, by="platform")
        for heading in ("# Creator Pulse report", "## Top 3 by views", "## Hidden gems", "## By platform"):
            self.assertIn(heading, report)
        self.assertIn("Me vs. my to-do list", report)

    def test_cli_writes_file(self):
        out = Path(tempfile.mkdtemp()) / "report.md"
        self.assertEqual(cp.main([str(SAMPLE), "-o", str(out)]), 0)
        self.assertTrue(out.read_text(encoding="utf-8").startswith("# Creator Pulse report"))

    def test_cli_error_code(self):
        self.assertEqual(cp.main(["does-not-exist.csv"]), 1)


if __name__ == "__main__":
    unittest.main()
