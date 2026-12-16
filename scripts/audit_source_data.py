#!/usr/bin/env python3
"""Reproducible Phase 1 audit for the SpendOptix source inventory.

The script preserves source values, parses monthly_users, assigns provisional
canonical labels, and flags records for review. It never changes CPM or MAU.
Run from the repository root:
  python scripts/audit_source_data.py
"""
import csv
import json
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "source_inventory.csv"
NORMALIZED = ROOT / "data" / "normalized_inventory.csv"
SUMMARY = ROOT / "data" / "phase1_audit_summary.json"

ALIASES = [
    (r"^jiohotstar$", "JioHotstar", "jio"),
    (r"^dramabox", "DramaBox", "dramabox"),
    (r"^(hindi news:)?aaj tak live tv app$", "Aaj Tak", "aaj_tak"),
    (r"^zee5", "ZEE5", "zee5"),
    (r"^viki", "Viki", "viki"),
    (r"^jiotv\+", "JioTV+", "jiotv_plus"),
    (r"^sun nxt", "Sun NXT", "sun_nxt"),
    (r"^plex", "Plex", "plex"),
    (r"^soda reels", "Soda Reels", "soda_reels"),
    (r"^fun drama", "Fun Drama", "fun_drama"),
    (r"^coolita channel$", "Coolita Channel", "coolita"),
    (r"^browser tv web - browsehere$", "BrowseHere", "browsehere"),
    (r"^tcl channel$", "TCL Channel", "tcl"),
    (r"^jio setup box$", "Jio Set-top Box", "jio"),
    (r"^xiaomi tv\+", "Xiaomi TV+", "xiaomi"),
    (r"^samsung tv plus$", "Samsung TV Plus", "samsung"),
    (r"^movieark", "MovieArk", "movieark"),
    (r"^moneycontrol\.com$", "Moneycontrol", "moneycontrol"),
    (r"^newsbytesapp\.com$", "NewsBytes", "newsbytes"),
    (r"^cricbuzz\.com$", "Cricbuzz", "cricbuzz"),
    (r"^navbharattimes\.indiatimes\.com$", "Navbharat Times", "navbharat_times"),
    (r"^learncbse\.in$", "LearnCBSE", "learncbse"),
    (r"^hindustantimes\.com$", "Hindustan Times", "hindustan_times"),
    (r"^livehindustan\.com$", "Live Hindustan", "live_hindustan"),
    (r"^jagran\.com$", "Jagran", "jagran"),
    (r"^eenadu\.net$", "Eenadu", "eenadu"),
    (r"^aajtak\.in$", "Aaj Tak", "aaj_tak"),
]
TYPE_LABEL = {"OTT": "OTT", "CTV": "CTV", "APP": "App", "WEB": "Web"}


def parse_users(raw):
    raw = (raw or "").replace(",", "").strip()
    return int(raw) if re.fullmatch(r"\d+", raw) else None


def identify(name):
    clean = " ".join((name or "").strip().split())
    for pattern, canonical, brand_id in ALIASES:
        if re.search(pattern, clean, flags=re.I):
            return canonical, brand_id
    return clean, re.sub(r"[^a-z0-9]+", "_", clean.casefold()).strip("_")


