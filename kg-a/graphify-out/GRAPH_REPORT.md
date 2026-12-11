# Graph Report - kg-a  (2026-12-11)

## Corpus Check
- Corpus is ~6,798 words - fits in a single context window. You may not need a graph.

## Summary
- 47 nodes · 47 edges · 15 communities (4 shown, 11 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.9)
- Token cost: 13,935 input · 4,505 output

## Community Hubs (Navigation)
- Scraper Pipeline & Imports
- Continents & Country Sheet
- Cell Cleaning Helpers
- Area & Population Extremes
- Wikipedia Data Sources
- Australia
- Bangladesh
- Brazil
- Canada
- Indonesia
- Japan
- Mexico
- Nigeria
- Pakistan
- United States

## God Nodes (most connected - your core abstractions)
1. `Country Information Sheet` - 8 edges
2. `clean()` - 6 edges
3. `Population Data` - 5 edges
4. `Area Data` - 5 edges
5. `Data Sources` - 5 edges
6. `fetch()` - 4 edges
7. `num()` - 4 edges
8. `canon()` - 3 edges
9. `India` - 2 edges
10. `China` - 2 edges

## Surprising Connections (you probably didn't know these)
- `fetch()` --calls--> `pandas`  [EXTRACTED]
  build_countries.py →   _Bridges community 0 → community 2_
- `Country Information Sheet` --references--> `Data Sources`  [EXTRACTED]
  graphify-out/converted/countries_22812207.md → graphify-out/converted/countries_22812207.md  _Bridges community 1 → community 4_

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Global Demographic and Geographic Dataset** — graphify_out_converted_countries_22812207_population, graphify_out_converted_countries_22812207_area, graphify_out_converted_countries_22812207_india, graphify_out_converted_countries_22812207_china, graphify_out_converted_countries_22812207_russia [EXTRACTED 1.00]
- **Transcontinental Countries and Territories** — continent_asia, continent_europe, continent_africa, continent_oceania, continent_south_america, continent_antarctica [INFERRED 0.90]

## Communities (15 total, 11 thin omitted)

### Community 1 - "Continents & Country Sheet"
Cohesion: 0.25
Nodes (8): Africa, Antarctica, Asia, Europe, North America, Oceania, South America, Country Information Sheet

### Community 2 - "Cell Cleaning Helpers"
Cohesion: 0.38
Nodes (3): canon(), clean(), num()

### Community 3 - "Area & Population Extremes"
Cohesion: 0.60
Nodes (6): Area Data, China, India, Population Data, Russia, Vatican City

### Community 4 - "Wikipedia Data Sources"
Cohesion: 0.40
Nodes (5): Data Sources, List of countries and dependencies by area, List of national capitals, List of sovereign states and dependent territories by continent, List of countries and dependencies by population

## Knowledge Gaps
- **21 isolated node(s):** `United States`, `Brazil`, `Indonesia`, `Pakistan`, `Nigeria` (+16 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 30 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Country Information Sheet` connect `Continents & Country Sheet` to `Wikipedia Data Sources`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **What connects `United States`, `Brazil`, `Indonesia` to the rest of the system?**
  _21 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Why does `Data Sources` connect `Wikipedia Data Sources` to `Continents & Country Sheet`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Why does `clean()` connect `Cell Cleaning Helpers` to `Scraper Pipeline & Imports`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._