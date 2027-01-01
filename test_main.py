import tempfile
import unittest
from pathlib import Path
from main import analyze, baseline, clean, read


class TestReviews(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(clean([" Hello ", "hello", None]), ["Hello"])
        self.assertEqual(baseline("not good"), "negative")

    def test_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = analyze(read("sample.html", "blockquote"), out=Path(tmp))
            self.assertEqual(result["counts"], {"positive": 2, "neutral": 1, "negative": 1})
            self.assertTrue((Path(tmp) / "report.html").exists())

    def test_empty(self):
        with self.assertRaises(ValueError):
            analyze([])