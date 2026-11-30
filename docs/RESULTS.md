# Results and output schema

## Empirical panels

All seven representations are evaluated on the same three source datasets. The `real_cases.csv` table lists row counts, distinct original profiles, initial frontier counts and infeasible entry/exit counts. The corresponding curves are in `real_curves.csv`.

| Representation | Rows | Initial frontier | Necessary at B = 3 | Possible at B = 3 |
| --- | ---: | ---: | ---: | ---: |
| Wine, 5 bins | 178 | 6 | 0 | 36 |
| Wine, 10 bins | 178 | 21 | 1 | 29 |
| Stack Loss, 5 requested bins | 21 | 5 | 0 | 8 |
| Stack Loss, 10 requested bins | 21 | 8 | 0 | 9 |
| Diamonds, native grades | 53,940 | 28 | 28 | 3,361 |
| Diamonds, mixed 5 bins | 53,940 | 156 | 0 | 3,451 |
| Diamonds, mixed 10 bins | 53,940 | 494 | 0 | 4,905 |

The table counts original rows, including tied maximal observations. In the final Diamonds representation, exhaustive enumeration at budget three gives realised frontier sizes from 245 to 772, even though 4,905 rows are individually possible. The empty necessary set does not imply that any realised frontier is empty.

## Numerical files

| File | Description |
| --- | --- |
| [`real.json`](../results/real.json) | Seven empirical cases, entry/exit histograms and budget curves |
| [`synthetic_main.json`](../results/synthetic_main.json) | 1,080 primary synthetic instances |
| [`heterogeneous.json`](../results/heterogeneous.json) | 120 heterogeneous-domain instances |
| [`comparators.json`](../results/comparators.json) | Exact enumeration and restricted-family coverage errors |
| [`joint.json`](../results/joint.json) | 3,000 pair/triple inclusion queries |
| [`real_joint.json`](../results/real_joint.json) | Joint inclusion of all individually possible profiles at B = 3 |
| [`sensitivity.json`](../results/sensitivity.json) | Weighted cuts, protected cuts, retained levels and observed-domain compression |
| [`stress.json`](../results/stress.json) | Scale checks and constructed edge cases |
| [`large_antichain.json`](../results/large_antichain.json) | Candidate-rich adversarial scale checks |
| [`correctness.json`](../results/correctness.json) | Independent small-domain verification counts |
| [`certificate_verification.json`](../results/certificate_verification.json) | Verification of finite witnesses for the empirical panels |
| [`dense_oracle.json`](../results/dense_oracle.json) | Independent dense enumeration and size extrema for budgets 0–3 |
| [`data_provenance.json`](../results/data_provenance.json) | Input fingerprints and encoding specification |
| `timing.json`, `timing_fair.json`, `large_antichain_timing.json` | Measured times; environment-specific |

In case summaries, `n` counts original rows, `u` distinct original vectors, `f` distinct original maximal vectors and `frontier_rows` original maximal rows. `K` contains the declared domain sizes; `M` counts cuts and `total_weight` sums their costs. Each `curves` record has five values: budget, necessary distinct profiles, possible distinct profiles, necessary original rows and possible original rows. The string `inf` in histograms denotes infeasibility. The [CSV tables](../results/tables/) expose the same aggregates in tabular form.

## Figures

| Figure | Editable source | Description |
| --- | --- | --- |
| 1 | [SVG](../figures/01_exact_envelopes.svg) | Exact membership envelopes; normalised budget |
| 2 | [SVG](../figures/02_comparator_errors.svg) | Errors of restricted coarsening families |
| 3 | [SVG](../figures/03_synthetic_fragility.svg) | Primary synthetic instances |
| 4 | [SVG](../figures/04_joint_feasibility.svg) | Joint feasibility conditional on individual feasibility |
| 5 | [SVG](../figures/05_heterogeneous_fragility.svg) | Heterogeneous domains and marginal distributions |

Each figure is also supplied as PNG and TIFF at 1,000 dpi. The images are regenerated from the recorded result files by `src/report.py`. The same code produces the flat CSV tables.

## Interpretation

The envelopes are properties of the declared finite data and transformation family. They are not confidence intervals or estimates of population behaviour. The empirical criterion directions are illustrative; the synthetic frequencies describe the specified design. Timing comparisons use paired implementations within one runtime and do not establish superiority over published skyline algorithms. The queue-based Horn algorithm may be slower than repeated scans on small rule sets.
