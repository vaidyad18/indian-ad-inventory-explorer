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
        return Decimal(value)
    except InvalidOperation:
        raise ValueError(f"Invalid numeric value for {key}: {value!r}")

def money(value):
    return "" if value is None else str(value.quantize(Decimal("0.01")))

def calculate(row):
    model = (row.get("rate_model") or "").strip().upper()
    rate = number(row, "quoted_rate")
    guaranteed = number(row, "guaranteed_impressions")
    expected = number(row, "expected_impressions")
    clicks_ctr = number(row, "clicks_or_ctr_percent")
    completed = number(row, "completed_video_views")
    tax = number(row, "tax_rate_percent")
    surcharge = number(row, "targeting_surcharge")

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

    total_cost = rate
    if tax is not None:
        if tax < 0:
            raise ValueError("tax_rate_percent cannot be negative")
        total_cost = rate * (Decimal("1") + tax / Decimal("100"))
        result["tax_inclusive_cost"] = money(total_cost)

    if surcharge is not None:
        if surcharge < 0:
            raise ValueError("targeting_surcharge cannot be negative")
        total_cost += surcharge
        result["tax_inclusive_cost"] = money(total_cost)

    if model == "CPM":
        result["comparable_metric"] = "quoted CPM"
        result["comparable_value"] = money(rate)
        result["status"] = "calculated"
        result["validation_note"] = "Quoted CPM retained; confirm whether tax and surcharge are included in the quote."
    elif model == "CPD":
        if guaranteed and guaranteed > 0:
            result["comparable_metric"] = "effective CPM on guaranteed impressions"
            result["comparable_value"] = money(total_cost / guaranteed * Decimal("1000"))
            result["impression_basis"] = "guaranteed"
            result["status"] = "calculated"
            result["validation_note"] = "Derived from booked day price and explicitly guaranteed impressions; not comparable if guarantee excludes make-goods or differs in scope."
        else:
            result["validation_note"] = "CPD cannot be normalized without guaranteed_impressions."
    elif model == "CPC":
        if clicks_ctr is not None and clicks_ctr > 0:
            result["comparable_metric"] = "implied CPM from CTR"
            result["comparable_value"] = money(total_cost * (clicks_ctr / Decimal("100")) * Decimal("1000"))
            result["status"] = "calculated"
            result["validation_note"] = "CTR-based implied CPM; only comparable when CTR definition and measurement basis match."
        else:
            result["validation_note"] = "CPC cannot be normalized without clicks_or_ctr_percent (enter CTR as a percentage, e.g. 0.5)."
    elif model == "CPCV":
        if completed and completed > 0:
            result["comparable_metric"] = "effective cost per 1,000 completed views"
            result["comparable_value"] = money(total_cost / completed * Decimal("1000"))
            result["status"] = "calculated"
            result["validation_note"] = "Completed-view cost metric; not an impression CPM. Compare only with the same video completion definition."
        else:
            result["validation_note"] = "CPCV requires completed_video_views."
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
