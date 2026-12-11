#!/usr/bin/env python3
"""
generate_data.py
================
Generates a synthetic — but realistically calibrated — Ohio Health & Human
Services dataset for the Power BI project.

IMPORTANT: All record-level values are SYNTHETIC and produced by this script.
County-level numbers are MODELLED, not actual. Statewide magnitudes and trends
are calibrated to publicly reported Ohio figures so the dashboard behaves like
real HHS data. Sources are cited in docs/DATA_DICTIONARY.md and the README.

Real anchors used for calibration (statewide):
  * Unintentional drug overdose deaths (ODH Bureau of Vital Statistics):
      2018 ~3,764 | 2019 ~4,028 | 2020 ~5,017 | 2021 ~5,174 |
      2022  4,915 | 2023  4,452 | 2024 ~3,100 (provisional, ~35% drop)
  * Medicaid/CHIP enrollment (ODM / KFF): rose through the pandemic to a
      ~3.5M peak in early 2023, then fell during "unwinding" to ~2.95M (2024).
  * Infant mortality rate (ODH / March of Dimes): statewide ~7.0 per 1,000;
      White ~5.7, Black ~13.4 (a persistent ~2.4x disparity).
  * SNAP / TANF / WIC magnitudes approximated from ODJFS reporting.

Output: CSVs in ../data and a pre-aggregated JS file for the HTML preview.

Usage:  python scripts/generate_data.py
No third-party packages required (standard library only).
"""

import csv
import json
import os
import random
import math
from datetime import date

random.seed(740)  # deterministic output

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
PREVIEW = os.path.join(ROOT, "dashboard_preview")
os.makedirs(DATA, exist_ok=True)
os.makedirs(PREVIEW, exist_ok=True)

YEARS = list(range(2018, 2025))  # 2018..2024
MONTHS = list(range(1, 13))

# --------------------------------------------------------------------------
# County reference: name -> approximate 2020 population (thousands).
# Approximate, for scaling only.
# --------------------------------------------------------------------------
COUNTY_POP_K = {
    "Adams": 27, "Allen": 102, "Ashland": 52, "Ashtabula": 98, "Athens": 62,
    "Auglaize": 46, "Belmont": 66, "Brown": 43, "Butler": 390, "Carroll": 27,
    "Champaign": 38, "Clark": 136, "Clermont": 208, "Clinton": 42,
    "Columbiana": 101, "Coshocton": 36, "Crawford": 42, "Cuyahoga": 1264,
    "Darke": 51, "Defiance": 38, "Delaware": 215, "Erie": 75, "Fairfield": 158,
    "Fayette": 29, "Franklin": 1323, "Fulton": 42, "Gallia": 29, "Geauga": 95,
    "Greene": 168, "Guernsey": 38, "Hamilton": 830, "Hancock": 75, "Hardin": 31,
    "Harrison": 15, "Henry": 27, "Highland": 43, "Hocking": 28, "Holmes": 44,
    "Huron": 58, "Jackson": 32, "Jefferson": 65, "Knox": 62, "Lake": 232,
    "Lawrence": 58, "Licking": 178, "Logan": 46, "Lorain": 313, "Lucas": 431,
    "Madison": 44, "Mahoning": 228, "Marion": 65, "Medina": 182, "Meigs": 22,
    "Mercer": 42, "Miami": 108, "Monroe": 13, "Montgomery": 537, "Morgan": 14,
    "Morrow": 35, "Muskingum": 86, "Noble": 14, "Ottawa": 40, "Paulding": 18,
    "Perry": 36, "Pickaway": 58, "Pike": 27, "Portage": 161, "Preble": 41,
    "Putnam": 34, "Richland": 124, "Ross": 77, "Sandusky": 58, "Scioto": 74,
    "Seneca": 55, "Shelby": 48, "Stark": 374, "Summit": 540, "Trumbull": 201,
    "Tuscarawas": 93, "Union": 62, "Van Wert": 29, "Vinton": 13, "Warren": 242,
    "Washington": 59, "Wayne": 116, "Williams": 37, "Wood": 132, "Wyandot": 22,
}
assert len(COUNTY_POP_K) == 88, f"expected 88 counties, got {len(COUNTY_POP_K)}"

