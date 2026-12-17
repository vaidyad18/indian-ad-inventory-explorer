import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from compare_publisher_quotes import evaluate_quote


class PublisherQuoteTests(unittest.TestCase):
    def base(self, **updates):
        row = {
            "property": "Example", "quote_type": "CPM", "quoted_rate": "100",
            "currency": "INR", "guaranteed_impressions": "100000",
            "forecast_impressions": "", "forecast_clicks": "", "days_included": "",
            "platform_fee_percent": "10", "agency_fee_percent": "5",
            "targeting_fee_percent": "0", "adserving_fee_per_1000": "2",
            "tax_percent": "18",
        }
        row.update(updates)
        return row

    def test_cpm_all_in_cost_and_effective_cpm(self):
        result = evaluate_quote(self.base())
        self.assertEqual(result["status"], "calculated")
        self.assertEqual(result["media_cost"], "10000.00")
        self.assertEqual(result["fees_before_tax"], "1700.00")
        self.assertEqual(result["tax_amount"], "2106.00")
        self.assertEqual(result["all_in_cost"], "13806.00")
        self.assertEqual(result["effective_all_in_cpm"], "138.06")

    def test_fixed_package_requires_guaranteed_impressions(self):
        result = evaluate_quote(self.base(quote_type="FIXED_PACKAGE", quoted_rate="50000"))
        self.assertEqual(result["effective_all_in_cpm"], "680.86")

    def test_non_inr_is_not_silently_converted(self):
        result = evaluate_quote(self.base(currency="USD"))
        self.assertEqual(result["status"], "currency_conversion_required")
        self.assertEqual(result["effective_all_in_cpm"], "")

    def test_cpc_uses_forecast_clicks_and_impression_basis(self):
        result = evaluate_quote(self.base(quote_type="CPC", quoted_rate="5", forecast_clicks="2000"))
        self.assertEqual(result["media_cost"], "10000.00")
        self.assertEqual(result["effective_all_in_cpm"], "138.06")

    def test_invalid_fee_percent_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_quote(self.base(platform_fee_percent="101"))

    def test_zero_guarantee_is_not_replaced_by_forecast_for_cpm(self):
        row = self.base(guaranteed_impressions="0", forecast_impressions="200000")
        with self.assertRaisesRegex(ValueError, "positive guaranteed_impressions"):
            evaluate_quote(row)

    def test_zero_guarantee_is_not_replaced_by_forecast_for_cpc(self):
        row = self.base(quote_type="CPC", forecast_clicks="100", guaranteed_impressions="0",
                        forecast_impressions="200000")
        with self.assertRaisesRegex(ValueError, "positive impression basis"):
            evaluate_quote(row)

    def test_viewability_above_100_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "viewability_percent must be between 0 and 100"):
            evaluate_quote(self.base(viewability_percent="101"))

    def test_negative_vtr_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "vtr_percent must be between 0 and 100"):
            evaluate_quote(self.base(vtr_percent="-1"))

    def test_cpc_clicks_cannot_exceed_impressions(self):
        with self.assertRaisesRegex(ValueError, "forecast_clicks cannot exceed the impression basis"):
            evaluate_quote(self.base(quote_type="CPC", forecast_clicks="100001"))

    def test_cpc_zero_clicks_is_not_calculated(self):
        with self.assertRaisesRegex(ValueError, "positive forecast_clicks"):
            evaluate_quote(self.base(quote_type="CPC", forecast_clicks="0"))
    def test_cpd_requires_days_and_guaranteed_impressions(self):
        result = evaluate_quote(self.base(quote_type="CPD", quoted_rate="10000", days_included="5"))
        self.assertEqual(result["media_cost"], "50000.00")
        self.assertEqual(result["status"], "calculated")


if __name__ == "__main__":
    unittest.main()
