# Graph Report - kg-b  (2026-12-11)

## Corpus Check
- Corpus is ~6,288 words - fits in a single context window. You may not need a graph.

## Summary
- 44 nodes · 42 edges · 10 communities (2 shown, 8 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 9,822 input · 2,582 output

## Community Hubs (Navigation)
- Physics Laureates & Countries
- Chemistry Laureates & Countries
- Wikipedia Fetching & Redirects
- Text Cleaning
- Link Key Matching
- Economic Sciences Prize
- Literature Prize
- Peace Prize
- Physiology or Medicine Prize

## God Nodes (most connected - your core abstractions)
1. `Physics` - 5 edges
2. `resolve_redirects()` - 4 edges
3. `Omar M. Yaghi` - 4 edges
4. `Zhores Alferov` - 3 edges
5. `Geoffrey Hinton` - 3 edges
6. `fetch()` - 2 edges
7. `clean()` - 2 edges
8. `link_key()` - 2 edges
9. `Herbert Kroemer` - 2 edges
10. `Jack Kilby` - 2 edges

## Surprising Connections (you probably didn't know these)
- `Jack Kilby` --references--> `Physics`  [EXTRACTED]
  graphify-out/converted/nobel_622da880.md → graphify-out/converted/nobel_622da880.md  _Bridges community 2 → community 1_

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Multinational Laureates** — graphify_out_converted_nobel_622da880_zhores_alferov, graphify_out_converted_nobel_622da880_geoffrey_hinton, graphify_out_converted_nobel_622da880_omar_m_yaghi [INFERRED 0.90]

## Communities (10 total, 8 thin omitted)

### Community 1 - "Physics Laureates & Countries"
Cohesion: 0.18
Nodes (11): Belarus, Canada, Geoffrey Hinton, Germany, Herbert Kroemer, Physics, Russia, United Kingdom (+3 more)

### Community 2 - "Chemistry Laureates & Countries"
Cohesion: 0.33
Nodes (6): Chemistry, Jack Kilby, Jordan, Omar M. Yaghi, Saudi Arabia, United States

## Knowledge Gaps
- **13 isolated node(s):** `Belarus`, `Russia`, `Canada`, `United Kingdom`, `Chemistry` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 28 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Physics` connect `Physics Laureates & Countries` to `Chemistry Laureates & Countries`?**
  _High betweenness centrality (0.106) - this node is a cross-community bridge._
- **What connects `Belarus`, `Russia`, `Canada` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Spreadsheet Builder Script` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `Jack Kilby` connect `Chemistry Laureates & Countries` to `Physics Laureates & Countries`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._