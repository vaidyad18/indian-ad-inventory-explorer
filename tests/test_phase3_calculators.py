import sys
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import normalize_publisher_quotes as quotes
import calculate_inventory_valuation as valuation


class QuoteNormalizationTests(unittest.TestCase):
    def base(self, model, rate, **extra):
        row = {"property": "Test Publisher", "inventory_scope": "India web",
               "rate_model": model, "quoted_rate": str(rate), "currency": "INR",
               "gross_or_net": "net", "tax_rate_percent": ""}
        row.update(extra)
        return row

    def test_cpm_keeps_quoted_rate(self):
        result = quotes.calculate(self.base("CPM", 120))
        self.assertEqual(result["comparable_value"], "120.00")
        self.assertEqual(result["status"], "calculated")

    def test_cpd_uses_guaranteed_impressions(self):
        result = quotes.calculate(self.base("CPD", 50000, guaranteed_impressions="1000000"))
        self.assertEqual(result["comparable_value"], "50.00")
        self.assertEqual(result["impression_basis"], "guaranteed")

    def test_cpc_uses_ctr_percentage(self):
        result = quotes.calculate(self.base("CPC", 2.5, ctr_percent="1"))
        self.assertEqual(result["comparable_value"], "25.00")

    def test_cpcv_is_not_mislabeled_as_impression_cpm(self):
        result = quotes.calculate(self.base("CPCV", "0.08"))
        self.assertEqual(result["comparable_value"], "80.00")
        self.assertEqual(result["comparable_metric"], "quoted cost per 1,000 completed views")

    def test_non_finite_quote_rate_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "quoted_rate must be finite"):
            quotes.calculate(self.base("CPM", "NaN"))

    def test_negative_quote_rate_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "quoted_rate cannot be negative"):
            quotes.calculate(self.base("CPM", "-1"))

    def test_non_inr_quote_requires_conversion(self):
        row = self.base("CPM", "100")
        row["currency"] = "USD"
        result = quotes.calculate(row)
        self.assertEqual(result["status"], "currency_conversion_required")

    def test_cpc_ctr_above_100_percent_is_not_normalized(self):
        result = quotes.calculate(self.base("CPC", "2", ctr_percent="101"))
        self.assertEqual(result["status"], "insufficient_data")

    def test_tax_above_100_percent_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "tax_rate_percent must be between 0 and 100"):
            quotes.calculate(self.base("CPM", "100", tax_rate_percent="101"))
    def test_cpd_without_guarantee_is_not_normalized(self):
        result = quotes.calculate(self.base("CPD", 50000))
        self.assertEqual(result["status"], "insufficient_data")


class InventoryValuationTests(unittest.TestCase):
    def base(self):
        return {
            "property": "Test Publisher", "priority": "P1", "scenario": "Base",
            "audience_metric_value": "", "audience_metric_unit": "",
            "audience_source": "", "audience_period": "", "audience_scope": "",
            "monthly_eligible_ad_impressions": "1000000",
            "fill_rate_percent": "50", "net_cpm": "100", "currency": "INR",
            "assumptions_and_evidence": "Synthetic unit test inputs only"
        }

    def test_monthly_and_annualized_revenue(self):
        result = valuation.evaluate(self.base())
        self.assertEqual(result["monthly_revenue_estimate"], "50000.00")
        self.assertEqual(result["annualized_run_rate"], "600000.00")
        self.assertEqual(result["status"], "calculated")

    def test_fill_rate_above_100_is_rejected(self):
        row = self.base()
        row["fill_rate_percent"] = "101"
        with self.assertRaises(ValueError):
            valuation.evaluate(row)

    def test_missing_impressions_is_not_inferred_from_audience(self):
        row = self.base()
        row["monthly_eligible_ad_impressions"] = ""
        row["audience_metric_value"] = "5000000"
        result = valuation.evaluate(row)
        self.assertEqual(result["status"], "insufficient_data")

    def test_non_inr_valuation_requires_conversion(self):
        row = self.base()
        row["currency"] = "USD"
        result = valuation.evaluate(row)
        self.assertEqual(result["status"], "currency_conversion_required")
        self.assertEqual(result["monthly_revenue_estimate"], "")

    def test_zero_impressions_are_rejected(self):
        row = self.base()
        row["monthly_eligible_ad_impressions"] = "0"
        with self.assertRaisesRegex(ValueError, "impressions and net CPM must be positive"):
            valuation.evaluate(row)
    def test_non_finite_impressions_are_rejected(self):
        row = self.base()
        row["monthly_eligible_ad_impressions"] = "Infinity"
        with self.assertRaisesRegex(ValueError, "must be a finite number"):
            valuation.evaluate(row)

    def test_nan_fill_rate_is_rejected(self):
        row = self.base()
        row["fill_rate_percent"] = "NaN"
        with self.assertRaisesRegex(ValueError, "must be a finite number"):
            valuation.evaluate(row)

    def test_non_finite_net_cpm_is_rejected(self):
        row = self.base()
        row["net_cpm"] = "Infinity"
        with self.assertRaisesRegex(ValueError, "must be a finite number"):
            valuation.evaluate(row)


if __name__ == "__main__":
    unittest.main()
