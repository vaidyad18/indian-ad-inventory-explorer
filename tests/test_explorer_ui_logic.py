import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_explorer_data
import streamlit_app


class ExplorerReachReconciliationTests(unittest.TestCase):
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


    def test_assignment_evaluation_brief_returns_expected_premium_video_properties(self):
        frame = pd.read_csv(ROOT / "data" / "explorer_inventory.csv", keep_default_na=False)
        filters = self.filters(
            environments=["OTT", "CTV", "App"],
            geographies=["Top 8 metros"],
            languages=["Hindi", "English"],
            gender=["Female"],
            age=["25-34"],
            media_types=["Video"],
            floor_range=(0, 250),
            premium_video_only=True,
        )
        matches = frame[
            frame.apply(
                lambda record: streamlit_app.property_matches(record, filters, include_excluded=False),
                axis=1,
            )
        ]
        self.assertTrue({"JIO", "ZEE5"}.issubset(set(matches["property_id"])))
        self.assertNotIn("SAMSUNG", set(matches["property_id"]))
        self.assertTrue((matches["floor_cpm_inr"].astype(float) < 250).all())

    def test_ctv_only_reach_uses_ctv_monthly_users(self):
        filters = self.filters(environments=["CTV"], geographies=[])
        reach = streamlit_app.reach_estimates(self.record, filters)
        self.assertEqual(reach["base_users"], 35000000)
        self.assertEqual(reach["india_filtered"], 35000000)
        self.assertEqual(streamlit_app.base_users(self.record, ["OTT"]), 350000000)
        self.assertEqual(streamlit_app.base_users(self.record, ["OTT", "CTV"]), 350000000)


    def test_active_filter_summary_hides_default_floor_range(self):
        filters = self.filters()
        filters["floor_range"] = (0, 300)
        filters["environments"] = []
        filters["geographies"] = []
        self.assertEqual(streamlit_app.active_filter_summary(filters, (0, 300)), [])

    def test_active_filter_summary_shows_a_changed_floor_range(self):
        filters = self.filters(floor_range=(0, 250))
        self.assertIn("Floor CPM: ₹0–₹250", streamlit_app.active_filter_summary(filters, (0, 300)))

    def test_campaign_brief_parser_normalises_en_dash_age_range(self):
        parsed = streamlit_app.parse_campaign_brief(
            "Reach women aged 25–34 in metro cities, Hindi and English, premium video, under ₹250 CPM"
        )
        self.assertEqual(parsed["age"], ["25-34"])
        self.assertEqual(parsed["gender"], ["Female"])
        self.assertEqual(parsed["languages"], ["Hindi", "English"])
        self.assertEqual(parsed["floor_range"], (0, 250))

    def test_assignment_brief_keeps_source_cpm_distinct_from_floor_cpm(self):
        filters = self.filters(environments=["OTT", "CTV"])
        source_cpm = streamlit_app.active_cpm(self.record, filters["environments"])
        floor_cpm = streamlit_app.active_floor(self.record, filters["environments"])
        self.assertEqual(source_cpm, 155)
        self.assertEqual(floor_cpm, 108)
        self.assertLessEqual(floor_cpm, source_cpm)


if __name__ == "__main__":
    unittest.main()
