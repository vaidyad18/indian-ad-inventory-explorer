#!/usr/bin/env python3
"""Normalize publisher quotes into comparable cost metrics.

Input: data/phase3_rate_card_comparison_template.csv
Output: data/phase3_rate_card_comparison_results.csv

Only calculates from explicit quote inputs. It never invents impressions,
converts currencies, or treats a forecast as guaranteed delivery.
"""
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "phase3_rate_card_comparison_template.csv"
OUTPUT = ROOT / "data" / "phase3_rate_card_comparison_results.csv"

def number(row, key):
    value = (row.get(key) or "").strip().replace(",", "")
    if not value:
        return None
    try:
        result = Decimal(value)
        if not result.is_finite():
            raise ValueError(f"{key} must be finite")
        return result
    except InvalidOperation:
        raise ValueError(f"Invalid numeric value for {key}: {value!r}")

def money(value):
    return "" if value is None else str(value.quantize(Decimal("0.01")))

def calculate(row):
    model = (row.get("rate_model") or "").strip().upper()
    rate = number(row, "quoted_rate")
    guaranteed = number(row, "guaranteed_impressions")
    ctr = number(row, "ctr_percent")
    tax = number(row, "tax_rate_percent")

    result = {
        "property": row.get("property", ""),
        "inventory_scope": row.get("inventory_scope", ""),
        "rate_model": model,
        "quoted_rate": row.get("quoted_rate", ""),
        "currency": row.get("currency", ""),
        "gross_or_net": row.get("gross_or_net", ""),
        "comparable_metric": "",
        "comparable_value": "",
        "impression_basis": "",
        "tax_inclusive_cost": "",
        "status": "insufficient_data",
        "validation_note": "",
    }
    if rate is None:
        result["validation_note"] = "No quote entered."
        return result
    if rate < 0:
        raise ValueError("quoted_rate cannot be negative")
    if (row.get("currency") or "").strip().upper() != "INR":
        result["status"] = "currency_conversion_required"
        result["validation_note"] = "Only INR quotes are comparable; convert with an explicit dated FX rate first."
        return result

    if tax is not None:
        if tax < 0 or tax > 100:
            raise ValueError("tax_rate_percent must be between 0 and 100")
        result["tax_inclusive_cost"] = money(rate * (Decimal("1") + tax / Decimal("100")))

    if model == "CPM":
        result["comparable_metric"] = "quoted CPM"
        result["comparable_value"] = money(rate)
        result["status"] = "calculated"
        result["validation_note"] = "Quoted CPM retained. Targeting surcharge is captured separately and is not included in this comparison; confirm gross/net and tax basis."
    elif model == "CPD":
        if guaranteed is not None and guaranteed > 0:
            result["comparable_metric"] = "effective CPM on guaranteed impressions"
            result["comparable_value"] = money(rate / guaranteed * Decimal("1000"))
            result["impression_basis"] = "guaranteed"
            result["status"] = "calculated"
            result["validation_note"] = "Derived from booked day price and explicitly guaranteed impressions; not comparable if guarantee excludes make-goods or differs in scope."
        else:
            result["validation_note"] = "CPD cannot be normalized without guaranteed_impressions."
    elif model == "CPC":
        if ctr is not None and 0 < ctr <= 100:
            result["comparable_metric"] = "implied CPM from CTR"
            result["comparable_value"] = money(rate * (ctr / Decimal("100")) * Decimal("1000"))
            result["status"] = "calculated"
            result["validation_note"] = "CTR-based implied CPM; only comparable when CTR definition and measurement basis match. Targeting surcharge is not included."
        else:
            result["validation_note"] = "CPC cannot be normalized without ctr_percent (enter CTR as a percentage, e.g. 0.5)."
    elif model == "CPCV":
        result["comparable_metric"] = "quoted cost per 1,000 completed views"
        result["comparable_value"] = money(rate * Decimal("1000"))
        result["status"] = "calculated"
        result["validation_note"] = "Assumes quoted_rate is the price per completed view. This is not an impression CPM; compare only with the same completion definition."
    else:
        result["validation_note"] = "Unknown rate_model. Use CPM, CPD, CPC or CPCV; do not infer a conversion."
    return result

def main():
    with SOURCE.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    fields = [
        "property", "inventory_scope", "rate_model", "quoted_rate", "currency",
        "gross_or_net", "comparable_metric", "comparable_value", "impression_basis",
        "tax_inclusive_cost", "status", "validation_note",
    ]
    output = []
    for row in rows:
        result = calculate(row)
        if result["status"] != "insufficient_data" or result["validation_note"] != "No quote entered.":
            output.append(result)
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)
    print(f"Processed {len(rows)} publisher rows; wrote {len(output)} quote result(s) to {OUTPUT.relative_to(ROOT)}.")

if __name__ == "__main__":
    main()