def main():
    with SOURCE.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {"property_name", "type", "cpm_inr", "monthly_users"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"CSV must contain {sorted(required)}")
        rows = list(reader)

    grouped_cpm = defaultdict(list)
    for row in rows:
        typ = (row["type"] or "").strip().upper()
        try:
            grouped_cpm[typ].append(int(row["cpm_inr"]))
        except (ValueError, TypeError):
            pass

    # A statistical screen creates candidates for external review only.
    screens = {}
    for typ, values in grouped_cpm.items():
        if len(values) > 1:
            q1, _, q3 = statistics.quantiles(values, n=4, method="inclusive")
        else:
            q1 = q3 = values[0]
        med = statistics.median(values)
        screens[typ] = max(q3 + 1.5 * (q3 - q1), med * 1.25)

    counts = Counter()
    exact_names = defaultdict(list)
    canonical_groups = defaultdict(list)
    normalized = []
    issues = []

    for source_row, row in enumerate(rows, 1):
        typ = (row["type"] or "").strip().upper()
        counts[typ] += 1
        source_name = row["property_name"]
        canonical, brand_id = identify(source_name)
        users = parse_users(row["monthly_users"])
        try:
            cpm = int(row["cpm_inr"])
        except (ValueError, TypeError):
            cpm = None

        notes = []
        if canonical.casefold() != " ".join(source_name.split()).casefold():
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

        threshold = screens.get(typ)
        cpm_review = cpm is not None and threshold is not None and cpm > threshold
        if cpm_review:
            notes.append("Statistical CPM screen candidate only; not a confirmed outlier.")
        if users is None:
            notes.append("Monthly users could not be parsed.")
            issues.append({"source_row": source_row, "issue": "monthly_users_parse_failure"})
        if cpm is None or cpm <= 0:
            notes.append("CPM missing, invalid or non-positive.")
            issues.append({"source_row": source_row, "issue": "invalid_cpm"})

        exact_names[" ".join(source_name.split()).casefold()].append(
            {"source_row": source_row, "type": TYPE_LABEL.get(typ, typ), "name": source_name})
        canonical_groups[canonical.casefold()].append(
            {"source_row": source_row, "type": TYPE_LABEL.get(typ, typ), "name": source_name})

        normalized.append({
            "source_row_id": f"SRC-{typ}-{counts[typ]:03d}",
            "source_row_number": source_row,
            "property_name": source_name,
            "type": TYPE_LABEL.get(typ, typ),
            "cpm_inr": cpm if cpm is not None else "",
            "monthly_users": row["monthly_users"],
            "monthly_users_numeric": users if users is not None else "",
            "canonical_property_name_provisional": canonical,
            "brand_id_provisional": brand_id,
            "cpm_outlier_screen_flag": "REVIEW" if cpm_review else "",
            "identity_review_flag": "REVIEW" if brand_id in {"aaj_tak", "jiotv_plus"} else "",
            "phase1_notes": " ".join(notes),
        })

    with NORMALIZED.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(normalized[0]))
        writer.writeheader()
        writer.writerows(normalized)

    exact_repeats = [v for v in exact_names.values() if len(v) > 1]
    canonical_repeats = [v for v in canonical_groups.values() if len(v) > 1]
    cpm_summary = {}
    for typ, values in grouped_cpm.items():
        q1, _, q3 = statistics.quantiles(values, n=4, method="inclusive") if len(values) > 1 else (values[0], values[0], values[0])
        median = statistics.median(values)
        threshold = screens[typ]
        cpm_summary[TYPE_LABEL.get(typ, typ)] = {
            "count": len(values), "min": min(values), "median": median, "max": max(values),
            "q1": q1, "q3": q3, "screen_threshold": threshold,
            "review_candidates": [
                {"source_row": i, "property": rows[i-1]["property_name"], "cpm_inr": int(rows[i-1]["cpm_inr"])}
                for i in range(1, len(rows)+1)
                if (rows[i-1]["type"] or "").strip().upper() == typ
                and int(rows[i-1]["cpm_inr"]) > threshold
            ],
            "note": "Screening heuristic only; public rate-card evidence is required before classifying or changing a CPM."
        }

    missing = {col: sum(not (r.get(col) or "").strip() for r in rows)
               for col in ["property_name", "type", "cpm_inr", "monthly_users"]}
    summary = {
        "phase": "Phase 1 - source data audit and normalization",
        "status": "initial_source_audit_complete_public_validation_pending",
        "record_count": len(rows),
        "type_counts": {TYPE_LABEL.get(k, k): v for k, v in counts.items()},
        "missing_cell_counts": missing,
        "exact_duplicate_row_count": len(rows) - len({tuple(r.get(c, "") for c in ["property_name", "type", "cpm_inr", "monthly_users"]) for r in rows}),
        "exact_name_repeat_groups": exact_repeats,
        "provisional_canonical_repeat_groups": canonical_repeats,
        "cpm_by_type": cpm_summary,
        "issues": issues,
        "limitations": [
            "Source values were preserved; no CPM or monthly-user correction was made.",
            "Canonical names and brand IDs are provisional pending public research.",
            "CPM candidates are not confirmed market outliers.",
            "No public CPM, MAU, India ad-eligibility, ads.txt/app-ads.txt, impression or audience verification was done in Phase 1."
        ]
    }
    SUMMARY.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Audited {len(rows)} rows. Normalized CSV: {NORMALIZED}. Summary: {SUMMARY}")


if __name__ == "__main__":
    main()
