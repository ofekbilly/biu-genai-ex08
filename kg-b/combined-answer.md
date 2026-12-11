# Nobel laureates per million inhabitants: combined answer

**Question:** Which 10 countries have the most Nobel laureates per million inhabitants?

**Result:** We can't answer it from the two graphs. None of the countries has both a laureate count and a population in the graphs, so no ratio was computed. No numbers were guessed or filled in from memory.

## Sources

- **Session B (kg-b, this folder, Nobel laureates):** `/graphify query "Top 25 countries by number of Nobel laureates" --budget 1500` on `graphify-out/graph.json` (44 nodes), plus a look at all node and edge attributes.
- **Session A (kg-a, countries):** a reply over SendMessage from the session "countries.xlsx sheets and rows". It answered only with `/graphify query` and node attributes of its own `graphify-out/graph.json` (47 nodes). The kg-a files were not read from here.

## Combined table

"Laureates" means the laureate nodes in graph B that link to that country. It is **not** the country's real total of Nobel laureates. Graph B stores no per-country counts.

| Country | Laureates (Source: Session B) | Population (Source: Session A) | Laureates per 1M |
|---|---|---|---|
| United States | 2 linked nodes (Jack Kilby, Omar M. Yaghi) | Node exists, no population value | n/a |
| Canada | 1 linked node (Geoffrey Hinton) | Node exists, no population value | n/a |
| United Kingdom | 1 linked node (Geoffrey Hinton) | Missing from graph | n/a |
| Germany | 1 linked node (Herbert Kroemer) | Missing from graph | n/a |
| Russia | 1 linked node (Zhores Alferov) | Node exists, no population value (linked from "Population Data") | n/a |
| Belarus | 1 linked node (Zhores Alferov) | Missing from graph | n/a |
| Jordan | 1 linked node (Omar M. Yaghi) | Missing from graph | n/a |
| Saudi Arabia | 1 linked node (Omar M. Yaghi) | Missing from graph | n/a |

**Laureates per 1M can be computed for 0 of 8 countries.**

## Missing data and why

### Missing laureate counts (Session B, Nobel graph)
- **All countries lack a real laureate total.** Graph B was built from a summary/converted page of the Nobel list. Extraction kept only 6 sample laureates and 8 countries, with "references" edges between them, plus a stub node "List of Nobel laureates by country" that has no figures. No node or edge carries a count attribute.
- **There is no "top 25".** Only 8 countries are in the graph at all. Every other country, such as France, Sweden, Switzerland, Austria, Denmark, Norway, the Netherlands and Israel, is missing entirely.
- The linked-node counts in the table come from what the extraction happened to keep. They are not real totals (the United States, for example, has far more than 2 laureates).

### Missing population data (Session A, countries graph)
- **United States, Canada, Russia:** the country nodes exist but are bare concept nodes with no population, year or date attribute.
- **United Kingdom, Germany, Belarus, Jordan, Saudi Arabia:** not in graph A at all.
- Graph A was built from a summary of `countries.xlsx`. It holds only a handful of named countries and cites "List of countries and dependencies by population" (Wikipedia) as a source node, without the numbers.

### Root cause
Both graphs come from semantic extraction of summarized documents. That extraction keeps entities and relationships (who, which country, which source) but drops the numbers in the table cells. Answering the question needs graphs that store numbers as attributes, for example per-country laureate counts in the Nobel graph and per-country population in the countries graph. One way to get them is to build the graphs from the full tables, so that every row becomes a node with numeric attributes.
