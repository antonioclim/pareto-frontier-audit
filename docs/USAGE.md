# Using the exact audit

## Input convention

Supply a nonempty two-dimensional array of one-based integer category indices and the declared domain sizes `K`. Each coordinate is oriented so that a larger index is preferred for the specified screening operation. The implementation does not infer directions from data. A larger index need not imply a better physical or economic outcome in a real application.

`Model(K, r=None, w=None, p=None)` accepts minimum retained category counts `r` (default two per criterion), positive integer cut costs `w` (default one) and protected cut identifiers `p` (default empty). Cuts are indexed internally from zero, by criterion and then by adjacent boundary. The public mathematical convention is one-based: a cut after category `c` separates `c` and `c+1`. Use `model.cuts` to translate identifiers.

## Worked example

Consider four profiles with both criteria increasing:

| Profile | Criterion 1 | Criterion 2 | Initial status |
| --- | ---: | ---: | --- |
| A | 2 | 3 | Maximal |
| B | 3 | 2 | Maximal |
| C | 1 | 3 | Dominated |
| D | 2 | 2 | Dominated |

The two axes have three declared levels and must retain at least two. C can enter the frontier by deleting the first cut on axis 1. D can enter by deleting the second cut on both axes. Both targets are individually feasible, but their joint inclusion would delete both cuts on axis 1, violating the retained-level constraint.

Run [`examples/quickstart.py`](../examples/quickstart.py) to calculate these certificates. The script checks the individual witnesses against reconstructed quotient profiles.

## Solver outputs

`Model.solve(X)` returns a tuple in this order:

| Output | Meaning |
| --- | --- |
| `u` | Distinct original profiles, sorted by NumPy |
| `inv` | Map from each original row to its distinct profile |
| `mult` | Multiplicity of each distinct profile |
| `f` | Initial maximal-membership mask over `u` |
| `S` | Distinct initially maximal challengers |
| `O`, `E` | Exact exit and entry costs over `u` |
| `win` | Index into `S` for a finite exit witness of an initially maximal profile; `-1` otherwise |
| `heights` | Upper endpoints of the entry-certificate intervals |

The sentinel `INF` denotes infeasibility under the declared constraints, not an observed numerical cost. For a finite nonnegative budget below `INF`, the masks `O > B` and `E <= B` give the necessary and possible sets over distinct profiles; index them by `inv` to recover original-row membership. A profile may appear in more than one original row.

For joint inclusion of targets `T`, use `model.closure(model.rules(T, S))`. The least closure is returned as a set of cut identifiers, together with the rule trace. Test `model.allowed(D)` before interpreting `model.cost(D)` as a feasible minimum. An inadmissible closure certifies impossibility; a closure exceeding the budget certifies budget infeasibility. Joint exclusion and maximum frontier cardinality are different problems.

## Checks

- `verify.py` checks the original distribution against its file manifest; unexpected files are rejected, except local environment and cache directories.
- `tests/test_distribution.py` exercises the distribution verifier on constructed integrity failures.
- `tests/verify.py` compares exact costs and certificates against independent direct enumeration on small ordinal domains.
- `src/dense_oracle.py` checks the seven empirical representations with a separate counting algorithm.

The solver is a research implementation for finite ordinal arrays and explicit per-axis constraints. The specification permits more general downward-closed families, but the implementation does not expose a general admissibility oracle. Very large declared domains or joint target sets may require substantial memory; use the declared-domain and rule-incidence bounds in the [specification](MATHEMATICAL_SPECIFICATION_EN.md).
