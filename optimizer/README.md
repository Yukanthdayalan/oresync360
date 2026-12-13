# LP/TOC Optimizer (Stage 3 build)

PuLP (CBC solver) Linear Program + Theory-of-Constraints bottleneck
detector. Two levers, solved jointly:

1. Multi-pile reclaim blending ratios (Pile A / B / C) to hit target
   % Fe / calorific value spec.
2. Road Gate 2 tipper diversion threshold — activated whenever
   projected rail demurrage exceeds incremental road haulage cost.

Every rupee figure it outputs must trace to the formula in
[`../docs/demurrage_formula.md`](../docs/demurrage_formula.md) — no
LLM-generated numbers anywhere in this module.

Status: not yet started — this file is a placeholder for Stage 3.
