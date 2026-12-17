#!/usr/bin/env python3
"""Normalize publisher quote inputs into comparable all-in effective CPMs.

This is a mechanical comparison aid. It does not validate inventory, guarantees,
audience quality, delivery, legal rights, or publisher authorization.
"""
import argparse
import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "data" / "phase3_quote_intake_template.csv"
DEFAULT_OUTPUT = ROOT / "data" / "phase3_quote_comparison_results.csv"
PCT_FIELDS = ("platform_fee_percent", "agency_fee_percent", "targeting_fee_percent", "tax_percent")
NUMERIC_FIELDS = PCT_FIELDS + (
    "quoted_rate", "guaranteed_impressions", "forecast_impressions",
    "forecast_clicks", "days_included", "adserving_fee_per_1000",
    "viewability_percent", "vtr_percent", "invalid_traffic_percent",
)
MONEY = Decimal("0.01")
CPM_TYPES = {"CPM", "FIXED_PACKAGE", "CPD", "CPC"}


def number(row, field, required=False):
    raw = (row.get(field) or "").strip().replace(",", "")
    if not raw:
        if required:
            raise ValueError(f"Missing required field: {field}")
        return None
    try:
        value = Decimal(raw)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid numeric value for {field}: {raw!r}") from exc
    if not value.is_finite():
        raise ValueError(f"{field} must be finite")
    return value


def money(value):
    return str(value.quantize(MONEY, rounding=ROUND_HALF_UP))


def evaluate_quote(row):
    out = dict(row)
    out.update({
        "media_cost": "", "fees_before_tax": "", "tax_amount": "",
        "all_in_cost": "", "comparison_impressions": "",
        "effective_all_in_cpm": "", "status": "", "validation_note": "",
    })
    kind = (row.get("quote_type") or "").strip().upper()
    if kind not in CPM_TYPES:
        out["status"] = "unsupported_quote_type"
        out["validation_note"] = "quote_type must be CPM, FIXED_PACKAGE, CPC or CPD."
        return out
    rate = number(row, "quoted_rate", required=True)
    if rate < 0:
        raise ValueError("quoted_rate cannot be negative")
    currency = (row.get("currency") or "").strip().upper()
    if currency != "INR":
        out["status"] = "currency_conversion_required"
        out["validation_note"] = "Only INR quotes are normalized; convert using an explicit dated FX rate first."
        return out

    fees = {field: number(row, field) or Decimal("0") for field in PCT_FIELDS}
    for field, value in fees.items():
        if value < 0 or value > 100:
            raise ValueError(f"{field} must be between 0 and 100")
    adserving = number(row, "adserving_fee_per_1000") or Decimal("0")
    if adserving < 0:
        raise ValueError("adserving_fee_per_1000 cannot be negative")
    for field in ("viewability_percent", "vtr_percent", "invalid_traffic_percent"):
        value = number(row, field)
        if value is not None and not 0 <= value <= 100:
            raise ValueError(f"{field} must be between 0 and 100")

    if kind == "CPM":
        guaranteed = number(row, "guaranteed_impressions")
        impressions = guaranteed if guaranteed is not None else number(row, "forecast_impressions")
        if impressions is None or impressions <= 0:
            raise ValueError("CPM quote requires positive guaranteed_impressions or forecast_impressions")
        media_cost = rate * impressions / Decimal("1000")
    elif kind == "FIXED_PACKAGE":
        impressions = number(row, "guaranteed_impressions")
        if impressions is None or impressions <= 0:
            raise ValueError("FIXED_PACKAGE requires positive guaranteed_impressions")
        media_cost = rate
    elif kind == "CPC":
        clicks = number(row, "forecast_clicks", required=True)
        guaranteed = number(row, "guaranteed_impressions")
        impressions = guaranteed if guaranteed is not None else number(row, "forecast_impressions")
        if clicks <= 0 or impressions is None or impressions <= 0:
            raise ValueError("CPC requires positive forecast_clicks and positive impression basis")
        if clicks > impressions:
            raise ValueError("forecast_clicks cannot exceed the impression basis")
        media_cost = rate * clicks
    else:  # CPD
        days = number(row, "days_included", required=True)
        impressions = number(row, "guaranteed_impressions")
        if days <= 0 or impressions is None or impressions <= 0:
            raise ValueError("CPD requires positive days_included and guaranteed_impressions")
        media_cost = rate * days

    percentage_fees = sum(fees.values(), Decimal("0")) - fees["tax_percent"]
    fee_cost = media_cost * percentage_fees / Decimal("100")
    fee_cost += adserving * impressions / Decimal("1000")
    taxable = media_cost + fee_cost
    tax_cost = taxable * fees["tax_percent"] / Decimal("100")
    total = taxable + tax_cost
    effective_cpm = total / impressions * Decimal("1000")

    out.update({
        "media_cost": money(media_cost),
        "fees_before_tax": money(fee_cost),
        "tax_amount": money(tax_cost),
        "all_in_cost": money(total),
        "comparison_impressions": str(impressions),
        "effective_all_in_cpm": money(effective_cpm),
        "status": "calculated",
        "validation_note": "Mechanical estimate using supplied impression basis; forecast is not a delivery guarantee. Confirm fee bases and tax treatment in contract.",
    })
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=TEMPLATE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    with args.input.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        fields = list(reader.fieldnames or []) + [
            "media_cost", "fees_before_tax", "tax_amount", "all_in_cost",
            "comparison_impressions", "effective_all_in_cpm", "status", "validation_note",
        ]
    results = []
    for row in rows:
        try:
            results.append(evaluate_quote(row))
        except ValueError as exc:
            out = dict(row)
            out.update({key: "" for key in (
                "media_cost", "fees_before_tax", "tax_amount", "all_in_cost",
                "comparison_impressions", "effective_all_in_cpm",
            )})
            out.update({"status": "invalid_input", "validation_note": str(exc)})
            results.append(out)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)
    calculated = sum(row["status"] == "calculated" for row in results)
    print(f"Processed {len(results)} quote rows: {calculated} calculated, {len(results)-calculated} requiring correction/review.")
    print(f"Results: {args.output}")


if __name__ == "__main__":
    main()
