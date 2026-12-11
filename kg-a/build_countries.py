"""Build countries.xlsx from Wikipedia tables.

Run:  uv run --with pandas --with lxml --with openpyxl --with requests python build_countries.py
"""
import io
import re
import sys
from datetime import date

import pandas as pd
import requests
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

sys.stdout.reconfigure(encoding="utf-8")
HEADERS = {"User-Agent": "countries-xlsx-builder/1.0 (educational script; python-requests)"}
WIKI = "https://en.wikipedia.org/wiki/"
PAGES = {
    "pop": "List_of_countries_and_dependencies_by_population",
    "area": "List_of_countries_and_dependencies_by_area",
    "cont": "List_of_sovereign_states_and_dependent_territories_by_continent",
    "cap": "List_of_national_capitals",
}
OUT = "countries.xlsx"

# Trailing "(X)" tags that only say who administers a territory / its status.
SOVEREIGN_TAGS = {"UK", "US", "France", "Netherlands", "China", "Denmark", "Australia",
                  "New Zealand", "Norway", "Finland", "Chile", "Argentina", "disputed"}
# Other spellings -> the name used on the population page.
ALIASES = {
    "Gambia, The": "Gambia", "The Gambia": "Gambia",
    "Bahamas, The": "Bahamas",
    "Congo, Democratic Republic of the": "Democratic Republic of the Congo",
    "Congo, Republic of the": "Republic of the Congo",
    "Korea, North": "North Korea", "Korea, South": "South Korea",
    "East Timor": "Timor-Leste",
    "United States Virgin Islands": "U.S. Virgin Islands",
    "Falklands": "Falkland Islands",
    "Ivory Coast (Côte d'Ivoire)": "Ivory Coast",
    "Guernsey, Bailiwick of": "Guernsey",
    "Åland Islands": "Åland",
    "French Southern Territories": "French Southern and Antarctic Lands",
}


def fetch(key):
    r = requests.get(WIKI + PAGES[key], headers=HEADERS, timeout=60)
    r.raise_for_status()
    return pd.read_html(io.StringIO(r.text))


def clean(s):
    """Remove footnote marks like [a] / [12] and tidy whitespace."""
    if pd.isna(s):
        return ""
    s = re.sub(r"\[[^\]]*\]", "", str(s)).replace("\xa0", " ")
    return re.sub(r"\s+", " ", s).strip()


def canon(name):
    name = clean(name)
    m = re.match(r"^(.*\S)\s*\(([^()]*)\)$", name)
    if m and m.group(2) in SOVEREIGN_TAGS:
        name = m.group(1)
    return ALIASES.get(name, name)


def num(s):
    """First number in a cell ('1,234.5 (476)' -> 1234.5); None if there is none."""
    m = re.search(r"\d[\d,]*(?:\.\d+)?", clean(s))
    return float(m.group().replace(",", "")) if m else None


def find_table(tables, required_cols):
    for t in tables:
        if all(c in map(str, t.columns) for c in required_cols):
            return t
    raise RuntimeError(f"No table with columns {required_cols}")


# ---------------- Population ----------------
pop_t = find_table(fetch("pop"), ["Location", "Population", "Date"])
pop_rows = {}
for _, r in pop_t.iterrows():
    c = canon(r["Location"])
    if not c or c == "nan" or c == "World":
        continue
    p = num(r["Population"])
    pop_rows[c] = (c, int(round(p)) if p is not None else None, clean(r["Date"]) or None)

# ---------------- Continent ----------------
continents = {}  # country -> list of continents
cont_tables = [t for t in fetch("cont") if str(t.columns[0]).startswith("Common and formal names")]
CONT_ORDER = ["Africa", "Asia", "Europe", "North America", "Oceania", "South America"]
assert len(cont_tables) == len(CONT_ORDER), len(cont_tables)
for cname, t in zip(CONT_ORDER, cont_tables):
    for raw in t.iloc[:, 0]:
        s = clean(raw)
        if not s or s == "nan" or s.startswith(("↓", "↑")) or "→" in s:
            continue  # section markers and cross-references
        c = canon(s.split(" – ")[0])
        if cname not in continents.setdefault(c, []):
            continents[c].append(cname)
