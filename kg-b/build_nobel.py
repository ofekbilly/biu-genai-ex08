"""Build nobel.xlsx from Wikipedia tables.

Run:  uv run --with pandas --with lxml --with openpyxl --with requests python build_nobel.py

Country names are normalised to the names in ..\\kg-a\\countries.xlsx (Info sheet).
Nothing is estimated: a value Wikipedia does not give as a plain number is left empty.
"""
import io
import re
import sys
import time
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import unquote

import lxml.html
import pandas as pd
import requests
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
HEADERS = {"User-Agent": "nobel-xlsx-builder/1.0 (educational script; python-requests)"}
WIKI = "https://en.wikipedia.org/wiki/"
PAGE_COUNTRY = "List_of_Nobel_laureates_by_country"
PAGE_LIST = "List_of_Nobel_laureates"
COUNTRIES_XLSX = HERE.parent / "kg-a" / "countries.xlsx"
OUT = HERE / "nobel.xlsx"
FIRST_YEAR = 2000

# Wikipedia spellings -> the name used in countries.xlsx (Info sheet).
ALIASES = {
    "Russia/ USSR": "Russia",
    "Russia/USSR": "Russia",
    "Russia and Soviet Union": "Russia",
    "Czechia": "Czech Republic",
    "East Timor": "Timor-Leste",
    "China, People's Republic of": "China",
    "China, Republic of": "Taiwan",
    "Congo, Democratic Republic": "Democratic Republic of the Congo",
    "Myanmar (Burma)": "Myanmar",
}


def fetch(title):
    r = requests.get(WIKI + title, headers=HEADERS, timeout=60)
    r.raise_for_status()
    return lxml.html.fromstring(r.text)


def clean(text):
    text = re.sub(r"\[[^\]]*\]", "", text)          # footnote markers
    return re.sub(r"\s+", " ", text).strip()


def link_key(a):
    """Article title a link points to, used to match people across pages."""
    href = a.get("href", "")
    return unquote(href.split("/wiki/")[-1]).split("#")[0].replace("_", " ") if "/wiki/" in href else None


def resolve_redirects(titles):
    """Map each article title to its redirect target (via the MediaWiki API)."""
    titles = sorted(set(titles))
    out = {t: t for t in titles}
    for i in range(0, len(titles), 50):
        for attempt in range(5):
            time.sleep(1 + 4 * attempt)
            r = requests.get("https://en.wikipedia.org/w/api.php", headers=HEADERS, timeout=60, params={
                "action": "query", "titles": "|".join(titles[i:i + 50]),
                "redirects": 1, "format": "json", "formatversion": 2})
            if r.status_code != 429:
                break
        r.raise_for_status()
        q = r.json()["query"]
        norm = {n["to"]: n["from"] for n in q.get("normalized", [])}
        for rd in q.get("redirects", []):
            out[norm.get(rd["from"], rd["from"])] = rd["to"]
    return out


valid = set(pd.read_excel(COUNTRIES_XLSX, sheet_name="Info")["Country"].dropna())


def to_valid(name):
    name = ALIASES.get(name, name)
    return name if name in valid else None


doc_c = fetch(PAGE_COUNTRY)
doc_l = fetch(PAGE_LIST)
today = date.today().isoformat()

# ---------------- ByCountry: summary table ----------------
tbl = next(t for t in doc_c.xpath("//table") if "Number of Nobel laureates" in t.text_content())
summary = pd.read_html(io.StringIO(lxml.html.tostring(tbl, encoding="unicode")))[0]
summary.columns = ["Country", "Count"]
summary = summary.dropna(subset=["Country"])
by_country, unmatched_summary, non_numeric = [], [], []
for wname, raw in zip(summary["Country"], summary["Count"].astype(str)):
    country = to_valid(clean(wname))
    if country is None:
        unmatched_summary.append(f"{wname} ({raw})")
        continue
    m = re.fullmatch(r"(\d+)(?:\s*\(\d+\))?", clean(raw))  # "426 (429)" -> 426 laureates
    if m:
        laureates = int(m.group(1))
    else:
        laureates = None                                    # e.g. Taiwan "1–6": not one number
        non_numeric.append(f"{country}: {clean(raw)}")
    by_country.append((country, laureates))

