# Experimental protocol

The primary design was fixed before inspection of the corresponding benchmark results. The later witness, antichain and dense-oracle checks are identified below as additional diagnostics. The protocol was not publicly preregistered.

## 1. Empirical representations

| Source | Selected criteria | Directions | Representations |
| --- | --- | --- | --- |
| Wine, 178 rows | Alcohol, malic acid, magnesium, total phenols, colour intensity | All increasing | Quantile ranks, 5/10 requested bins |
| Brownlee Stack Loss, 21 rows | STACKLOSS, AIRFLOW, WATERTEMP, ACIDCONC | Decreasing, increasing, decreasing, increasing | Quantile ranks, 5/10 requested bins |
| Diamonds, 53,940 rows | Cut, colour, clarity; additionally carat and price for mixed panels | Native grades increasing; carat increasing, price decreasing | Native grades; mixed 5/10 requested numeric bins |

All rows are retained. No class labels are used for Wine. Numeric variables are oriented before discretisation. For $n$ observations and $K$ requested bins, candidate thresholds are the order statistics at ranks $\lceil in/K\rceil$, for $i=1,\ldots,K-1$. Repeated thresholds and thresholds equal to the maximum are removed. The resulting bins retain ties, with no jitter. A constant axis is omitted if it has no surviving threshold. Native grade order follows the source documentation. Actual domain sizes, threshold arrays, column directions, versions and fingerprints are recorded in [`data_provenance.json`](../results/data_provenance.json).

The directions define illustrative finite screens, not calibrated preferences or engineering set-points. These datasets are package-distributed copies; see [data attribution](../data/ATTRIBUTION.md).

## 2. Primary synthetic design

| Factor | Values |
| --- | --- |
| Criteria | 2, 5, 10 |
| Categories per criterion | 3, 5, 10 |
| Rows | 100, 300, 1,000, 3,000 |
| Latent dependence | Independent, negative, positive |
| Replicates | 10 per cell (1,080 instances) |

Standard normal variates are multiplied by the transpose of the Cholesky factor of an equicorrelation matrix, passed through the normal CDF and mapped to ordinal indices using floor and endpoint clipping. The latent off-diagonal correlations are $0$, $-0.9/(m-1)$ and $0.7$. SeedSequence `20261201` provides child streams in the product order of `src/benchmark.py`. The nine selected comparator cells have 300 rows, independent margins and replicate index zero. Seeds are numerical identifiers, not dates.

## 3. Heterogeneous-domain extension

| Factor | Values |
| --- | --- |
| Domains | (3,5,8), (5,7,8,5,10), (2,3,4,5,7,8,10) |
| Rows | 300, 3,000 |
| Margins | Independent uniform, independent upper-skewed |
| Replicates | 10 per cell (120 instances) |

The upper-skewed probability of a category is proportional to its index. The seed sequence is `[20261129, z]`, with `z` the zero-based design index.

## 4. Comparators and sensitivity

At unit cost, the admissible family for budget $B$ is counted by integer dynamic programming. If axis $j$ has $a_j$ available cuts and a deletion cap $c_j$, the number of completions with budget at most $b$ satisfies

$$
T_j(b)=\sum_{d=0}^{\min(c_j,b)}\binom{a_j}{d}T_{j+1}(b-d),\qquad T_{m+1}(b)=1.
$$

The uniform sampler chooses a deletion count with probabilities proportional to the summands and draws a uniform subset on that axis. Draws may repeat. Families with at most 1,000 maps are fully enumerated instead. Complete comparison enumeration is performed for selected case-budget families of at most 20,000 maps. It uses direct unpruned membership for small selected cases and the maximal-challenger reduction otherwise; the recorded `unpruned` flag distinguishes the modes.

The restricted comparator uses the identity, common binary thresholds on equal domains and common rank grids, retaining only admissible maps within budget. It is not an implementation of published grid resistance. Report missed possible rows and spurious necessary rows relative to the exact envelope. The independent dense oracle in §6 additionally enumerates all seven empirical families at budgets 0–3 without maximal-challenger pruning.

Sensitivity analyses cover minimum retained levels, protected middle cuts, higher middle-cut costs, axis-dependent costs and observed-domain compression. The latter changes the declared domain rather than relabelling it. Compare both absolute budgets and budgets normalised by the total declared cut cost. The full-cost bound need not be attainable.

## 5. Joint queries and scale checks

The synthetic joint design uses 30 independent arrays of 30 rows, five criteria and five categories, with seed `20261202`. For each array, 50 pairs and 50 triples of row indices are sampled without replacement within each target size, giving 3,000 queries. Structural admissibility is assessed over the full family. The least closure is checked against the repeated-scan implementation and, when feasible, by direct projection.

The three planned 10,000-row cases use five criteria and five categories. They have singleton distinct maxima. Constructed tie, chain, antichain, plateau, duplicate-heavy and unoccupied-level examples supplement this design. Three additional eight-axis antichains with 1,000, 3,000 and 10,000 distinct maximal profiles assess candidate-rich scaling. Timing comparisons use the same compiled runtime; the fair comparison separates skyline preparation and initial compilation from core timings.

## 6. Verification and additional empirical diagnostics

- All nonempty subsets of the 2×2×2 and 3×3 domains, and 1,000 random small cases with heterogeneous constraints and costs, are checked against independent direct projection and dominance. Random seed: `20261130`.
- All finite empirical singleton witnesses are checked constructively.
- At budget three the entire set of individually possible distinct targets is submitted to the joint solver for each empirical panel. Both closure implementations must agree. Structural admissibility and budget feasibility are reported separately.
- The dense upper-orthant oracle reconstructs quotient cells from all original distinct profiles and multiplicities. Repeated reverse cumulative sums count each upper orthant. A cell is maximal if its upper-orthant count equals its own multiplicity. It enumerates all 30,740 admissible maps with deletion budget at most three across the seven empirical panels and compares necessary/possible flags at budgets zero through three and realised size extrema.

These additional diagnostics do not constitute independent data samples or a public preregistration. All cases, including stable frontiers and unfavourable timing comparisons, remain in the result files. Synthetic frequencies describe the fixed design, not a population of datasets. The proofs establish exactness within the model; the numerical checks test the implementation.
