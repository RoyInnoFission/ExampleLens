import unittest

from examplelens.engine import analyze
from examplelens.validate import check_queries


class ReferenceTests(unittest.TestCase):
    def test_upstream(self):
        stats, _ = check_queries()
        self.assertEqual(stats["calls"], 79)
        self.assertEqual(stats["distinct_inputs"], 40)
        self.assertEqual(stats["matched"], 158)
        self.assertEqual(stats["correct_visibility"], 79)
        self.assertEqual(stats["hidden"], 67)
        self.assertEqual(stats["verified_edits"], 67)

    def test_mixed_blank_values(self):
        row = analyze("urllib.parse.parse_qs('a=two&a=&a=three')", "keep_blank_values")
        self.assertEqual(row["outputs"], ["{'a': ['two', 'three']}", "{'a': ['two', '', 'three']}"])

    def test_blank_bytes(self):
        row = analyze("urllib.parse.parse_qsl(b'a=', keep_blank_values=True)", "keep_blank_values")
        self.assertEqual(row["outputs"], ["[(b'a', b'')]", "[]"])
        self.assertIsNone(row["suggestion"])
