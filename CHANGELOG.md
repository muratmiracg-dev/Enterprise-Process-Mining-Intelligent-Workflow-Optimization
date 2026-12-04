# Changelog

All notable changes follow a simplified Keep a Changelog structure.

## [Unreleased]

### Fixed

- The executive PDF, deck and decision workbook now show the current results: combined
  scenario +13.51 pp SLA uplift, 19.43% cycle reduction, $2,213,156 annual value; SLA risk
  bands 1,280/540/386/194 and Brier 0.161. They still showed the figures from before #22 and
  #23. The PDF builder now takes its headline figures from `reports/demo-analysis.json`
  instead of hand-typed strings. The deck and workbook, which no script rebuilds, were updated
  in place: texts, the value table, chart data, scenario inputs, the risk watchlist and cached
  formula values. Layout and formulas are unchanged, and the workbook's value formula still
  reconciles to the pipeline. New `tests/test_deliverable_consistency.py` checks all three files
  against `reports/`. Power BI reads `reports/tables/` directly and needed no change.
- The capacity simulator drew invoice rework twice: one draw delayed the case and a second,
  independent draw was charged as manual hours. A case's cycle-time penalty no longer matched
  the labour it consumed. Both now use a single rework draw. Scenario results move slightly
  (combined scenario: SLA uplift +13.51 pp, was +13.63 pp; cycle reduction 19.43%, was 19.42%); annual value and ROI are unchanged
  at the reported precision.
- SLA risk scores came straight from a class-weighted logistic regression, which fits as if
  breaches were as common as non-breaches. They averaged 0.451 against a 0.369 holdout breach
  rate, and cases in the "High" band (0.60-0.80) breached only 56% of the time, yet the bands
  and the Brier score treat the scores as probabilities. `risk_score` is now prior-corrected
  to the training breach rate: mean 0.370, every band within 4 points of its observed rate,
  Brier 0.1693 -> 0.1613. Ranking, ROC AUC, average precision and the review decisions
  (confusion matrix) are unchanged; the band mix moves from 880/708/446/366 to
  1,280/540/386/194 (Low/Medium/High/Critical). New metrics: `positive_rate_train`,
  `mean_predicted_risk_holdout`, `decision_threshold_risk`.
- The CI reproducibility check compared compressed `.gz` bytes, so it depended on the zlib build:
  zlib-ng (used by some Linux distributions and Python builds) produces different deflate bytes for
  identical data. `scripts/compare_demo_data.py` now compares gzip files on their decompressed
  content and header metadata (mtime 0, no embedded file name).
- CI now checks all five generated demo files. `p2p_event_log_sample.csv`, `resources.csv` and
  `ideal_process.json` were previously not compared.

## [1.0.0] — 2026-07-28

### Added

- Deterministic 12,000-case Purchase-to-Pay event generator.
- Process discovery, variants, DFG, conformance, bottlenecks, rework, and workload.
- Explainable temporal-holdout SLA risk model.
- Replicated capacity and automation simulation.
- FastAPI, PostgreSQL, Docker Compose, Prometheus, and Grafana assets.
- BPMN 2.0.2 target model and Power BI developer project.
- 58-test suite with 96.97% coverage.
- Bilingual executive report, presentation, and decision workbook.
