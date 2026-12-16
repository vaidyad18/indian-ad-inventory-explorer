#!/usr/bin/env python3
"""Reproducible Phase 1 normalizer for the SpendOptix source inventory.

Preserves original source values, parses monthly_users, creates stable source
row IDs and provisional canonical labels, and marks rows for investigation.
It does not alter CPM or MAU and does not decide final duplicate consolidation.

Run from the repository root:
    python scripts/audit_source_data.py
"""
import csv
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "source_inventory.csv"
OUTPUT = ROOT / "data" / "normalized_inventory.csv"
VALID_TYPES = {"OTT", "CTV", "APP", "WEB"}
TYPE_LABEL = {"OTT": "OTT", "CTV": "CTV", "APP": "App", "WEB": "Web"}

ALIASES = [
    (r"^jiohotstar$", "JioHotstar", "jio"),
    (r"^dramabox", "DramaBox", "dramabox"),
    (r"^hindi news:aaj tak live tv app$", "Aaj Tak", "aaj_tak"),
    (r"^aaj tak live tv app$", "Aaj Tak", "aaj_tak"),
    (r"^zee5", "ZEE5", "zee5"),
    (r"^viki", "Viki", "viki"),
    (r"^jiotv\\+", "JioTV+", "jiotv_plus"),
    (r"^sun nxt", "Sun NXT", "sun_nxt"),
    (r"^plex", "Plex", "plex"),
    (r"^soda reels", "Soda Reels", "soda_reels"),
    (r"^fun drama", "Fun Drama", "fun_drama"),
    (r"^coolita channel$", "Coolita Channel", "coolita"),
    (r"^browser tv web - browsehere$", "BrowseHere", "browsehere"),
    (r"^tcl channel$", "TCL Channel", "tcl"),
    (r"^jio setup box$", "Jio Set-top Box", "jio"),
    (r"^xiaomi tv\\+", "Xiaomi TV+", "xiaomi"),
    (r"^samsung tv plus$", "Samsung TV Plus", "samsung"),
    (r"^movieark", "MovieArk", "movieark"),
    (r"^moneycontrol\\.com$", "Moneycontrol", "moneycontrol"),
    (r"^newsbytesapp\\.com$", "NewsBytes", "newsbytes"),
    (r"^cricbuzz\\.com$", "Cricbuzz", "cricbuzz"),
    (r"^navbharattimes\\.indiatimes\\.com$", "Navbharat Times", "navbharat_times"),
    (r"^learncbse\\.in$", "LearnCBSE", "learncbse"),
    (r"^hindustantimes\\.com$", "Hindustan Times", "hindustan_times"),
    (r"^livehindustan\\.com$", "Live Hindustan", "live_hindustan"),
    (r"^jagran\\.com$", "Jagran", "jagran"),
    (r"^eenadu\\.net$", "Eenadu", "eenadu"),
    (r"^aajtak\\.in$", "Aaj Tak", "aaj_tak"),
]


def parse_integer(raw):
    value = (raw or "").replace(",", "").strip()
    return int(value) if re.fullmatch(r"\\d+", value) else None


def identify(name):
    clean = " ".join((name or "").strip().split())
    for pattern, canonical, brand_id in ALIASES:
        if re.search(pattern, clean, flags=re.IGNORECASE):
            return canonical, brand_id
    key = re.sub(r"[^a-z0-9]+", "_", clean.casefold()).strip("_")
    return clean, key or "unknown"


def upper_screen(values):
    """Return a review threshold; this is not a market-price benchmark."""
    if not values:
        return None
    if len(values) == 1:
        q1 = q3 = values[0]
    else:
        q1, _, q3 = statistics.quantiles(values, n=4, method="inclusive")
    return max(q3 + 1.5 * (q3 - q1), statistics.median(values) * 1.25)


def main():
    with SOURCE.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"property_name", "type", "cpm_inr", "monthly_users"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing required CSV columns: {sorted(missing)}")
        rows = list(reader)

    cpms = defaultdict(list)
    for row in rows:
        typ = (row.get("type") or "").strip().upper()
        try:
            value = int((row.get("cpm_inr") or "").strip())
            if value > 0:
                cpms[typ].append(value)
        except ValueError:
            pass
    thresholds = {typ: upper_screen(values) for typ, values in cpms.items()}

    type_counts = Counter()
    output_rows = []
    for index, row in enumerate(rows, start=1):
        source_name = row.get("property_name") or ""
        typ = (row.get("type") or "").strip().upper()
        type_counts[typ] += 1
        canonical, brand_id = identify(source_name)
        users = parse_integer(row.get("monthly_users"))
        try:
            cpm = int((row.get("cpm_inr") or "").strip())
            if cpm <= 0:
                cpm = None
        except ValueError:
            cpm = None

        notes = []
        normalized_source_name = " ".join(source_name.strip().split())
        if canonical.casefold() != normalized_source_name.casefold():
            notes.append("Provisional canonical label; verify with public sources.")
        if typ == "OTT" and "app" in source_name.casefold():
            notes.append("Name suggests App while source type is OTT; verify environment.")
        if typ == "CTV" and "browser tv web" in source_name.casefold():
            notes.append("Name includes Web while source type is CTV; verify inventory environment.")
        if source_name.casefold() == "jiotv+":
            notes.append("Capitalization variant of JioTV+ OTT record.")
        if brand_id == "aaj_tak":
            notes.append("Aaj Tak/Aaj Tak Live TV App must consolidate to one property per assignment.")
        if brand_id in {"jio", "zee5", "jiotv_plus"}:
            notes.append("Related brand records across inventory types; assess supply and audience overlap.")
        if users is None:
            notes.append("Monthly users missing or invalid; investigate.")
        if cpm is None:
            notes.append("CPM missing or invalid; investigate.")

        threshold = thresholds.get(typ)
        cpm_review = cpm is not None and threshold is not None and cpm > threshold
        if cpm_review:
            notes.append("Statistical CPM screen candidate only; not a confirmed market outlier.")

        output_rows.append({
            "source_row_id": f"SRC-{typ}-{type_counts[typ]:03d}",
            "source_row_number": index,
            "property_name": source_name,
            "type": TYPE_LABEL.get(typ, typ),
            "cpm_inr": cpm if cpm is not None else "",
            "monthly_users": row.get("monthly_users", ""),
            "monthly_users_numeric": users if users is not None else "",
            "canonical_property_name_provisional": canonical,
            "brand_id_provisional": brand_id,
            "cpm_outlier_screen_flag": "REVIEW" if cpm_review else "",
            "identity_review_flag": "REVIEW" if brand_id in {"aaj_tak", "jiotv_plus"} else "",
            "phase1_notes": "; ".join(notes),
        })

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output_rows[0].keys()))
        writer.writeheader()
        writer.writerows(output_rows)

    print(f"Normalized {len(output_rows)} source rows into {OUTPUT}")
    print("Type counts:", {TYPE_LABEL.get(k, k): v for k, v in type_counts.items()})
    print("Source values preserved; no CPM or monthly-user corrections were made.")


if __name__ == "__main__":
    main()