# Ohio's 32 Appalachian counties (Governor's Office of Appalachia).
APPALACHIAN = {
    "Adams", "Ashtabula", "Athens", "Belmont", "Brown", "Carroll", "Clermont",
    "Columbiana", "Coshocton", "Gallia", "Guernsey", "Harrison", "Highland",
    "Hocking", "Holmes", "Jackson", "Jefferson", "Lawrence", "Mahoning",
    "Meigs", "Monroe", "Morgan", "Muskingum", "Noble", "Perry", "Pike",
    "Ross", "Scioto", "Trumbull", "Tuscarawas", "Vinton", "Washington",
}

REGION = {  # 5-region grouping (approximate)
    "NORTHEAST": {"Ashtabula", "Cuyahoga", "Geauga", "Lake", "Lorain", "Mahoning",
                  "Medina", "Portage", "Stark", "Summit", "Trumbull", "Columbiana",
                  "Carroll", "Wayne", "Holmes", "Tuscarawas", "Ashland"},
    "NORTHWEST": {"Allen", "Auglaize", "Defiance", "Erie", "Fulton", "Hancock",
                  "Hardin", "Henry", "Huron", "Lucas", "Mercer", "Ottawa",
                  "Paulding", "Putnam", "Sandusky", "Seneca", "Van Wert",
                  "Williams", "Wood", "Wyandot", "Crawford"},
    "CENTRAL": {"Delaware", "Fairfield", "Franklin", "Knox", "Licking", "Madison",
                "Marion", "Morrow", "Pickaway", "Union", "Logan", "Champaign",
                "Richland"},
    "SOUTHEAST": {"Athens", "Belmont", "Coshocton", "Gallia", "Guernsey",
                  "Harrison", "Hocking", "Jackson", "Jefferson", "Lawrence",
                  "Meigs", "Monroe", "Morgan", "Muskingum", "Noble", "Perry",
                  "Pike", "Ross", "Scioto", "Vinton", "Washington"},
    "SOUTHWEST": {"Adams", "Brown", "Butler", "Clark", "Clermont", "Clinton",
                  "Darke", "Fayette", "Greene", "Hamilton", "Highland", "Miami",
                  "Montgomery", "Preble", "Shelby", "Warren"},
}

# FIPS county codes (odd numbers 1..171) ordered alphabetically.
COUNTY_ORDER = sorted(COUNTY_POP_K.keys())
FIPS = {name: 39000 + (2 * i + 1) for i, name in enumerate(COUNTY_ORDER)}


def region_of(name):
    for r, members in REGION.items():
        if name in members:
            return r
    return "CENTRAL"


def urban_class(pop_k):
    if pop_k >= 250:
        return "Urban"
    if pop_k >= 75:
        return "Suburban/Mid-size"
    return "Rural"


# Stable per-county random "need" multiplier (seeded once per county).
NEED = {}
OD_INTENSITY = {}
BLACK_BIRTH_SHARE = {}
for name in COUNTY_ORDER:
    pop_k = COUNTY_POP_K[name]
    base = random.uniform(0.85, 1.15)
    appal = 0.55 if name in APPALACHIAN else 0.0
    urban = 0.30 if pop_k >= 250 else 0.0
    NEED[name] = base + appal + urban  # safety-net intensity

    od = random.uniform(0.85, 1.20) + (0.70 if name in APPALACHIAN else 0.0)
    if pop_k >= 250:
        od += 0.60  # big metros carried heavy overdose burden
    OD_INTENSITY[name] = od

    # Black share of births: higher in large metros, low in rural Appalachia.
    if name in {"Cuyahoga", "Hamilton", "Montgomery", "Franklin", "Lucas"}:
        BLACK_BIRTH_SHARE[name] = random.uniform(0.28, 0.42)
    elif name in {"Summit", "Mahoning", "Stark", "Lorain", "Trumbull", "Butler"}:
        BLACK_BIRTH_SHARE[name] = random.uniform(0.10, 0.20)
    elif pop_k >= 120:
        BLACK_BIRTH_SHARE[name] = random.uniform(0.05, 0.12)
    else:
        BLACK_BIRTH_SHARE[name] = random.uniform(0.005, 0.04)

