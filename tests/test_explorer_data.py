import csv
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_explorer_data


class ExplorerDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build_explorer_data.main()
        with (ROOT / "data" / "explorer_inventory.csv").open(encoding="utf-8", newline="") as handle:
            cls.rows = list(csv.DictReader(handle))

    def test_source_rows_collapse_to_26_canonical_properties(self):
        self.assertEqual(len(self.rows), 26)
        ids = [row["property_id"] for row in self.rows]
        self.assertEqual(len(ids), len(set(ids)))

    def test_all_30_source_rows_are_preserved_once(self):
        source_ids = []
        for row in self.rows:
            source_ids.extend(row["source_row_ids"].split("|"))
        with (ROOT / "data" / "normalized_inventory.csv").open(encoding="utf-8", newline="") as handle:
            expected = {r["source_row_id"] for r in csv.DictReader(handle)}
        self.assertEqual(set(source_ids), expected)
        self.assertEqual(len(source_ids), 30)
        self.assertEqual(len(source_ids), len(set(source_ids)))

    def test_duplicate_brands_merge_but_keep_environment_specific_inputs(self):
        by_id = {row["property_id"]: row for row in self.rows}
        hotstar = by_id["JIO"]
        self.assertEqual(set(hotstar["environments"].split("|")), {"OTT", "CTV"})
        self.assertEqual(json.loads(hotstar["monthly_users_by_environment"]), {"OTT": 350000000, "CTV": 35000000})
        self.assertEqual(set(by_id["AAJ_TAK"]["environments"].split("|")), {"App", "Web/mWeb"})
        self.assertIn("ZEE5", by_id)
        self.assertIn("JIOTV_PLUS", by_id)
        self.assertIn("JIO_STB", by_id)
        self.assertEqual(by_id["JIO_STB"]["included_by_default"], "Yes")
        self.assertNotIn("Jio Setup Box", hotstar["source_property_names"])

    def test_audience_heuristics_do_not_clone_demographic_profiles(self):
        for field in ("gender_pct", "age_pct", "income_pct"):
            vectors = {row[field] for row in self.rows}
            self.assertGreaterEqual(len(vectors), 22, field)

    def test_cpm_outliers_are_flagged_and_source_prices_preserved(self):
        by_id = {row["property_id"]: row for row in self.rows}
        for key in ("SAMSUNG", "PLEX", "SUN_NXT", "XIAOMI"):
            self.assertEqual(by_id[key]["cpm_review_status"], "REVIEW")
            self.assertTrue(row_note := by_id[key]["planning_notes"])
            self.assertIn("excluded from aggregate average CPM", row_note)
        self.assertEqual(json.loads(by_id["SAMSUNG"]["source_cpm_by_environment"])["CTV"], 330)
        self.assertEqual(by_id["SAMSUNG"]["premium_video_candidate"], "No")
        ctv_benchmark = sorted([220, 220, 165, 165, 220, 235])[3]
        self.assertLess(json.loads(by_id["SAMSUNG"]["floor_cpm_by_environment"])["CTV"], int(330 * .70))
        self.assertLessEqual(json.loads(by_id["SAMSUNG"]["floor_cpm_by_environment"])["CTV"], int(ctv_benchmark * .80))

    def test_all_demographic_splits_sum_to_100(self):
        for row in self.rows:
            for field in ("gender_pct", "age_pct", "income_pct"):
                self.assertEqual(sum(json.loads(row[field]).values()), 100, (row["property_name"], field))

    def test_floor_is_never_higher_than_source_cpm(self):
        for row in self.rows:
            cpms = json.loads(row["source_cpm_by_environment"])
            floors = json.loads(row["floor_cpm_by_environment"])
            self.assertEqual(set(cpms), set(floors))
            for environment, floor in floors.items():
                self.assertGreater(floor, 0)
                self.assertLessEqual(floor, cpms[environment])

    def test_metro_distribution_sums_to_100_and_live_reach_is_nonzero(self):
        for row in self.rows:
            metro = json.loads(row["metro_distribution_pct"])
            self.assertEqual(set(metro), set(build_explorer_data.METROS))
            self.assertAlmostEqual(sum(metro.values()), 100.0, places=1)
            if row["included_by_default"] == "Yes":
                self.assertGreater(int(row["india_monthly_users_input"]), 0)
                self.assertGreater(float(row["top8_metro_share_pct"]), 0)

    def test_jiohotstar_and_zee5_retain_required_languages(self):
        by_id = {row["property_id"]: set(row["languages"].split("|")) for row in self.rows}
        self.assertTrue({"Hindi", "English", "Tamil", "Telugu"}.issubset(by_id["JIO"]))
        self.assertTrue({"Hindi", "English", "Tamil", "Telugu"}.issubset(by_id["ZEE5"]))

    def test_every_language_uses_the_controlled_list(self):
        allowed = set(build_explorer_data.LANGUAGES)
        for row in self.rows:
            self.assertTrue(set(row["languages"].split("|")).issubset(allowed))

    def test_exclusions_are_visible_and_explained(self):
        excluded = [row for row in self.rows if row["included_by_default"] == "No"]
        self.assertGreaterEqual(len(excluded), 2)
        for row in excluded:
            self.assertTrue(row["inventory_status_reason"])
            self.assertEqual(row["commercially_qualified"], "No")

    def test_every_derived_field_has_method_and_confidence(self):
        required = {
            "Platform", "Media type", "Environment", "Geography", "Content category",
            "Language(s)", "Floor CPM (₹)", "Gender split", "Age bands",
            "Household income", "Affinities", "Reach by metro and filter",
        }
        for row in self.rows:
            methods = json.loads(row["field_methods"])
            self.assertTrue(required.issubset(methods.keys()))
            for field in required:
                self.assertIn(methods[field]["status"], {"Known", "Estimated"})
                self.assertIn(methods[field]["confidence"], {"High", "Medium", "Low"})
                self.assertTrue(methods[field]["method"])


if __name__ == "__main__":
    unittest.main()