# ---------------- Countries per person: per-country sections ----------------
person_countries = {}          # link key -> set of countries
recent_keys = set()            # people listed with a prize year >= FIRST_YEAR
unmatched_sections = []
body = doc_c.xpath('//div[contains(@class,"mw-parser-output")]')[0]
for h3 in body.xpath(".//h3"):
    country = to_valid(clean(h3.text_content()))
    if country is None:
        unmatched_sections.append(clean(h3.text_content()))
        continue
    node = h3.getparent() if h3.getparent().tag == "div" else h3
    node = node.getnext()
    while node is not None and node.tag not in ("h2", "h3") and not node.xpath(".//h2|.//h3"):
        for li in node.xpath(".//li") if node.tag in ("ol", "ul") else []:
            links = li.xpath("./a")
            if links and link_key(links[0]):
                person_countries.setdefault(link_key(links[0]), set()).add(country)
                if any(int(y) >= FIRST_YEAR for y in re.findall(r"\b(\d{4})\b", li.text_content())):
                    recent_keys.add(link_key(links[0]))
        node = node.getnext()

# ---------------- Laureates: main list, 2000 onwards ----------------
main = next(t for t in doc_l.xpath("//table") if "Physics" in t.xpath(".//tr")[0].text_content())
header = [clean(" ".join(c.itertext())) for c in main.xpath(".//tr")[0].xpath("./th|./td")]

# The two pages often link the same person under different (redirect) titles.
list_keys = [link_key(a) for tr in main.xpath(".//tr")[1:]
             if re.match(r"\d{4}", clean(tr.xpath("./th|./td")[0].text_content()))
             and int(clean(tr.xpath("./th|./td")[0].text_content())[:4]) >= FIRST_YEAR
             for a in tr.xpath("./td//a[not(ancestor::sup)]") if link_key(a)]
canon = {k: k for k in person_countries}
canon.update(resolve_redirects(list(recent_keys) + list_keys))
canon_countries = {}
for key, cs in person_countries.items():
    canon_countries.setdefault(canon[key], set()).update(cs)

laureates, no_country = [], []
for tr in main.xpath(".//tr")[1:]:
    cells = tr.xpath("./th|./td")
    if len(cells) != len(header):
        continue
    m = re.match(r"\d{4}", clean(cells[0].text_content()))
    if not m or int(m.group()) < FIRST_YEAR:
        continue
    year = int(m.group())
    for category, cell in zip(header[1:], cells[1:]):
        for a in cell.xpath(".//a[not(ancestor::sup)]"):
            name = clean(a.text_content())
            if not name:
                continue
            key = link_key(a)
            countries = sorted(canon_countries.get(canon.get(key, key), []))
            if not countries:
                no_country.append(f"{name} ({year}, {category})")
                laureates.append((name, year, category, None))
            for country in countries:
                laureates.append((name, year, category, country))

# ---------------- ByCategory: prizes 2000 onwards (one per laureate, not per country) ----------------
prizes = {(n, y, c) for n, y, c, _ in laureates}
counts = Counter(c for _, _, c in prizes)
by_category = [(c, counts[c]) for c in header[1:]]

sheets = [
    ("ByCountry", "tblByCountry", ["Country", "Laureates"], by_country),
    ("Laureates", "tblLaureates", ["Name", "Year", "Category", "Country"],
     sorted(laureates, key=lambda r: (r[1], header.index(r[2]), r[0]))),
    ("ByCategory", "tblByCategory", ["Category", "Count"], by_category),
    ("Sources", "tblSources", ["Sheet", "URL", "Retrieved"], [
        ("ByCountry", WIKI + PAGE_COUNTRY, today),
        ("Laureates (Name, Year, Category)", WIKI + PAGE_LIST, today),
        ("Laureates (Country)", WIKI + PAGE_COUNTRY, today),
        ("ByCategory", WIKI + PAGE_LIST, today),
        ("Country names", str(COUNTRIES_XLSX.relative_to(HERE.parent)) + " (Info sheet)", today),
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
    t = Table(displayName=tname, ref=ref)
    t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(t)
    ws.freeze_panes = "A2"
    for i, col in enumerate(cols, 1):
        width = max([len(col)] + [len(str(r[i - 1])) for r in rows if r[i - 1] is not None])
        ws.column_dimensions[get_column_letter(i)].width = min(width + 3, 70)
wb.save(OUT)

# ---------------- Report ----------------
print("Summary rows dropped (no matching name in countries.xlsx):", unmatched_summary)
print("Sections skipped (no matching name in countries.xlsx):", unmatched_sections)
print("Laureates count left empty (not a single number on Wikipedia):", non_numeric)
print(f"Laureate entries {FIRST_YEAR}+ with no country section ({len(no_country)}):", no_country)
print()
for title, _, _, rows in sheets:
    print(f"{title}: {len(rows)} rows")
