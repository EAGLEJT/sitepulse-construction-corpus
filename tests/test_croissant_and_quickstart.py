import unittest
from pathlib import Path

from tools.benchmark_quickstart import run_quickstart
from tools.validate_croissant import validate_croissant_file

ROOT = Path(__file__).resolve().parent.parent


class CroissantAndQuickstartTest(unittest.TestCase):
    def test_croissant_manifest_conforms_to_v11_with_rai(self):
        res = validate_croissant_file(ROOT / "croissant.json")
        self.assertTrue(res["ok"], f"Croissant errors: {res['errors']}")
        self.assertEqual(res["conformsTo"], "http://mlcommons.org/croissant/1.1")
        self.assertGreaterEqual(res["recordSetCount"], 3)
        self.assertGreaterEqual(res["raiFieldCount"], 10)

    def test_30s_benchmark_quickstart_passes_zero_deps(self):
        res = run_quickstart()
        self.assertTrue(res["ok"])
        self.assertEqual(res["syntheticSchemaCheck"]["recordsLoaded"], 3)
        self.assertIn("SD-02", res["syntheticSchemaCheck"]["skusCovered"])
        self.assertIn("SD-03", res["syntheticSchemaCheck"]["skusCovered"])
        self.assertIn("SD-04", res["syntheticSchemaCheck"]["skusCovered"])


if __name__ == "__main__":
    unittest.main()
