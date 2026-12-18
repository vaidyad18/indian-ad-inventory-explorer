import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

GENDER_LABELS = ["Male", "Female", "Unknown"]
AGE_LABELS = ["18-24", "25-34", "35-44", "45-54", "55+"]
INCOME_LABELS = [
    "Premium (₹1,00,000+)",
    "Upper-Middle (₹60,000-99,999)",
    "Middle (₹30,000-59,999)",
    "Lower-Middle (₹15,000-29,999)",
    "Value (under ₹15,000)",
]
METROS = ["Mumbai", "Delhi NCR", "Bengaluru", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad"]
LANGUAGES = [
    "Hindi", "English", "Tamil", "Telugu", "Kannada", "Malayalam",
    "Bengali", "Marathi", "Gujarati", "Punjabi", "Odia",
]
STATES = [
    "Maharashtra", "Delhi NCR", "Karnataka", "Telangana", "Tamil Nadu",
    "West Bengal", "Uttar Pradesh", "Kerala", "Gujarat", "Punjab",
    "Andhra Pradesh", "Odisha", "Bihar", "Rajasthan", "Madhya Pradesh",
]
STATE_BASE = {
    "Hindi": {"Delhi NCR": .07, "Uttar Pradesh": .18, "Bihar": .08, "Rajasthan": .06, "Madhya Pradesh": .06, "Maharashtra": .05, "Punjab": .03},
    "English": {"Maharashtra": .10, "Delhi NCR": .08, "Karnataka": .06, "Telangana": .05, "Tamil Nadu": .05, "West Bengal": .04, "Gujarat": .035, "Kerala": .025, "Punjab": .02, "Uttar Pradesh": .05},
    "Tamil": {"Tamil Nadu": .34, "Karnataka": .035, "Kerala": .025, "Maharashtra": .025, "Delhi NCR": .02},
    "Telugu": {"Telangana": .19, "Andhra Pradesh": .20, "Karnataka": .025, "Maharashtra": .02, "Delhi NCR": .015},
    "Kannada": {"Karnataka": .30, "Maharashtra": .035, "Telangana": .02, "Tamil Nadu": .02, "Delhi NCR": .015},
    "Malayalam": {"Kerala": .31, "Karnataka": .035, "Tamil Nadu": .025, "Maharashtra": .02, "Delhi NCR": .015},
    "Bengali": {"West Bengal": .28, "Tripura": .02, "Assam": .025, "Delhi NCR": .02, "Maharashtra": .02},
    "Marathi": {"Maharashtra": .31, "Goa": .015, "Karnataka": .02, "Delhi NCR": .02},
    "Gujarati": {"Gujarat": .28, "Maharashtra": .04, "Rajasthan": .02, "Delhi NCR": .02},
    "Punjabi": {"Punjab": .17, "Delhi NCR": .07, "Haryana": .04, "Rajasthan": .02},
    "Odia": {"Odisha": .25, "West Bengal": .025, "Delhi NCR": .02},
}
METRO_BASE = {
    "north": [15, 20, 8, 8, 7, 9, 12, 21],
    "west": [25, 15, 8, 8, 6, 18, 7, 13],
    "south": [9, 8, 16, 20, 22, 7, 8, 10],
    "east": [12, 18, 8, 8, 7, 8, 29, 10],
    "national": [18, 17, 12, 12, 11, 11, 9, 10],
}

# Explicit per-property priors. Each demographic vector sums to 100.
# They are differentiated by content proposition and are always labelled estimated.
P = {
 "jio": dict(categories=["Entertainment","Sports","Kids","News","Music","Regional"], languages=["Hindi","English","Tamil","Telugu","Kannada","Malayalam","Bengali","Marathi","Gujarati","Punjabi","Odia"], platforms=["Android","iOS","Web","CTV/Smart TV"], media=["Video","Display"], env=["OTT","CTV"], metro=.43, region="national", gender=[48,47,5], age=[22,34,22,14,8], income=[17,25,31,18,9], floor=.70, affinities=["Cricket fans","Movie buffs","Young parents","Music listeners"], premium=True),
 "dramabox": dict(categories=["Entertainment"], languages=["Hindi","English"], platforms=["Android","iOS"], media=["Video"], env=["OTT"], metro=.35, region="north", gender=[42,53,5], age=[35,38,16,8,3], income=[8,16,32,27,17], floor=.62, affinities=["Short-drama viewers","Romance fans","Mobile-first viewers"], premium=False),
 "aaj_tak": dict(categories=["News","Regional","Sports","Entertainment"], languages=["Hindi","English"], platforms=["Android","iOS","Web"], media=["Video","Display"], env=["App","Web/mWeb"], metro=.40, region="north", gender=[62,33,5], age=[18,29,24,17,12], income=[15,22,31,21,11], floor=.68, affinities=["News followers","Politics followers","Cricket fans","Current-affairs readers"], premium=False),
 "zee5": dict(categories=["Entertainment","Kids","Music","Regional","Sports"], languages=["Hindi","English","Tamil","Telugu","Kannada","Malayalam","Bengali","Marathi"], platforms=["Android","iOS","Web","CTV/Smart TV"], media=["Video","Display"], env=["OTT","CTV"], metro=.42, region="national", gender=[49,46,5], age=[22,35,23,13,7], income=[18,26,32,17,7], floor=.70, affinities=["Movie buffs","TV-series fans","Young parents","Regional-content viewers"], premium=True),
 "viki": dict(categories=["Entertainment","Regional"], languages=["English","Hindi"], platforms=["Android","iOS","Web"], media=["Video"], env=["OTT"], metro=.38, region="national", gender=[38,57,5], age=[30,35,19,10,6], income=[20,28,29,16,7], floor=.62, affinities=["K-drama fans","Asian-drama viewers","Movie buffs"], premium=False),
 "jiotv_plus": dict(categories=["Entertainment","Sports","Kids","News","Music","Regional"], languages=["Hindi","English","Tamil","Telugu","Kannada","Malayalam","Bengali","Marathi"], platforms=["Android","iOS","Web","CTV/Smart TV"], media=["Video"], env=["OTT","CTV"], metro=.39, region="national", gender=[55,40,5], age=[20,30,23,17,10], income=[14,22,32,21,11], floor=.62, affinities=["Live-TV viewers","Cricket fans","Movie buffs","Regional-content viewers"], premium=False),
 "sun_nxt": dict(categories=["Entertainment","Music","Regional"], languages=["Tamil","Telugu","Malayalam","Kannada","Hindi","English"], platforms=["Android","iOS","Web","CTV/Smart TV"], media=["Video"], env=["OTT"], metro=.34, region="south", gender=[50,46,4], age=[21,33,24,15,7], income=[13,20,32,23,12], floor=.62, affinities=["South-Indian entertainment fans","Movie buffs","Music listeners","Regional-content viewers"], premium=False),
 "plex": dict(categories=["Entertainment","Kids","Music"], languages=["English","Hindi"], platforms=["Android","iOS","Web","CTV/Smart TV"], media=["Video"], env=["OTT"], metro=.37, region="national", gender=[55,40,5], age=[24,34,21,13,8], income=[22,29,27,15,7], floor=.62, affinities=["Movie buffs","Cord-cutters","International-content viewers"], premium=False),
 "soda_reels": dict(categories=["Entertainment"], languages=["Hindi","English"], platforms=["Android","iOS"], media=["Video"], env=["OTT"], metro=.33, region="north", gender=[44,51,5], age=[38,35,17,8,2], income=[9,16,32,27,16], floor=.62, affinities=["Short-drama viewers","Romance fans","Mobile-first viewers"], premium=False),
 "fun_drama": dict(categories=["Entertainment"], languages=["Hindi","English"], platforms=["Android"], media=["Video"], env=["App"], metro=.30, region="north", gender=[43,52,5], age=[40,35,16,7,2], income=[8,15,31,28,18], floor=.60, affinities=["Short-drama viewers","Mobile-first viewers"], premium=False),
 "coolita": dict(categories=["Entertainment","Music"], languages=["English","Hindi"], platforms=["CTV/Smart TV","Android"], media=["Video"], env=["CTV"], metro=.24, region="national", gender=[60,35,5], age=[15,25,24,20,16], income=[18,23,29,19,11], floor=.60, affinities=["FAST-channel viewers","Movie buffs"], premium=False, exclude=True, exclude_reason="Public listing highlights non-India regions; India availability and audience are unproven."),
 "browsehere": dict(categories=["Utilities"], languages=["English","Hindi"], platforms=["CTV/Smart TV","Android"], media=[], env=["CTV"], metro=.25, region="national", gender=[65,30,5], age=[15,25,24,20,16], income=[18,23,29,19,11], floor=.60, affinities=["Smart-TV users","Browser users"], premium=False, exclude=True, exclude_reason="Browser utility with ad-blocking functionality, not a publisher inventory property."),
 "tcl": dict(categories=["Entertainment","Kids","News","Music"], languages=["English","Hindi"], platforms=["CTV/Smart TV","Android"], media=["Video"], env=["CTV"], metro=.31, region="national", gender=[53,42,5], age=[18,30,24,18,10], income=[18,24,30,18,10], floor=.62, affinities=["FAST-channel viewers","Family viewers","Movie buffs"], premium=False),
 "jio_stb": dict(categories=["Utilities"], languages=["Hindi","English"], platforms=["CTV/Smart TV"], media=[], env=["CTV"], metro=.35, region="national", gender=[55,40,5], age=[17,29,25,18,11], income=[15,22,31,21,11], floor=.60, affinities=["Set-top-box households","Live-TV viewers"], premium=False),
 "xiaomi": dict(categories=["Entertainment","News","Music","Regional"], languages=["Hindi","English","Tamil","Telugu","Kannada","Malayalam"], platforms=["CTV/Smart TV","Android"], media=["Video"], env=["CTV"], metro=.32, region="south", gender=[55,40,5], age=[19,31,23,17,10], income=[15,23,31,20,11], floor=.62, affinities=["FAST-channel viewers","Smart-TV users","News followers"], premium=False),
 "samsung": dict(categories=["Entertainment","News","Sports","Kids","Music","Lifestyle"], languages=["English","Hindi","Tamil","Telugu","Kannada","Malayalam","Bengali"], platforms=["CTV/Smart TV"], media=["Video","Display"], env=["CTV"], metro=.46, region="national", gender=[53,42,5], age=[18,29,24,18,11], income=[22,28,27,15,8], floor=.80, affinities=["Smart-TV households","Sports fans","Movie buffs","News followers"], premium=True),
 "movieark": dict(categories=["Entertainment"], languages=["Hindi","English"], platforms=["CTV/Smart TV","Android"], media=["Video"], env=["CTV"], metro=.28, region="national", gender=[57,38,5], age=[22,32,22,15,9], income=[13,21,32,22,12], floor=.62, affinities=["Movie buffs","Live-TV viewers"], premium=False),
 "moneycontrol": dict(categories=["Finance","News","Lifestyle"], languages=["English","Hindi"], platforms=["Web"], media=["Display","Video"], env=["Web/mWeb"], metro=.56, region="west", gender=[67,29,4], age=[14,29,27,18,12], income=[27,30,25,12,6], floor=.72, affinities=["Investors","Market watchers","Business readers","Auto intenders"], premium=False),
 "newsbytes": dict(categories=["News","Lifestyle"], languages=["English","Hindi"], platforms=["Web"], media=["Display"], env=["Web/mWeb"], metro=.43, region="north", gender=[58,37,5], age=[22,34,23,14,7], income=[17,25,30,18,10], floor=.65, affinities=["News followers","Young professionals","Current-affairs readers"], premium=False),
 "cricbuzz": dict(categories=["Sports","News"], languages=["English","Hindi"], platforms=["Web"], media=["Display"], env=["Web/mWeb"], metro=.50, region="national", gender=[72,24,4], age=[22,36,22,13,7], income=[19,27,29,17,8], floor=.65, affinities=["Cricket fans","Sports bettors (interest only)","Fantasy-sports followers","Auto intenders"], premium=False),
 "navbharat_times": dict(categories=["News","Regional","Lifestyle"], languages=["Hindi","English"], platforms=["Web"], media=["Display"], env=["Web/mWeb"], metro=.43, region="north", gender=[65,31,4], age=[18,31,24,16,11], income=[12,21,31,23,13], floor=.65, affinities=["Hindi-news readers","Politics followers","Family households"], premium=False),
 "learncbse": dict(categories=["Education"], languages=["Hindi","English"], platforms=["Web"], media=["Display"], env=["Web/mWeb"], metro=.35, region="north", gender=[54,42,4], age=[29,34,18,11,8], income=[10,18,31,25,16], floor=.60, affinities=["Students","Parents","Teachers","Exam-preparation seekers"], premium=False),
 "hindustan_times": dict(categories=["News","Lifestyle","Finance"], languages=["English","Hindi"], platforms=["Web"], media=["Display"], env=["Web/mWeb"], metro=.53, region="north", gender=[63,33,4], age=[16,31,25,17,11], income=[25,29,26,13,7], floor=.65, affinities=["News followers","Business readers","Auto intenders","Young professionals"], premium=False),
 "live_hindustan": dict(categories=["News","Regional","Lifestyle"], languages=["Hindi"], platforms=["Web"], media=["Display"], env=["Web/mWeb"], metro=.39, region="north", gender=[66,30,4], age=[17,29,24,17,13], income=[11,20,31,24,14], floor=.62, affinities=["Hindi-news readers","Politics followers","Family households"], premium=False),
 "jagran": dict(categories=["News","Regional","Lifestyle"], languages=["Hindi","English"], platforms=["Web"], media=["Display"], env=["Web/mWeb"], metro=.40, region="north", gender=[64,32,4], age=[18,30,24,16,12], income=[12,21,31,23,13], floor=.62, affinities=["Hindi-news readers","Politics followers","Regional-content readers"], premium=False),
 "eenadu": dict(categories=["News","Regional"], languages=["Telugu"], platforms=["Web"], media=["Display"], env=["Web/mWeb"], metro=.32, region="south", gender=[65,31,4], age=[17,29,24,17,13], income=[11,20,31,24,14], floor=.62, affinities=["Telugu-news readers","Regional-content readers","Family households"], premium=False),
}

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def json_text(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))