# Antarctica section: dependent territories table (Flag, Name, Status, Region, Capital)
for t in fetch("cont"):
    if list(map(str, t.columns))[:3] == ["Flag", "Name", "Status"]:
        for raw in t["Name"]:
            c = canon(raw)
            if c and "Antarctica" not in continents.setdefault(c, []):
                continents[c].append("Antarctica")

# ---------------- Capital ----------------
cap_t = find_table(fetch("cap"), ["City/Town", "Country/Territory"])
capitals = {}
for _, r in cap_t.iterrows():
    c = canon(r["Country/Territory"])
    city = clean(r["City/Town"])
    if c == "Congo":
        c = "Republic of the Congo"
    if not city or city.lower() == "none":
        continue
    if city not in capitals.setdefault(c, []):
        capitals[c].append(city)

# ---------------- Universe of countries ----------------
universe = set(pop_rows) | set(continents)

# ---------------- Area ----------------
area_t = find_table(fetch("area"), ["Country / dependency", "Total in km2 (mi2)"])
area_rows, area_dropped = {}, []
for _, r in area_t.iterrows():
    c = canon(r["Country / dependency"])
    if c not in universe:
        if c and c != "nan":
            area_dropped.append(c)
        continue
    if c not in area_rows:
        area_rows[c] = (c, num(r["Total in km2 (mi2)"]))

info_rows = [(c, "; ".join(continents.get(c, [])) or None, "; ".join(capitals.get(c, [])) or None)
             for c in sorted(universe)]

today = date.today().isoformat()
sheets = [
    ("Population", "tblPopulation", ["Country", "Population", "Date"], list(pop_rows.values())),
    ("Area", "tblArea", ["Country", "Area_km2"], list(area_rows.values())),
    ("Info", "tblInfo", ["Country", "Continent", "Capital"], info_rows),
    ("Sources", "tblSources", ["Sheet", "URL", "Retrieved"], [
        ("Population", WIKI + PAGES["pop"], today),
        ("Area", WIKI + PAGES["area"], today),
        ("Info (Continent)", WIKI + PAGES["cont"], today),
        ("Info (Capital)", WIKI + PAGES["cap"], today),
    ]),
]

# ---------------- Write workbook ----------------
wb = Workbook()
wb.remove(wb.active)
for title, tname, cols, rows in sheets:
    ws = wb.create_sheet(title)
    ws.append(cols)
    for row in rows:
        ws.append(list(row))
    ref = f"A1:{get_column_letter(len(cols))}{max(len(rows), 1) + 1}"
    tbl = Table(displayName=tname, ref=ref)
    tbl.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(tbl)
    ws.freeze_panes = "A2"
    for i, col in enumerate(cols, 1):
        width = max([len(col)] + [len(str(r[i - 1])) for r in rows if r[i - 1] is not None])
        ws.column_dimensions[get_column_letter(i)].width = min(width + 3, 70)
    if title == "Population":
        for cell in ws["B"][1:]:
            cell.number_format = "#,##0"
    if title == "Area":
        for cell in ws["B"][1:]:
            cell.number_format = "#,##0.##"
wb.save(OUT)

# ---------------- Report ----------------
print("Area rows dropped (not a country/territory in the other sources):", area_dropped)
print("In population but no continent:", sorted(set(pop_rows) - set(continents)))
print("In continent list but not in population:", sorted(set(continents) - set(pop_rows)))
print("Capital names not matched to any country:", sorted(set(capitals) - universe))
print("Missing values -> Population:", sum(r[1] is None for r in pop_rows.values()),
      "| Area:", sum(r[1] is None for r in area_rows.values()),
      "| Continent:", sum(r[1] is None for r in info_rows),
      "| Capital:", sum(r[2] is None for r in info_rows))
print()
for title, _, _, rows in sheets:
    print(f"{title}: {len(rows)} rows")
