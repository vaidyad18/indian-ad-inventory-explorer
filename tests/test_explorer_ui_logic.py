import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_explorer_data
import streamlit_app


class ExplorerReachReconciliationTests(unittest.TestCase):
    """Acceptance checks for filter logic and reach/count consistency."""
    @classmethod
    def setUpClass(cls):
        build_explorer_data.main()
        frame = pd.read_csv(ROOT / "data" / "explorer_inventory.csv", keep_default_na=False)
        cls.record = frame.loc[frame["property_id"] == "JIO"].iloc[0]

    def filters(self, **overrides):
        result = {
            "platforms": [],
            "media_types": [],
            "environments": ["OTT"],
            "geographies": ["Top 8 metros"],
            "categories": [],
            "languages": [],
            "gender": [],
            "age": [],
            "income": [],
            "affinities": [],
            "floor_range": (0, 300),
            "premium_video_only": False,
        }
        result.update(overrides)
        return result

    def test_gender_age_and_income_counts_reconcile_to_filtered_reach(self):
        scenarios = [
            self.filters(),
            self.filters(gender=["Female"], age=["25-34"]),
            self.filters(gender=["Female"], age=["25-34"], income=["Premium (₹1,00,000+)"]),
            self.filters(geographies=["National"], gender=["Male", "Unknown"], income=["Middle (₹30,000-59,999)", "Upper-Middle (₹60,000-99,999)"]),
        ]
        for filters in scenarios:
            with self.subTest(filters=filters):
                expected = streamlit_app.reach_estimates(self.record, filters)["current_filtered"]
                for dimension in ("gender", "age", "income"):
                    counts = streamlit_app.segment_user_counts(self.record, filters, dimension)
                    self.assertEqual(sum(counts.values()), expected)

    def test_multi_select_uses_or_and_dimensions_use_and(self):
        base = self.filters()
        self.assertTrue(streamlit_app.property_matches(
            self.record, {**base, "languages": ["Tamil", "Telugu"]}, include_excluded=False
        ))
        self.assertTrue(streamlit_app.property_matches(
            self.record, {**base, "media_types": ["Video"], "languages": ["Tamil"]},
            include_excluded=False
        ))
        self.assertFalse(streamlit_app.property_matches(
            self.record, {**base, "media_types": ["Video"], "categories": ["__not_a_real_category__"]},
            include_excluded=False
        ))

    def test_floor_cpm_range_is_the_active_price_filter(self):
        floor = streamlit_app.active_floor(self.record, ["OTT"])
        filters = self.filters(floor_range=(floor, floor))
        self.assertTrue(streamlit_app.property_matches(self.record, filters, include_excluded=False))
        filters["floor_range"] = (floor + 1, floor + 10)
        self.assertFalse(streamlit_app.property_matches(self.record, filters, include_excluded=False))


if __name__ == "__main__":
    unittest.main()
