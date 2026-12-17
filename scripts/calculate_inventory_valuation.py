#!/usr/bin/env python3
"""Calculate transparent publisher inventory revenue scenarios from supplied inputs."""
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "phase3_inventory_valuation_template.csv"
OUTPUT = ROOT / "data" / "phase3_inventory_valuation_results.csv"
REQUIRED = ("monthly_eligible_ad_impressions", "fill_rate_percent", "net_cpm", "currency")

def dec(row, key):
    raw = (row.get(key) or "").strip().replace(",", "")
    if not raw:
        return None
    try:
        return Decimal(raw)
    except InvalidOperation as exc:
        raise ValueError(f"{row.get('property')} / {row.get('scenario')}: invalid {key}={raw!r}") from exc

def evaluate(row):
    out = {k: row.get(k, "") for k in (
        "property", "priority", "scenario", "audience_metric_value",
        "audience_metric_unit", "audience_source", "audience_period",
        "audience_scope", "monthly_eligible_ad_impressions",
        "fill_rate_percent", "net_cpm", "currency", "assumptions_and_evidence"
    )}
    missing = [k for k in REQUIRED if not (row.get(k) or "").strip()]
    out.update({"monthly_revenue_estimate": "", "annualized_run_rate": "",
                "status": "insufficient_data", "validation_note": ""})
    if missing:
        out["validation_note"] = "Missing required inputs: " + ", ".join(missing)
        return out
    if (row.get("currency") or "").strip().upper() != "INR":
        out["status"] = "currency_conversion_required"
        out["validation_note"] = "Only INR scenarios are calculated; convert using an explicit dated FX rate first."
        return out
    impressions = dec(row, "monthly_eligible_ad_impressions")
    fill = dec(row, "fill_rate_percent")
    cpm = dec(row, "net_cpm")
    for key, value in (("monthly_eligible_ad_impressions", impressions), ("fill_rate_percent", fill), ("net_cpm", cpm)):
        if not value.is_finite():
            raise ValueError(f"{row.get('property')}: {key} must be a finite number")
    if impressions <= 0 or cpm <= 0:
        raise ValueError(f"{row.get('property')}: impressions and net CPM must be positive")
    if fill < 0 or fill > 100:
        raise ValueError(f"{row.get('property')}: fill_rate_percent must be between 0 and 100")
    monthly = impressions * fill / Decimal("100") * cpm / Decimal("1000")
    out["monthly_revenue_estimate"] = str(monthly.quantize(Decimal("0.01")))
    out["annualized_run_rate"] = str((monthly * 12).quantize(Decimal("0.01")))
    out["status"] = "calculated"
    out["validation_note"] = "Mechanical scenario estimate only; annualized run-rate assumes the same monthly result for 12 months."
    return out

def main():
    with SOURCE.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys()) + ["status", "validation_note"]
    output = [evaluate(r) for r in rows]
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)
    calculated = sum(r["status"] == "calculated" for r in output)
    print(f"Evaluated {len(rows)} scenarios: {calculated} calculated, {len(rows)-calculated} awaiting inputs.")
    print(f"Results: {OUTPUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
