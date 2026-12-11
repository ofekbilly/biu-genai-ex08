# Token cost: direct read vs. knowledge graph

## Comparison

| method | cost per question | answer (full / partial) |
|---|---|---|
| Direct read of both Excel files | 7,000 tokens | full: returned all 5 exact ratios |
| Querying both knowledge graphs | 11,000 tokens | partial / none: the graphs captured schema and structure, not per-country numeric rows, so the ratios could not be computed |
| Building both graphs (one-time) | 30,844 tokens | — |

Build cost comes from `graphify-out/cost.json` in each graph folder. These are measured values, not estimates:
- kg-a: 13,935 input + 4,505 output = 18,440 tokens
- kg-b: 9,822 input + 2,582 output = 12,404 tokens
- Total: 30,844 tokens

## Break-even

A graph pays for itself after N questions, where:

N = build cost / (direct cost per question − graph cost per question)
  = 30,844 / (7,000 − 11,000)
  = 30,844 / (−4,000)
  ≈ −7.7

The result is negative, so there is **no positive break-even point**. Each graph query cost 4,000 tokens more than a direct read, and it still failed to return the numeric data the question needed. The extra cost per question means the 30,844-token build is never recovered. For this dataset, direct reads win on both cost and correctness.

## When would you build a knowledge graph?

Build a knowledge graph when the corpus is too large to read directly for each question. Large codebases and big document sets are typical examples. It also helps when you will ask many questions about the same material. A graph is useful for relationship and structure questions, such as what connects to what, but for exact numeric lookups or calculations over small tables, read the source data directly.