# --------------------------------------------------------------------------
# DIMENSIONS
# --------------------------------------------------------------------------
QNAME = {1: "Q1", 2: "Q2", 3: "Q3", 4: "Q4"}
MNAME = {1: "January", 2: "February", 3: "March", 4: "April", 5: "May",
         6: "June", 7: "July", 8: "August", 9: "September", 10: "October",
         11: "November", 12: "December"}
MSHORT = {k: v[:3] for k, v in MNAME.items()}


def write_csv(fname, header, rows):
    path = os.path.join(DATA, fname)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return path, len(rows)


# dim_date (monthly grain)
date_rows = []
for y in YEARS:
    for m in MONTHS:
        d = date(y, m, 1)
        date_rows.append([
            int(d.strftime("%Y%m%d")), d.isoformat(), y, ((m - 1) // 3) + 1,
            QNAME[((m - 1) // 3) + 1], m, MNAME[m], MSHORT[m],
            f"{MSHORT[m]} {y}",
        ])
write_csv("dim_date.csv",
          ["DateKey", "FullDate", "Year", "QuarterNum", "QuarterName",
           "MonthNum", "MonthName", "MonthShort", "MonthYear"], date_rows)

# dim_year (annual grain)
write_csv("dim_year.csv", ["Year", "YearLabel"], [[y, f"CY {y}"] for y in YEARS])

# dim_county
county_rows = []
for i, name in enumerate(COUNTY_ORDER, start=1):
    pop_k = COUNTY_POP_K[name]
    county_rows.append([
        i, name, FIPS[name], region_of(name),
        "Y" if name in APPALACHIAN else "N",
        urban_class(pop_k), pop_k * 1000,
    ])
write_csv("dim_county.csv",
          ["CountyID", "CountyName", "FIPS", "Region", "AppalachianFlag",
           "UrbanRuralClass", "PopulationApprox"], county_rows)
COUNTY_ID = {name: i for i, name in enumerate(COUNTY_ORDER, start=1)}

# dim_program
programs = [
    (1, "Medicaid", "Health Coverage"),
    (2, "SNAP", "Food Assistance"),
    (3, "TANF (OWF)", "Cash Assistance"),
    (4, "WIC", "Maternal & Child Nutrition"),
]
write_csv("dim_program.csv", ["ProgramID", "ProgramName", "ProgramCategory"], programs)

# dim_race
races = [(1, "White, non-Hispanic"), (2, "Black, non-Hispanic"),
         (3, "Hispanic"), (4, "Other / Multiple")]
write_csv("dim_race.csv", ["RaceID", "RaceEthnicity"], races)

# --------------------------------------------------------------------------
# FACT: enrollment (county x month x program)
# --------------------------------------------------------------------------
# Statewide yearly anchors (avg monthly enrollees).
MEDICAID_ANCHOR = {2018: 2_950_000, 2019: 2_860_000, 2020: 3_060_000,
                   2021: 3_350_000, 2022: 3_500_000, 2023: 3_430_000,
                   2024: 2_960_000}
SNAP_ANCHOR = {2018: 1_400_000, 2019: 1_360_000, 2020: 1_545_000,
               2021: 1_500_000, 2022: 1_452_000, 2023: 1_430_000,
               2024: 1_420_000}
TANF_ANCHOR = {2018: 118_000, 2019: 110_000, 2020: 121_000, 2021: 108_000,
               2022: 98_000, 2023: 90_000, 2024: 86_000}
WIC_ANCHOR = {2018: 207_000, 2019: 198_000, 2020: 192_000, 2021: 188_000,
              2022: 182_000, 2023: 176_000, 2024: 171_000}
ANCHORS = {1: MEDICAID_ANCHOR, 2: SNAP_ANCHOR, 3: TANF_ANCHOR, 4: WIC_ANCHOR}

need_sum = sum(NEED[n] * COUNTY_POP_K[n] for n in COUNTY_ORDER)
county_need_share = {n: (NEED[n] * COUNTY_POP_K[n]) / need_sum for n in COUNTY_ORDER}


def monthly_target(anchor, y, m, pid):
    """Smooth month-to-month value around the yearly anchor, with a sharper
    Medicaid 'unwinding' decline beginning mid-2023."""
    base = anchor[y]
    nxt = anchor.get(y + 1, base)
    frac = (m - 1) / 12.0
    val = base + (nxt - base) * frac
    if pid == 1 and (y == 2023 and m >= 5):  # unwinding ramp
        val -= (base - anchor[2024]) * 0.55 * ((m - 4) / 8.0)
    if pid == 1 and y == 2024 and m <= 4:
        val -= (anchor[2023] - base) * 0.20 * ((4 - m) / 4.0)
    return val


enroll_rows = []
for y in YEARS:
    for m in MONTHS:
        dk = int(date(y, m, 1).strftime("%Y%m%d"))
        for pid in (1, 2, 3, 4):
            statewide = monthly_target(ANCHORS[pid], y, m, pid)
            raw = {}
            for name in COUNTY_ORDER:
                share = county_need_share[name]
                # SNAP/TANF skew a bit more toward high-need counties
                if pid in (2, 3):
                    share = share * (0.7 + 0.6 * NEED[name])
                raw[name] = share * random.uniform(0.985, 1.015)
            # Re-normalise so county sums match the statewide monthly target.
            scale = statewide / sum(raw.values())
            for name in COUNTY_ORDER:
                enroll_rows.append([dk, COUNTY_ID[name], pid,
                                    max(0, round(raw[name] * scale))])
write_csv("fact_enrollment.csv",
          ["DateKey", "CountyID", "ProgramID", "Enrollees"], enroll_rows)

# --------------------------------------------------------------------------
# FACT: overdose (county x year)
# --------------------------------------------------------------------------
OD_STATE = {2018: 3764, 2019: 4028, 2020: 5017, 2021: 5174, 2022: 4915,
            2023: 4452, 2024: 3100}
FENT_SHARE = {2018: 0.70, 2019: 0.73, 2020: 0.78, 2021: 0.81, 2022: 0.80,
              2023: 0.78, 2024: 0.74}
od_weight_sum = sum(OD_INTENSITY[n] * COUNTY_POP_K[n] for n in COUNTY_ORDER)
od_rows = []
for y in YEARS:
    raw = {}
    for name in COUNTY_ORDER:
        w = OD_INTENSITY[name] * COUNTY_POP_K[name] / od_weight_sum
        raw[name] = OD_STATE[y] * w * random.uniform(0.9, 1.1)
    scale = OD_STATE[y] / sum(raw.values())
    for name in COUNTY_ORDER:
        deaths = round(raw[name] * scale)
        fent = round(deaths * FENT_SHARE[y] * random.uniform(0.95, 1.03))
        fent = min(fent, deaths)
        suppressed = "Y" if deaths < 10 else "N"
        od_rows.append([y, COUNTY_ID[name], deaths, fent, suppressed])
write_csv("fact_overdose.csv",
          ["Year", "CountyID", "Deaths", "FentanylInvolvedDeaths",
           "RateSuppressedFlag"], od_rows)

# --------------------------------------------------------------------------
# FACT: births / infant mortality (county x year x race)
# --------------------------------------------------------------------------
BIRTHS_STATE = {2018: 133_700, 2019: 132_300, 2020: 129_300, 2021: 129_900,
                2022: 129_300, 2023: 128_700, 2024: 128_500}
# IMR per 1,000 by race (slight downward drift applied below).
IMR_BASE = {1: 5.9, 2: 13.9, 3: 6.4, 4: 6.2}
PRETERM_RATE = {1: 0.099, 2: 0.135, 3: 0.105, 4: 0.108}
pop_sum = sum(COUNTY_POP_K.values())
births_rows = []
for y in YEARS:
    drift = 1.0 - 0.012 * (y - 2018)  # gentle improvement over time
    for name in COUNTY_ORDER:
        county_births = BIRTHS_STATE[y] * (COUNTY_POP_K[name] / pop_sum)
        county_births *= random.uniform(0.93, 1.07)
        b_share = BLACK_BIRTH_SHARE[name]
        h_share = random.uniform(0.02, 0.09) if COUNTY_POP_K[name] >= 100 else random.uniform(0.005, 0.03)
        o_share = random.uniform(0.03, 0.08)
        w_share = max(0.05, 1 - b_share - h_share - o_share)
        shares = {1: w_share, 2: b_share, 3: h_share, 4: o_share}
        for rid in (1, 2, 3, 4):
            births = county_births * shares[rid]
            if births < 0.5:
                continue
            births = round(births)
            imr = IMR_BASE[rid] * drift * random.uniform(0.9, 1.1)
            deaths = max(0, round(births * imr / 1000.0))
            preterm = round(births * PRETERM_RATE[rid] * random.uniform(0.92, 1.08))
            births_rows.append([y, COUNTY_ID[name], rid, births, deaths, preterm])
write_csv("fact_births.csv",
          ["Year", "CountyID", "RaceID", "LiveBirths", "InfantDeaths",
           "PretermBirths"], births_rows)

# --------------------------------------------------------------------------
# Pre-aggregated JSON for the static HTML dashboard preview
# --------------------------------------------------------------------------
prog_name = {1: "Medicaid", 2: "SNAP", 3: "TANF (OWF)", 4: "WIC"}

# statewide monthly enrollment by program
enroll_month = {}
for dk, cid, pid, val in enroll_rows:
    enroll_month.setdefault(pid, {})
    enroll_month[pid][dk] = enroll_month[pid].get(dk, 0) + val
month_keys = sorted({r[0] for r in enroll_rows})
month_labels = [f"{str(k)[4:6]}/{str(k)[2:4]}" for k in month_keys]
enroll_series = {prog_name[p]: [enroll_month[p][k] for k in month_keys] for p in (1, 2, 3, 4)}

# overdose statewide by year + top counties (latest year) + fentanyl share
od_year = {y: 0 for y in YEARS}
od_fent_year = {y: 0 for y in YEARS}
od_by_county_latest = {}
cid_name = {v: k for k, v in COUNTY_ID.items()}
for y, cid, deaths, fent, supp in od_rows:
    od_year[y] += deaths
    od_fent_year[y] += fent
    if y == 2024:
        od_by_county_latest[cid_name[cid]] = deaths
top_od = sorted(od_by_county_latest.items(), key=lambda x: -x[1])[:12]

# infant mortality by race by year (statewide)
imr = {rid: {y: [0, 0] for y in YEARS} for rid in (1, 2, 3, 4)}  # [births, deaths]
for y, cid, rid, births, deaths, preterm in births_rows:
    imr[rid][y][0] += births
    imr[rid][y][1] += deaths
race_name = {1: "White", 2: "Black", 3: "Hispanic", 4: "Other"}
imr_series = {}
for rid in (1, 2, 3, 4):
    imr_series[race_name[rid]] = [
        round(1000 * imr[rid][y][1] / imr[rid][y][0], 1) if imr[rid][y][0] else 0
        for y in YEARS
    ]
imr_overall = []
for y in YEARS:
    b = sum(imr[rid][y][0] for rid in (1, 2, 3, 4))
    d = sum(imr[rid][y][1] for rid in (1, 2, 3, 4))
    imr_overall.append(round(1000 * d / b, 1) if b else 0)

# county table (latest year): medicaid pct, overdose deaths, IMR
latest_dk = [k for k in month_keys if str(k).startswith("2024")]
medicaid_county_2024 = {}
for dk, cid, pid, val in enroll_rows:
    if pid == 1 and dk in latest_dk:
        medicaid_county_2024[cid] = medicaid_county_2024.get(cid, 0) + val
for cid in medicaid_county_2024:
    medicaid_county_2024[cid] = round(medicaid_county_2024[cid] / len(latest_dk))
county_table = []
pop_lookup = {COUNTY_ID[n]: COUNTY_POP_K[n] * 1000 for n in COUNTY_ORDER}
for cid in sorted(cid_name):
    name = cid_name[cid]
    med = medicaid_county_2024.get(cid, 0)
    pop = pop_lookup[cid]
    county_table.append({
        "county": name,
        "region": region_of(name),
        "appalachian": name in APPALACHIAN,
        "medicaid": med,
        "medicaidPct": round(100 * med / pop, 1),
        "overdose2024": od_by_county_latest.get(name, 0),
        "population": pop,
    })

payload = {
    "meta": {
        "synthetic": True,
        "years": YEARS,
        "counties": len(COUNTY_ORDER),
        "generated": "scripts/generate_data.py (seed 740)",
    },
    "kpis": {
        "medicaid2024": round(sum(enroll_series["Medicaid"][-12:]) / 12),
        "overdose2024": od_year[2024],
        "overdosePeak": max(od_year.values()),
        "imr2024": imr_overall[-1],
        "snap2024": round(sum(enroll_series["SNAP"][-12:]) / 12),
    },
    "enrollment": {"labels": month_labels, "series": enroll_series},
    "overdose": {
        "years": YEARS,
        "deaths": [od_year[y] for y in YEARS],
        "fentanyl": [od_fent_year[y] for y in YEARS],
        "topCounties": top_od,
    },
    "infantMortality": {"years": YEARS, "byRace": imr_series, "overall": imr_overall},
    "countyTable": county_table,
}
with open(os.path.join(PREVIEW, "dashboard_data.js"), "w") as f:
    f.write("// Auto-generated by scripts/generate_data.py - DO NOT EDIT BY HAND\n")
    f.write("// All values are SYNTHETIC, calibrated to public Ohio statewide figures.\n")
    f.write("window.OHIO_HHS = ")
    json.dump(payload, f, indent=2)
    f.write(";\n")

# --------------------------------------------------------------------------
# Console summary (sanity checks)
# --------------------------------------------------------------------------
print("Generated CSVs in /data:")
for fn in sorted(os.listdir(DATA)):
    n = sum(1 for _ in open(os.path.join(DATA, fn))) - 1
    print(f"  {fn:<26} {n:>7,} rows")
print("\nSanity checks (should track real anchors):")
print(f"  Statewide overdose deaths 2023 : {od_year[2023]:,} (real ~4,452)")
print(f"  Statewide overdose deaths 2024 : {od_year[2024]:,} (real ~3,100 prov.)")
print(f"  Avg Medicaid enrollees 2024    : {payload['kpis']['medicaid2024']:,} (real ~2.95M)")
print(f"  Avg SNAP enrollees 2024        : {payload['kpis']['snap2024']:,} (real ~1.42M)")
print(f"  Overall IMR by year            : {imr_overall} (real ~6.7-7.1)")
print(f"  IMR White vs Black 2024        : {imr_series['White'][-1]} vs {imr_series['Black'][-1]} per 1,000")
print(f"  Cuyahoga overdose 2024         : {od_by_county_latest.get('Cuyahoga')} (real 435)")
