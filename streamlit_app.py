from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "explorer_inventory.csv"
BUILDER = ROOT / "scripts" / "build_explorer_data.py"

st.set_page_config(
    page_title="SpendOptix | Indian Ad Inventory Explorer",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

NAVY = "#15283F"
MUTED = "#66758A"


SOURCE_INPUTS = [
    ROOT / "data" / "source_inventory.csv",
    ROOT / "data" / "normalized_inventory.csv",
    ROOT / "data" / "phase2_inventory_review.csv",
    ROOT / "data" / "audience_evidence_register.csv",
    ROOT / "data" / "final_decision_register.csv",
]


def source_fingerprint() -> str:
    """Hash builder and source contents so Streamlit cache invalidates on deploy."""
    digest = hashlib.sha256()
    for path in [BUILDER, *SOURCE_INPUTS]:
        if not path.exists():
            st.error(f"Required explorer input is missing: {path.relative_to(ROOT)}")
            st.stop()
        digest.update(path.relative_to(ROOT).as_posix().encode("utf-8"))
        digest.update(path.read_bytes())
    return digest.hexdigest()


def ensure_data() -> None:
    """Always rebuild the small derived inventory on a cache miss."""
    result = subprocess.run(
        [sys.executable, str(BUILDER)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0 or not DATA_PATH.exists():
        st.error("The explorer dataset could not be built from the repository source files.")
        st.code(result.stderr or result.stdout or "No builder output.")
        st.stop()


@st.cache_data(show_spinner=False)
def load_inventory(input_fingerprint: str) -> pd.DataFrame:
    ensure_data()
    frame = pd.read_csv(DATA_PATH, keep_default_na=False)
    numeric = [
        "floor_cpm_inr", "source_cpm_inr_min", "india_monthly_users_input",
        "top8_metro_share_pct", "floor_factor",
    ]
    for column in numeric:
        frame[column] = pd.to_numeric(frame[column], errors="coerce").fillna(0)
    return frame


def split_values(value: Any) -> list[str]:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return []
    return [part.strip() for part in str(value).split("|") if part.strip()]


def parse_json(value: Any, fallback: dict | None = None) -> dict:
    try:
        result = json.loads(str(value))
        return result if isinstance(result, dict) else (fallback or {})
    except (TypeError, json.JSONDecodeError):
        return fallback or {}


def format_number(value: float | int) -> str:
    number = int(round(float(value or 0)))
    if number >= 10_000_000:
        return f"{number / 10_000_000:.2f} Cr"
    if number >= 1_000_000:
        return f"{number / 1_000_000:.2f} M"
    if number >= 100_000:
        return f"{number / 100_000:.2f} L"
    return f"{number:,}"


def format_inr(value: float | int) -> str:
    return f"₹{float(value or 0):,.0f}"


def normalised_share(record: pd.Series, field: str, selected: list[str]) -> float:
    if not selected:
        return 1.0
    shares = parse_json(record.get(field))
    amount = sum(float(shares.get(item, 0) or 0) for item in selected)
    return min(1.0, max(0.0, amount / 100.0))


def selected_environment_values(record: pd.Series, active_environments: list[str]) -> tuple[dict, dict]:
    users = parse_json(record.get("monthly_users_by_environment"))
    cpms = parse_json(record.get("source_cpm_by_environment"))
    floors = parse_json(record.get("floor_cpm_by_environment"))
    names = active_environments or list(users.keys())
    selected_users = {key: int(users[key]) for key in names if key in users}
    selected_cpms = {key: float(cpms[key]) for key in names if key in cpms}
    selected_floors = {key: float(floors[key]) for key in names if key in floors}
    return (
        {"users": selected_users, "cpms": selected_cpms, "floors": selected_floors},
        {"users": users, "cpms": cpms, "floors": floors},
    )


def base_users(record: pd.Series, environments: list[str]) -> int:
    users_by_environment = parse_json(record.get("monthly_users_by_environment"))
    selected = list(environments) if environments else list(users_by_environment.keys())
    # Never fall back to another environment when a specific environment was selected.
    # OTT and CTV are overlapping distribution surfaces, so multi-select uses max, not sum.
    selected_values = [int(users_by_environment[env]) for env in selected if env in users_by_environment]
    return max(selected_values, default=0)


def active_cpm(record: pd.Series, environments: list[str]) -> float:
    values, _ = selected_environment_values(record, environments)
    return min(values["cpms"].values(), default=float(record.get("source_cpm_inr_min", 0)))


def active_floor(record: pd.Series, environments: list[str]) -> float:
    values, _ = selected_environment_values(record, environments)
    return min(values["floors"].values(), default=float(record.get("floor_cpm_inr", 0)))


def selected_geo_share(record: pd.Series, selected_geos: list[str]) -> float:
    if not selected_geos or "National" in selected_geos:
        return 1.0
    choices = []
    if "Top 8 metros" in selected_geos:
        choices.append(float(record.get("top8_metro_share_pct", 0)) / 100.0)
    state_values = parse_json(record.get("state_distribution_pct"))
    state_sum = sum(float(state_values.get(item, 0) or 0) for item in selected_geos)
    if state_sum:
        choices.append(min(1.0, state_sum))
    # Top-8 metros overlap named states. Without a joint distribution, use the
    # largest applicable estimate instead of adding overlapping populations.
    return max(choices, default=0.0)


def audience_multiplier(record: pd.Series, filters: dict) -> float:
    return (
        normalised_share(record, "gender_pct", filters["gender"])
        * normalised_share(record, "age_pct", filters["age"])
        * normalised_share(record, "income_pct", filters["income"])
    )


def segment_user_counts(record: pd.Series, filters: dict, dimension: str) -> dict:
    """Allocate integer user counts so each segment table sums exactly to filtered reach."""
    field_by_dimension = {"gender": "gender_pct", "age": "age_pct", "income": "income_pct"}
    if dimension not in field_by_dimension:
        raise ValueError(f"Unsupported audience dimension: {dimension}")
    profile = parse_json(record.get(field_by_dimension[dimension]))
    selected = filters[dimension]
    eligible = {
        label: float(share)
        for label, share in profile.items()
        if not selected or label in selected
    }
    counts = {label: 0 for label in profile}
    weight_total = sum(eligible.values())
    target = reach_estimates(record, filters)["current_filtered"]
    if target <= 0 or weight_total <= 0:
        return counts

    exact = {label: target * share / weight_total for label, share in eligible.items()}
    allocated = {label: math.floor(value) for label, value in exact.items()}
    remainder = target - sum(allocated.values())
    order = sorted(exact, key=lambda label: (exact[label] - allocated[label], label), reverse=True)
    for label in order[:remainder]:
        allocated[label] += 1
    counts.update(allocated)
    return counts

def reach_estimates(record: pd.Series, filters: dict) -> dict:
    users = base_users(record, filters["environments"])
    multiplier = audience_multiplier(record, filters)
    india = max(1, round(users * multiplier)) if users > 0 else 0
    geo_share = selected_geo_share(record, filters["geographies"])
    within = max(1, round(india * geo_share)) if india > 0 and geo_share > 0 else 0
    metros = parse_json(record.get("metro_distribution_pct"))
    metro_reach = {
        metro: max(1, round(india * float(record.get("top8_metro_share_pct", 0)) / 100
                            * float(metros.get(metro, 0)) / 100))
        for metro in metros
        if india > 0 and float(metros.get(metro, 0)) > 0
    }
    return {
        "india_filtered": india,
        "current_filtered": within,
        "metro_reach": metro_reach,
        "base_users": users,
        "geo_share": geo_share,
    }


def property_matches(record: pd.Series, filters: dict, include_excluded: bool) -> bool:
    if record.get("included_by_default") != "Yes" and not include_excluded:
        return False
    checks = [
        ("platforms", filters["platforms"]),
        ("media_types", filters["media_types"]),
        ("environments", filters["environments"]),
        ("content_categories", filters["categories"]),
        ("languages", filters["languages"]),
        ("affinities", filters["affinities"]),
    ]
    for column, selected in checks:
        if selected and not set(selected).intersection(split_values(record.get(column))):
            return False
    if filters["geographies"] and selected_geo_share(record, filters["geographies"]) <= 0:
        return False
    floor = active_floor(record, filters["environments"])
    low, high = filters["floor_range"]
    if floor < low or floor > high:
        return False
    for selected_key, field in (("gender", "gender_pct"), ("age", "age_pct"), ("income", "income_pct")):
        if filters[selected_key] and normalised_share(record, field, filters[selected_key]) <= 0:
            return False
    if filters["premium_video_only"] and record.get("premium_video_candidate") != "Yes":
        return False
    if not filters.get("include_cpm_review", True) and record.get("cpm_review_status") == "REVIEW":
        return False
    return True


def active_filter_summary(filters: dict, default_floor_range: tuple[int, int]) -> list[str]:
    labels = []
    for key, label in [
        ("platforms", "Platform"), ("media_types", "Media"),
        ("environments", "Environment"), ("geographies", "Geography"),
        ("categories", "Category"), ("languages", "Language"),
        ("gender", "Gender"), ("age", "Age"),
        ("income", "Household income"), ("affinities", "Affinity"),
    ]:
        if filters[key]:
            labels.extend(f"{label}: {v}" for v in filters[key])
    low, high = filters["floor_range"]
    if (low, high) != default_floor_range:
        labels.append(f"Floor CPM: ₹{low}–₹{high}")
    if filters["premium_video_only"]:
        labels.append("Premium-video candidate")
    return labels


def make_result(record: pd.Series, filters: dict) -> dict:
    reach = reach_estimates(record, filters)
    gender = parse_json(record.get("gender_pct"))
    age = parse_json(record.get("age_pct"))
    income = parse_json(record.get("income_pct"))
    metros = parse_json(record.get("metro_distribution_pct"))
    return {
        "Property": record["property_name"],
        "Type": ", ".join(split_values(record["source_types"])),
        "Environment": ", ".join(split_values(record["environments"])),
        "Platform": ", ".join(split_values(record["platforms"])),
        "Media type": ", ".join(split_values(record["media_types"])) or "Not sellable",
        "Content category": ", ".join(split_values(record["content_categories"])),
        "Languages": ", ".join(split_values(record["languages"])),
        "CPM (₹)": active_cpm(record, filters["environments"]),
        "Floor CPM (₹)": active_floor(record, filters["environments"]),
        "Input users": reach["base_users"],
        "Top 8 metro %": float(record["top8_metro_share_pct"]),
        "India reach": reach["india_filtered"],
        "Filtered reach": reach["current_filtered"],
        "Male %": gender.get("Male", 0),
        "Female %": gender.get("Female", 0),
        "Unknown %": gender.get("Unknown", 0),
        "Age 18-24 %": age.get("18-24", 0),
        "Age 25-34 %": age.get("25-34", 0),
        "Age 35-44 %": age.get("35-44", 0),
        "Age 45-54 %": age.get("45-54", 0),
        "Age 55+ %": age.get("55+", 0),
        "Premium income %": income.get("Premium (₹1,00,000+)", 0),
        "Upper-middle income %": income.get("Upper-Middle (₹60,000-99,999)", 0),
        "Middle income %": income.get("Middle (₹30,000-59,999)", 0),
        "Lower-middle income %": income.get("Lower-Middle (₹15,000-29,999)", 0),
        "Value income %": income.get("Value (under ₹15,000)", 0),
        "Status": record["inventory_status"],
        "CPM review": record.get("cpm_review_status", "Not screened"),
        "_exclude_from_cpm_average": record.get("cpm_review_status") == "REVIEW",
        "India reach": reach["india_filtered"],
        "Filtered reach": reach["current_filtered"],
        "Metro reach (Top 8)": sum(reach["metro_reach"].values()),
        "_property_id": record["property_id"],
        "_metro_reach": reach["metro_reach"],
    }


def render_method_table(record: pd.Series) -> None:
    methods = parse_json(record.get("field_methods"))
    rows = []
    for field, detail in methods.items():
        rows.append({
            "Field": field,
            "Value status": detail.get("status", "Estimated"),
            "Confidence": detail.get("confidence", "Low"),
            "Method": detail.get("method", ""),
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)


def render_property_detail(record: pd.Series, filters: dict) -> None:
    st.markdown("---")
    st.subheader(f"Property detail · {record['property_name']}")
    reach = reach_estimates(record, filters)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Input monthly users", format_number(reach["base_users"]))
    col2.metric("India reach after audience filters", format_number(reach["india_filtered"]))
    col3.metric("Reach in current geography", format_number(reach["current_filtered"]))
    col4.metric("Indicative floor CPM", format_inr(active_floor(record, filters["environments"])))
    st.caption(
        "Reach is a modeled monthly-user estimate, not ad impressions or deduplicated unique reach. "
        "Cross-device and cross-publisher overlap is unknown."
    )

    left, right = st.columns([1, 1])
    with left:
        st.markdown("**Inventory profile**")
        inventory_items = [
            ("Platform", split_values(record["platforms"])),
            ("Media type", split_values(record["media_types"]) or ["No sellable format confirmed"]),
            ("Environment", split_values(record["environments"])),
            ("Geography", split_values(record["geographies"])),
            ("Content category", split_values(record["content_categories"])),
            ("Languages", split_values(record["languages"])),
            ("Affinities", split_values(record["affinities"])),
        ]
        for label, values in inventory_items:
            st.markdown(f"**{label}:** {', '.join(values)}")
        st.markdown(f"**Inventory status:** {record['inventory_status']}")
        if record["inventory_status_reason"]:
            st.warning(record["inventory_status_reason"])
        if record["premium_video_candidate"] == "Yes":
            st.info("Premium-video candidate: this is a planning classification, not an independent quality or viewability certification.")
        if record.get("cpm_review_status") == "REVIEW":
            st.warning("CPM REVIEW: original source rate is shown for transparency but excluded from the aggregate average. The estimated floor uses the non-outlier median for this environment and the property's planning factor.")
        st.markdown("**Source CPM by environment**")
        source_cpms = parse_json(record["source_cpm_by_environment"])
        floor_cpms = parse_json(record["floor_cpm_by_environment"])
        cpm_rows = [
            {"Environment": env, "Source CPM": format_inr(source_cpms.get(env, 0)),
             "Estimated floor CPM": format_inr(floor_cpms.get(env, 0))}
            for env in source_cpms
        ]
        st.dataframe(pd.DataFrame(cpm_rows), hide_index=True, use_container_width=True)
        st.markdown("**Original source rows**")
        st.write(record["source_row_ids"].replace("|", ", "))
        st.write(record["source_property_names"])
    with right:
        st.markdown("**Gender split · estimated**")
        gender = parse_json(record["gender_pct"])
        gender_counts = segment_user_counts(record, filters, "gender")
        st.dataframe(pd.DataFrame([{"Segment": k, "Share": f"{v}%", "Estimated users": format_number(gender_counts.get(k, 0))} for k,v in gender.items()]), hide_index=True, use_container_width=True)
        st.markdown("**Age bands · estimated**")
        age = parse_json(record["age_pct"])
        age_counts = segment_user_counts(record, filters, "age")
        st.dataframe(pd.DataFrame([{"Age": k, "Share": f"{v}%", "Estimated users": format_number(age_counts.get(k, 0))} for k,v in age.items()]), hide_index=True, use_container_width=True)
        st.markdown("**Household income · estimated**")
        income = parse_json(record["income_pct"])
        income_counts = segment_user_counts(record, filters, "income")
        st.dataframe(pd.DataFrame([{"Monthly household income": k, "Share": f"{v}%", "Estimated users": format_number(income_counts.get(k, 0))} for k,v in income.items()]), hide_index=True, use_container_width=True)
        st.caption("Each segment table applies the other active audience filters and current geography. Its estimated user counts reconcile to the reach shown above; rounding may cause a difference of one or two users.")

    st.markdown("**Reach by Top 8 metro · estimated**")
    metro_values = reach["metro_reach"]
    metro_frame = pd.DataFrame(
        [{"Metro": metro, "Estimated monthly reach": count} for metro, count in metro_values.items()]
    ).set_index("Metro")
    st.bar_chart(metro_frame, use_container_width=True)

    with st.expander("How every derived field was estimated", expanded=False):
        render_method_table(record)
    with st.expander("Evidence, data quality and decision notes"):
        st.markdown("**Audience evidence status**")
        st.write(record["audience_evidence_status"] or "Not classified")
        st.write(record["audience_evidence_note"] or "No audience-specific note recorded.")
        st.markdown("**Publisher / format evidence**")
        st.write(record["phase2_evidence_status"] or "Not classified")
        st.write(record["phase2_evidence_note"] or "No publisher evidence note recorded.")
        if record["data_quality_flags"]:
            st.warning("Data quality flags: " + record["data_quality_flags"])
        if record["planning_notes"]:
            st.write(record["planning_notes"])
        urls = split_values(record["source_urls"])
        if urls:
            st.markdown("**Sources**")
            for url in urls:
                st.markdown(f"- [{url}]({url})")
    st.caption("Commercial qualification is separate from profile completeness. This property is not approved for activation unless its publisher, audience, terms, supply path and delivery evidence are validated.")


def render_results(records: pd.DataFrame, filters: dict, all_records: pd.DataFrame | None = None) -> None:
    result_rows = [make_result(row, filters) for _, row in records.iterrows()]
    frame = pd.DataFrame(result_rows)
    if frame.empty:
        st.warning("No inventory matches this combination. Try the suggestions below.")
        diagnostic_source = all_records if all_records is not None else records
        diagnostics = []
        for label, key in [("Geography", "geographies"), ("Language", "languages"), ("Gender", "gender"), ("Age", "age"), ("Income", "income"), ("Environment", "environments"), ("Media type", "media_types"), ("Content category", "categories"), ("Affinity", "affinities")]:
            if filters.get(key):
                trial = {**filters, key: []}
                count = sum(property_matches(row, trial, False) for _, row in diagnostic_source.iterrows())
                diagnostics.append((count, label))
        if diagnostics:
            best_count, best_label = max(diagnostics)
            if best_count:
                st.info(f"Relax **{best_label}** first. That change alone restores {best_count} matching properties.")
            else:
                st.caption("Try raising the floor-CPM ceiling or including CPM-review candidates.")
        return

    st.markdown("### Inventory")
    st.caption("Select a row to inspect its audience profile, pricing assumptions and evidence.")
    controls = st.columns([2.2, 1.1, 1, 1.1])
    with controls[0]:
        query = st.text_input("Search properties", placeholder="Search by publisher or property name", label_visibility="collapsed")
    if query.strip():
        searchable = frame[["Property", "Platform", "Environment", "Content category"]].fillna("").astype(str).agg(" ".join, axis=1)
        frame = frame[searchable.str.contains(query.strip(), case=False, regex=False)].copy()
    if frame.empty:
        st.info("No properties match that search. Try a shorter publisher or property name.")
        return
    with controls[1]:
        sort_columns = ["Filtered reach", "India reach", "Metro reach (Top 8)", "CPM (₹)", "Floor CPM (₹)", "Input users", "Top 8 metro %", "Male %", "Female %", "Unknown %", "Age 18-24 %", "Age 25-34 %", "Age 35-44 %", "Age 45-54 %", "Age 55+ %", "Premium income %", "Upper-middle income %", "Middle income %", "Lower-middle income %", "Value income %", "Property"]
        sort_col = st.selectbox("Sort by", sort_columns, index=0, label_visibility="collapsed")
    with controls[2]:
        direction = st.selectbox("Order", ["Highest first", "Lowest first"], label_visibility="collapsed")
    with controls[3]:
        show_all = st.toggle("All fields", value=False, help="Show audience and source columns in the table.")
    frame = frame.sort_values(sort_col, ascending=(direction == "Lowest first"), kind="stable").reset_index(drop=True)

    compact_columns = ["Property", "Platform", "Environment", "Media type", "CPM (₹)", "Floor CPM (₹)", "India reach", "Filtered reach", "Status"]
    display_columns = [c for c in frame.columns if not c.startswith("_")] if show_all else compact_columns
    display = frame[display_columns].copy()
    event = st.dataframe(
        display,
        hide_index=True,
        use_container_width=True,
        height=470,
        on_select="rerun",
        selection_mode="single-row",
        column_config={
            "CPM (₹)": st.column_config.NumberColumn(format="₹%.0f"),
            "Floor CPM (₹)": st.column_config.NumberColumn(format="₹%.0f"),
            "Input users": st.column_config.NumberColumn(format="localized"),
            "India reach": st.column_config.NumberColumn(format="localized"),
            "Filtered reach": st.column_config.NumberColumn(format="localized"),
            "Top 8 metro %": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )

    csv_bytes = display.to_csv(index=False).encode("utf-8")
    export_col, hint_col = st.columns([1, 4])
    with export_col:
        st.download_button("Download CSV", csv_bytes, "inventory-explorer-results.csv", "text/csv", use_container_width=True)
    with hint_col:
        st.caption(f"Showing {len(frame)} matching properties. The compact table keeps key buying fields visible; switch on All fields for the complete dataset.")

    metro_totals = {}
    for metro in frame["_metro_reach"]:
        for name, value in metro.items():
            metro_totals[name] = metro_totals.get(name, 0) + int(value)
    if metro_totals:
        st.markdown("**Estimated reach by metro across matching properties**")
        st.caption("Simple sum, not deduplicated across publishers or devices.")
        st.bar_chart(pd.DataFrame.from_dict(metro_totals, orient="index", columns=["Modeled monthly reach"]).sort_values("Modeled monthly reach", ascending=False))

    selected_rows = getattr(getattr(event, "selection", None), "rows", [])
    if selected_rows:
        selected = frame.iloc[int(selected_rows[0])]
        match = records[records["property_id"] == selected["_property_id"]]
        if not match.empty:
            render_property_detail(match.iloc[0], filters)


def parse_campaign_brief(text: str) -> dict:
    """Deterministic parser for common campaign-brief language."""
    value = text.lower().replace("–", "-").replace("—", "-")
    parsed = {}
    if any(token in value for token in ("women", "female")):
        parsed["gender"] = ["Female"]
    elif any(token in value for token in ("men", "male")):
        parsed["gender"] = ["Male"]
    for band in ("18-24", "25-34", "35-44", "45-54", "55+"):
        if band in value or band.replace("-", " to ") in value:
            parsed["age"] = [band]
            break
    languages = [lang for lang in ["Hindi", "English", "Tamil", "Telugu", "Kannada", "Malayalam", "Bengali", "Marathi", "Gujarati", "Punjabi", "Odia"] if lang.lower() in value]
    if languages:
        parsed["languages"] = languages
    if "metro" in value:
        parsed["geographies"] = ["Top 8 metros"]
    elif "pan india" in value or "national" in value:
        parsed["geographies"] = ["National"]
    if "video" in value:
        parsed["media_types"] = ["Video"]
    if "ott" in value:
        parsed["environments"] = ["OTT"]
    if "ctv" in value or "connected tv" in value:
        parsed["environments"] = list(dict.fromkeys(parsed.get("environments", []) + ["CTV"]))
    if "premium" in value and "video" in value:
        parsed["premium_video_only"] = True
    import re
    match = re.search(r"(?:under|below|less than|up to)\s*₹?\s*(\d{2,4})", value)
    if match:
        parsed["floor_range"] = (0, int(match.group(1)))
    return parsed


def main() -> None:
    inventory = load_inventory(source_fingerprint())

    st.markdown("""
    <style>
    :root { --ink:#172536; --muted:#718096; --line:#e8edf2; --surface:#ffffff; --soft:#f7f9fb; }
    .stApp { background:#ffffff; color:var(--ink); }
    .block-container { max-width:1320px; padding-top:2.6rem; padding-bottom:4rem; padding-left:3rem; padding-right:3rem; }
    [data-testid="stMainBlockContainer"] > div { gap:1.35rem; }
    div[data-testid="stVerticalBlock"] > div { gap:.85rem; }
    h1,h2,h3 { letter-spacing:-.035em; color:#172536; }
    h1 { font-size:1.85rem !important; font-weight:650 !important; }
    h2 { font-size:1.3rem !important; font-weight:620 !important; }
    h3 { font-size:1.05rem !important; font-weight:620 !important; }
    [data-testid="stMetric"] { background:#fff; border:1px solid var(--line); padding:18px 20px; border-radius:10px; box-shadow:0 1px 2px rgba(20,35,50,.025); }
    [data-testid="stMetricLabel"] { color:#718096; font-size:.78rem; }
    [data-testid="stMetricValue"] { color:#172536; font-size:1.45rem; }
    [data-testid="stVerticalBlockBorderWrapper"] { border-color:var(--line) !important; border-radius:12px !important; }
    div[data-testid="stExpander"] { background:#fff; border:1px solid var(--line); border-radius:12px; }
    .stButton > button, .stDownloadButton > button { border-radius:7px; min-height:2.65rem; font-weight:550; }
    [data-testid="stForm"] { border:0; padding:0; }
    [data-testid="stExpander"] summary { font-weight:600; }
    .stMarkdown p { line-height:1.55; }
    .stTextInput input, .stSelectbox [data-baseweb="select"], .stMultiSelect [data-baseweb="select"] { border-radius:8px; }
    [data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:10px; overflow:hidden; }
    small, .stCaption { color:var(--muted) !important; }
    hr { border-color:var(--line); }
    </style>
    """, unsafe_allow_html=True)
    st.markdown(
        """
        <div style="padding:8px 0 24px;border-bottom:1px solid #e9edf1;margin-bottom:8px">
          <div style="font-size:11px;letter-spacing:1.4px;color:#8290a0;font-weight:650">SPENDOPTIX · MEDIA PLANNING</div>
          <div style="font-size:32px;line-height:1.22;font-weight:650;letter-spacing:-1.2px;color:#182433;margin-top:9px">Indian Ad Inventory Explorer</div>
          <div style="font-size:14px;color:#718096;margin-top:9px;max-width:720px">Find the right OTT, CTV, app and web inventory. Compare audience fit, estimated reach and pricing in one place.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        f"{len(inventory)} properties · 30 original source rows · "
        f"{int((inventory['included_by_default']=='Yes').sum())} default planner candidates"
    )

    all_values = {
        "platforms": sorted({v for x in inventory["platforms"] for v in split_values(x)}),
        "media_types": sorted({v for x in inventory["media_types"] for v in split_values(x)}),
        "environments": sorted({v for x in inventory["environments"] for v in split_values(x)}),
        "geographies": sorted({v for x in inventory["geographies"] for v in split_values(x)}),
        "categories": sorted({v for x in inventory["content_categories"] for v in split_values(x)}),
        "languages": ["Hindi","English","Tamil","Telugu","Kannada","Malayalam","Bengali","Marathi","Gujarati","Punjabi","Odia"],
        "gender": ["Male","Female","Unknown"],
        "age": ["18-24","25-34","35-44","45-54","55+"],
        "income": list(parse_json(inventory.iloc[0]["income_pct"]).keys()),
        "affinities": sorted({v for x in inventory["affinities"] for v in split_values(x)}),
    }
    max_floor = max(300, int(inventory["floor_cpm_inr"].max() // 10 * 10 + 10))
    default_values = {
        "filter_platforms": [], "filter_media": [], "filter_environments": [],
        "filter_geographies": [], "filter_categories": [], "filter_languages": [],
        "filter_gender": [], "filter_age": [], "filter_income": [], "filter_affinities": [],
        "filter_floor": (0, max_floor), "filter_premium": False, "filter_excluded": False, "filter_cpm_review": True,
    }
    for key, value in default_values.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if "active_filters" not in st.session_state:
        st.session_state.active_filters = {
            "platforms": [], "media_types": [], "environments": [],
            "geographies": [], "categories": [], "languages": [],
            "gender": [], "age": [], "income": [], "affinities": [],
            "floor_range": (0, max_floor), "premium_video_only": False, "include_cpm_review": True,
        }
    if "shortlist" not in st.session_state:
        st.session_state.shortlist = []

    with st.expander("Paste a campaign brief", expanded=False):
        brief_text = st.text_area("Campaign brief", placeholder="Example: Reach women aged 25-34 in metro cities, Hindi and English, premium video, under ₹250 CPM.", height=90)
        if st.button("Suggest filters from brief", type="primary", disabled=not brief_text.strip()):
            suggested = parse_campaign_brief(brief_text)
            key_map = {"gender":"filter_gender", "age":"filter_age", "languages":"filter_languages", "geographies":"filter_geographies", "media_types":"filter_media", "environments":"filter_environments", "floor_range":"filter_floor", "premium_video_only":"filter_premium"}
            for field, key in key_map.items():
                if field in suggested:
                    st.session_state[key] = suggested[field]
            st.session_state.active_filters = {**st.session_state.active_filters, **suggested}
            st.success("Suggested filters applied. Review them under Refine inventory.")
            st.rerun()

    top_a, top_b = st.columns([1, 3])
    with top_a:
        if st.button("Load evaluation brief", use_container_width=True, type="primary"):
            presets = {
                "filter_platforms": [],
                "filter_media": ["Video"],
                "filter_environments": [],
                "filter_geographies": ["Top 8 metros"],
                "filter_categories": [],
                "filter_languages": ["Hindi", "English"],
                "filter_gender": ["Female"],
                "filter_age": ["25-34"],
                "filter_income": [],
                "filter_affinities": [],
                "filter_floor": (0, min(250, max_floor)),
                "filter_premium": True,
                "filter_excluded": False,
                "filter_cpm_review": False,
            }
            for key, value in presets.items():
                st.session_state[key] = value
            st.session_state.active_filters = {
                "platforms": [], "media_types": ["Video"], "environments": [],
                "geographies": ["Top 8 metros"], "categories": [], "languages": ["Hindi","English"],
                "gender": ["Female"], "age": ["25-34"], "income": [], "affinities": [],
                "floor_range": (0, min(250, max_floor)), "premium_video_only": True, "include_cpm_review": False,
            }
            st.rerun()
    with top_b:
        st.caption('Preset: women aged 25–34 in the Top 8 metros, Hindi OR English, premium-video candidates, and estimated floor CPM below ₹250. No extra environment restriction is applied.')

    if st.button("Clear all filters", use_container_width=False):
        for key, value in default_values.items():
            st.session_state[key] = value
        st.session_state.active_filters = {
            "platforms": [], "media_types": [], "environments": [],
            "geographies": [], "categories": [], "languages": [],
            "gender": [], "age": [], "income": [], "affinities": [],
            "floor_range": (0, max_floor), "premium_video_only": False,
        }
        st.rerun()

    with st.expander("Refine inventory", expanded=True):
        with st.form("inventory_filters", border=True):
            st.markdown("**Inventory filters**")
            row1 = st.columns(4)
            with row1[0]:
                st.multiselect("Platform", all_values["platforms"], key="filter_platforms")
            with row1[1]:
                st.multiselect("Media type", all_values["media_types"], key="filter_media")
            with row1[2]:
                st.multiselect("Environment", all_values["environments"], key="filter_environments")
            with row1[3]:
                st.multiselect("Geography", all_values["geographies"], key="filter_geographies")
            row2 = st.columns(3)
            with row2[0]:
                st.multiselect("Content category", all_values["categories"], key="filter_categories")
            with row2[1]:
                st.multiselect("Language(s)", all_values["languages"], key="filter_languages")
            with row2[2]:
                st.slider("Floor CPM range (₹)", 0, max_floor, key="filter_floor", step=5)
    
            st.markdown("**Audience filters**")
            row3 = st.columns(4)
            with row3[0]:
                st.multiselect("Affinity", all_values["affinities"], key="filter_affinities")
            with row3[1]:
                st.multiselect("Gender", all_values["gender"], key="filter_gender")
            with row3[2]:
                st.multiselect("Age band", all_values["age"], key="filter_age")
            with row3[3]:
                st.multiselect("Household income", all_values["income"], key="filter_income")
            options = st.columns(2)
            with options[0]:
                st.checkbox("Premium-video candidates only", key="filter_premium")
            with options[1]:
                st.checkbox("Include excluded / unresolved properties", key="filter_excluded")
            st.checkbox("Include CPM-review candidates", key="filter_cpm_review", help="Source CPMs are retained but flagged for verification.")
            submitted = st.form_submit_button("Apply filters", type="primary", use_container_width=True)
    
    if submitted:
        st.session_state.active_filters = {
            "platforms": st.session_state.filter_platforms,
            "media_types": st.session_state.filter_media,
            "environments": st.session_state.filter_environments,
            "geographies": st.session_state.filter_geographies,
            "categories": st.session_state.filter_categories,
            "languages": st.session_state.filter_languages,
            "gender": st.session_state.filter_gender,
            "age": st.session_state.filter_age,
            "income": st.session_state.filter_income,
            "affinities": st.session_state.filter_affinities,
            "floor_range": st.session_state.filter_floor,
            "premium_video_only": st.session_state.filter_premium,
            "include_cpm_review": st.session_state.filter_cpm_review,
        }

    filters = st.session_state.active_filters
    include_excluded = bool(st.session_state.filter_excluded)
    filtered = inventory[
        inventory.apply(lambda record: property_matches(record, filters, include_excluded), axis=1)
    ].copy()

    results = [make_result(row, filters) for _, row in filtered.iterrows()]
    result_frame = pd.DataFrame(results)
    if not result_frame.empty:
        qualified_rate_rows = result_frame[~result_frame["_exclude_from_cpm_average"]]
        avg_cpm = float(qualified_rate_rows["CPM (₹)"].mean()) if not qualified_rate_rows.empty else 0.0
        total_reach = int(result_frame["Filtered reach"].sum())
        avg_floor = float(result_frame["Floor CPM (₹)"].mean())
    else:
        avg_cpm = avg_floor = 0
        total_reach = 0

    st.markdown("### At a glance")
    summary = st.columns(4)
    summary[0].metric("Matching properties", len(filtered))
    summary[1].metric("Average source CPM", format_inr(avg_cpm))
    summary[2].metric("Estimated floor CPM", format_inr(avg_floor))
    summary[3].metric("Combined modeled reach", format_number(total_reach))
    st.caption("Combined reach is a simple sum across properties and may include cross-property/device overlap. It is not deduplicated. Average source CPM excludes rows flagged REVIEW; their original rates remain visible in the inventory and detail views.")

    tags = active_filter_summary(filters, (0, max_floor))
    if tags:
        st.markdown("**Active filters**")
        st.write(" · ".join(tags))
    else:
        st.caption("No active filters. Showing the default planner inventory.")

    render_results(filtered, filters, inventory)

    st.markdown("---")
    st.markdown("### Planning tools")
    st.caption("Turn your inventory shortlist into a simple campaign estimate.")
    budget_col, shortlist_col = st.columns([1, 1.4], gap="large")
    with budget_col:
        st.markdown("**Budget / impression estimate**")
        budget = st.number_input("Campaign budget (₹)", min_value=0, value=500000, step=50000)
        estimate_cpm = st.number_input("Planning CPM (₹)", min_value=1, value=max(1, int(round(avg_cpm or 150))), step=5)
        impressions = budget / estimate_cpm * 1000 if estimate_cpm > 0 else 0
        st.metric("Estimated impressions", format_number(impressions))
        st.caption("Formula: budget ÷ CPM × 1,000. This is impressions, not unique reach or guaranteed delivery.")
    with shortlist_col:
        st.markdown("**Shortlist**")
        names = sorted(filtered["property_name"].tolist()) if not filtered.empty else []
        if names:
            chosen = st.selectbox("Add a matching property", names)
            if st.button("Add to shortlist"):
                if chosen not in st.session_state.shortlist:
                    st.session_state.shortlist.append(chosen)
        else:
            st.caption("No matching properties to shortlist.")
        if st.session_state.shortlist:
            shortlist_df = inventory[inventory["property_name"].isin(st.session_state.shortlist)][["property_name","environments","platforms","media_types","floor_cpm_inr","inventory_status"]].copy()
            st.dataframe(shortlist_df, hide_index=True, use_container_width=True)
            st.download_button(
                "Export shortlist (CSV)",
                shortlist_df.to_csv(index=False).encode("utf-8"),
                "inventory-shortlist.csv",
                "text/csv",
            )
            if st.button("Clear shortlist"):
                st.session_state.shortlist = []
                st.rerun()

    with st.expander("How to interpret this explorer", expanded=False):
        st.markdown(
            """
            - **Provided input:** original property name, type, indicative CPM and monthly-user value from the supplied 30-row CSV.
            - **Estimated:** platform, media, environment details requiring mapping, geography, content categories, languages, floor CPM, audience splits, affinities and metro/state reach.
            - **Confidence:** describes confidence in the evidence/method, not the certainty of a modeled user's identity.
            - **Reach:** multiplies the source monthly-user input by estimated geography and selected demographic shares. It is not impressions, ad-addressable reach or deduplicated cross-property reach.
            - **Commercial status:** no property is marked commercially qualified unless the decision register contains that approval. The current register does not qualify any row for activation.
            - **Filters:** selections within one field use OR; separate fields use AND. Filter controls retain their values until Apply or Clear all. The evaluation preset filters on source CPM, while estimated floor CPM remains visible separately.
            """
        )
    st.caption("Built for the SpendOptix Product Owner take-home assignment. Estimates are planning hypotheses and should be replaced with publisher/panel evidence when available.")


if __name__ == "__main__":
    main()