def pct_map(labels, values):
    if len(labels) != len(values) or sum(values) != 100:
        raise ValueError(f"Percentages must sum to 100: {labels}={values}")
    return dict(zip(labels, values))


def distribute(weights):
    raw = [max(0.01, float(x)) for x in weights]
    exact = [x * 100 / sum(raw) for x in raw]
    result = [int(x) for x in exact]
    for i in sorted(range(len(exact)), key=lambda n: exact[n] - result[n], reverse=True)[:100 - sum(result)]:
        result[i] += 1
    return result


def audience_profile(categories, environments, salt):
    """Category/device planning heuristic with stable property-specific variation.

    These are modeled priors, not measured publisher audience data. The property
    key only seeds small deterministic variation; it is not a demographic claim.
    """
    cats = set(categories)
    video = bool({"OTT", "CTV"} & set(environments))
    gender = [48, 47, 5] if video else [57, 39, 4]
    age = [22, 34, 22, 14, 8] if video else [19, 31, 24, 16, 10]
    income = [17, 25, 31, 18, 9] if video else [15, 23, 31, 20, 11]
    if "Sports" in cats:
        gender, age = [66, 30, 4], [24, 35, 22, 12, 7]
    elif "Finance" in cats:
        gender, age, income = [62, 34, 4], [13, 28, 27, 19, 13], [27, 30, 25, 12, 6]
    elif "Education" in cats or "Kids" in cats:
        age, income = [28, 34, 19, 11, 8], [10, 18, 31, 25, 16]
    elif "Regional" in cats and "Entertainment" not in cats:
        income = [11, 20, 31, 24, 14]
    for dimension, vector in enumerate((gender, age, income)):
        offsets = [((salt * (i + 5) + dimension * 19 + i * i * 7) % 13) - 6 for i in range(len(vector))]
        adjusted = [max(1, value + offset) for value, offset in zip(vector, offsets)]
        if dimension == 0:
            adjusted[-1] = max(1, vector[-1] + offsets[-1] // 3)
        if dimension == 1:
            adjusted[-1] = max(1, vector[-1] + offsets[-1] // 2)
        vector[:] = adjusted
    return distribute(gender), distribute(age), distribute(income)


def stable_profile_seed(property_key):
    return sum((index + 1) * ord(char) for index, char in enumerate(property_key))

def build_state_shares(languages):
    # Language-led state weighting, then a cautious 0.75 India coverage envelope.
    totals = defaultdict(float)
    chosen = [x for x in languages if x in STATE_BASE]
    if not chosen:
        return {}
    weights = [0.55 if i == 0 else 0.45 / (len(chosen)-1) if len(chosen)>1 else 0 for i in range(len(chosen))]
    if len(chosen) == 1:
        weights = [1.0]
    for weight, language in zip(weights, chosen):
        for state, share in STATE_BASE[language].items():
            totals[state] += share * weight
    scale = 0.75
    return {state: round(value * scale, 4) for state, value in totals.items() if value > 0.006}

def metro_distribution(region, salt):
    base = METRO_BASE[region][:]
    # Small deterministic, bounded property-specific variation avoids cloned splits.
    varied = [max(2, value + (((salt * (i+3)) % 7) - 3)) for i, value in enumerate(base)]
    total = sum(varied)
    values = [round(x * 100 / total, 2) for x in varied]
    values[-1] = round(100 - sum(values[:-1]), 2)
    return dict(zip(METROS, values))

def methods_for(profile, phase2, audience, has_verified_media):
    env_conf = "High" if phase2.get("evidence_confidence") == "high" else "Medium" if phase2.get("evidence_confidence") == "medium" else "Low"
    return {
      "Platform": {"status":"Estimated", "method":"Publisher/app-store device availability and the inventory environment were mapped to Android, iOS, Web and/or CTV/Smart TV. Exact monetised device supply still requires publisher confirmation.", "confidence":env_conf},
      "Media type": {"status":"Known" if has_verified_media else "Estimated", "method":"Official ad-format documentation where found; otherwise inferred from the property's content and delivery surface. A content video stream is not proof of a sellable video ad format.", "confidence":env_conf if has_verified_media else "Low"},
      "Environment": {"status":"Known" if phase2.get("source_type") != "OTT" or "Aaj Tak" not in phase2.get("source_property_name","") else "Estimated", "method":"Normalized from the supplied type; Aaj Tak Live TV App is mapped to App based on its product name while the source type says OTT.", "confidence":env_conf},
      "Geography": {"status":"Estimated", "method":"India scope comes from the assignment source inventory; state availability weights are inferred from language and publisher focus, not measured state-level uniques.", "confidence":"Low"},
      "Content category": {"status":"Estimated", "method":"Publisher/product description and editorial proposition mapped to the fixed assignment taxonomy.", "confidence":"Medium" if phase2.get("evidence_confidence") in {"high","medium"} else "Low"},
      "Language(s)": {"status":"Estimated", "method":"Publisher's known language proposition and regional editorial focus; not an impression-level language report.", "confidence":"Medium" if len(profile["languages"]) == 1 else "Low"},
      "Floor CPM (₹)": {"status":"Estimated", "method":"Source indicative CPM multiplied by a property-specific 60%-80% planning factor. This is a negotiation scenario, not a publisher quote or market-clearing floor.", "confidence":"Low"},
      "Gender split": {"status":"Estimated", "method":"Reproducible category/device heuristic with deterministic variation; no publisher-level panel data supplied.", "confidence":"Low"},
      "Age bands": {"status":"Estimated", "method":"Reproducible category/device heuristic with deterministic variation; no measured age panel supplied.", "confidence":"Low"},
      "Household income": {"status":"Estimated", "method":"Reproducible category/device heuristic with deterministic variation; income is not observed in source data.", "confidence":"Low"},
      "Affinities": {"status":"Estimated", "method":"Derived from editorial genre, app proposition and content consumption context; interest labels are planning hypotheses, not observed user-level segments.", "confidence":"Low"},
      "Reach by metro and filter": {"status":"Estimated", "method":"Supplied monthly-user input multiplied by an estimated Top-8-metro share, metro distribution and selected audience shares. Cross-property, device and partner overlap is not deduplicated.", "confidence":"Low"},
    }

def main():
    source = read_csv(DATA / "source_inventory.csv")
    phase2 = {r["source_row_number"]: r for r in read_csv(DATA / "phase2_inventory_review.csv")}
    audience = {r["source_row_number"]: r for r in read_csv(DATA / "audience_evidence_register.csv")}
    decisions = {r["source_row_number"]: r for r in read_csv(DATA / "final_decision_register.csv")}
    groups = defaultdict(list)
    for number, row in enumerate(source, start=1):
        raw_type = row["type"].strip()
        name = row["property_name"].strip()
        if raw_type == "OTT" and name.lower().startswith("hindi news:aaj tak"):
            env = "App"
        else:
            env = {"OTT":"OTT", "CTV":"CTV", "WEB":"Web/mWeb", "APP":"App"}[raw_type.upper()]
        normalized = next((r for r in read_csv(DATA / "normalized_inventory.csv") if r["source_row_number"] == str(number)), None)
        if not normalized:
            raise ValueError(f"Missing normalized source row {number}")
        key = normalized["brand_id_provisional"]
        groups[key].append({
            "number":number, "source":row, "env":env,
            "normalized":normalized, "phase2":phase2[str(number)],
            "audience":audience[str(number)], "decision":decisions[str(number)],
        })

    # Environment-level indicative CPM benchmark, excluding screened outliers.
    # Used only to estimate planning floors when a source rate is flagged.
    env_cpm_values = defaultdict(list)
    for group_key, group_records in groups.items():
        for item in group_records:
            cpm_value = int(item["source"]["cpm_inr"])
            if cpm_value < 240:
                env_cpm_values[item["env"]].append(cpm_value)
    env_cpm_benchmarks = {
        env: sorted(values)[len(values) // 2] if len(values) % 2 else
             (sorted(values)[len(values)//2 - 1] + sorted(values)[len(values)//2]) / 2
        for env, values in env_cpm_values.items() if values
    }

    result=[]
    for index,(key,records) in enumerate(groups.items(), start=1):
        if key not in P:
            raise ValueError(f"No explicit audience heuristic profile for {key}")
        p=P[key]
        gender_values, age_values, income_values = audience_profile(p["categories"], p["env"], stable_profile_seed(key))
        p = {**p, "gender": gender_values, "age": age_values, "income": income_values}
        for field in ("gender","age","income"):
            labels={"gender":GENDER_LABELS,"age":AGE_LABELS,"income":INCOME_LABELS}[field]
            pct_map(labels,p[field])
        envs=sorted(set(p["env"]))
        source_cpm={}
        users={}
        source_rows=[]
        source_names=[]
        urls=[]
        phase2_notes=[]
        audience_notes=[]
        quality_flags=[]
        for rec in records:
            env=rec["env"]
            source_cpm[env]=min(source_cpm.get(env,10**9),int(rec["source"]["cpm_inr"]))
            users[env]=max(users.get(env,0),int(rec["normalized"]["monthly_users_numeric"] or 0))
            source_rows.append(rec["normalized"]["source_row_id"])
            source_names.append(rec["source"]["property_name"])
            urls.extend(x.strip() for x in (rec["audience"].get("source_urls","")+";"+rec["phase2"].get("source_urls","")).split(";") if x.strip())
            if rec["phase2"].get("verified_evidence_and_findings"): phase2_notes.append(rec["phase2"]["verified_evidence_and_findings"])
            if rec["audience"].get("permitted_use"): audience_notes.append(rec["audience"]["permitted_use"])
            for flag in (rec["normalized"].get("cpm_outlier_screen_flag"),rec["normalized"].get("identity_review_flag")):
                if flag: quality_flags.append(flag)
        base_users=max(users.values()) if users else 0  # never add cross-environment brand rows
        base_cpm=min(source_cpm.values()) if source_cpm else 0
        outlier_envs = [env for env, cpm in source_cpm.items() if cpm >= 240]
        cpm_review = "REVIEW" if outlier_envs else "Within screening range"
        floor_by_env={}
        for env, source_rate in source_cpm.items():
            if source_rate >= 240:
                benchmark = env_cpm_benchmarks.get(env, source_rate * 0.70)
                floor_by_env[env] = max(1, int(min(source_rate, benchmark) * p["floor"]))
            else:
                floor_by_env[env] = max(1, int(source_rate * p["floor"]))
        premium_rule = bool(p["media"] and "Video" in p["media"] and ({"OTT", "CTV"} & set(envs)) and ({"Entertainment", "Sports", "Kids", "Regional"} & set(p["categories"])) and not outlier_envs)
        floor=min(floor_by_env.values()) if floor_by_env else 0
        state_shares=build_state_shares(p["languages"])
        all_geos=["National","Top 8 metros"]+list(state_shares)
        representative=records[0]
        phase2_status="; ".join(dict.fromkeys(r["phase2"]["phase2_status"] for r in records))
        audience_status="; ".join(dict.fromkeys(r["audience"]["audience_evidence_status"] for r in records))
        phase2_conf=max((r["phase2"]["evidence_confidence"] for r in records),key=lambda x:{"high":3,"medium":2,"low":1}.get(x,0))
        known_media=key in {"jio","zee5","samsung","moneycontrol"}
        methods=methods_for(p,representative["phase2"],representative["audience"],known_media)
        excluded=bool(p.get("exclude",False))
        inventory_status="Excluded from planner by default" if excluded else ("Ad-format evidence found; commercial qualification open" if known_media else "Conditional; India supply or ad formats require verification")
        rows_note=[]
        if outlier_envs:
            rows_note.append("CPM review: original source rate is retained for transparency but excluded from aggregate average CPM. Estimated floor is based on the non-outlier median for the same environment multiplied by this property's planning factor; this is a scenario, not a verified quote.")
        if len(records)>1: rows_note.append("Merged duplicate brand/environment source rows; original rows retained below.")
        if any(r["audience"]["audience_evidence_status"] in {"download_proxy_only","unverified_source_claim","conflicting_publisher_reporting","identity_unresolved","aggregator_overlap_unquantified"} for r in records):
            rows_note.append("Supplied monthly users are not consistently verified India MAU; interpret reach as a planning scenario.")
        if excluded: rows_note.append(p["exclude_reason"])
        if quality_flags: rows_note.append("Phase 1 statistical/identity review flag present; see source records.")
        if not any(rec["decision"].get("commercially_qualified")=="Yes" for rec in records):
            rows_note.append("Not commercially qualified for activation in the Phase 3 decision register.")
        output={
          "property_id":key.upper(),
          "property_name":records[0]["normalized"]["canonical_property_name_provisional"],
          "source_row_ids":"|".join(source_rows),
          "source_property_names":" | ".join(dict.fromkeys(source_names)),
          "source_types":"|".join(sorted(set(r["source"]["type"] for r in records))),
          "environments":"|".join(envs),
          "platforms":"|".join(p["platforms"]),
          "media_types":"|".join(p["media"]),
          "geographies":"|".join(all_geos),
          "content_categories":"|".join(p["categories"]),
          "languages":"|".join(p["languages"]),
          "affinities":"|".join(p["affinities"]),
          "source_cpm_by_environment":json_text(source_cpm),
          "floor_cpm_by_environment":json_text(floor_by_env),
          "floor_cpm_inr":floor,
          "source_cpm_inr_min":base_cpm,
          "monthly_users_by_environment":json_text(users),
          "india_monthly_users_input":base_users,
          "top8_metro_share_pct":round(p["metro"]*100,2),
          "metro_distribution_pct":json_text(metro_distribution(p["region"],index)),
          "state_distribution_pct":json_text(state_shares),
          "gender_pct":json_text(pct_map(GENDER_LABELS,p["gender"])),
          "age_pct":json_text(pct_map(AGE_LABELS,p["age"])),
          "income_pct":json_text(pct_map(INCOME_LABELS,p["income"])),
          "audience_evidence_status":audience_status,
          "audience_evidence_note":" ".join(dict.fromkeys(audience_notes)),
          "phase2_evidence_status":phase2_status,
          "phase2_evidence_note":" ".join(dict.fromkeys(phase2_notes)),
          "inventory_status":inventory_status,
          "inventory_status_reason":p.get("exclude_reason",""),
          "included_by_default":"No" if excluded else "Yes",
          "commercially_qualified":"No",
          "priority":"|".join(sorted(set(r["decision"]["priority"] for r in records))),
          "data_quality_flags":"|".join(dict.fromkeys(quality_flags)),
          "planning_notes":" ".join(rows_note + ([f"CPM review required for {', '.join(outlier_envs)}. Source CPM is retained unchanged; planning floor uses a 70% scenario and the property is excluded from the premium-video preset until verified."] if outlier_envs else [])),
          "source_urls":"|".join(dict.fromkeys(urls)),
          "field_methods":json_text(methods),
          "floor_factor":p["floor"],
          "premium_video_candidate":"Yes" if premium_rule else "No",
          "cpm_review_status":cpm_review,
          "cpm_review_environments":"|".join(outlier_envs),
        }
        result.append(output)
    result.sort(key=lambda r:(r["included_by_default"]!="Yes",r["property_name"].casefold()))
    out=DATA/"explorer_inventory.csv"
    with out.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(result[0]))
        writer.writeheader(); writer.writerows(result)
    print(f"Built {len(result)} unique properties from {len(source)} source rows.")
    print(f"Default planner inventory: {sum(r['included_by_default']=='Yes' for r in result)}; excluded/flagged: {sum(r['included_by_default']=='No' for r in result)}.")
    print(f"Wrote {out.relative_to(ROOT)}")

if __name__=="__main__":
    main()
