# Pareto frontier audit

**Exact membership certificates under ordinal coarsening · v1.0.0**

This software computes the minimum cost of entering or leaving a Pareto frontier when adjacent ordinal categories are merged. It also determines which observations are necessarily or possibly maximal within a deletion budget and whether a set of targets can become maximal under one common transformation.

The audit preserves the identities and multiplicities of observations. It operates on a declared ordered domain, with positive cut costs, protected boundaries and minimum retained category counts.

## Example

Two incomparable profiles may become comparable after an ordinal boundary is removed. An initially dominated profile can also enter the frontier by tying its dominators. Individual entry certificates do not, in general, combine into a valid joint certificate.

The [worked example](docs/USAGE.md) uses four constructed profiles and can be run directly:

```sh
python examples/quickstart.py
```

## Results at a glance

The independent enumeration tests cover 1,766 small-domain instances. The evaluation includes 1,200 synthetic instances and seven representations of three empirical datasets (Wine, Stack Loss and Diamonds). A further dense upper-orthant oracle enumerates 30,740 admissible transformations at budgets up to three across the empirical panels.

![Necessary and possible Pareto membership for three empirical representations](figures/01_exact_envelopes.svg)

The shaded area is the membership gap between the necessary and possible sets. It is not a confidence interval. The possible set need not be attainable as a single frontier.

## Reproduce the evaluation

Use Python 3.13.5 in a writable copy of the distribution. The [recorded dependency versions](requirements-lock.txt) identify the Linux environment used for verification. The benchmark inputs are loaded from installed packages; the source fingerprints are checked before the experiments run. No separate dataset download is required.

**Linux**

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python verify.py
.venv/bin/python tests/test_distribution.py
.venv/bin/python reproduce.py
.venv/bin/python verify.py --outputs
```

**Windows** (PowerShell 5.1 or later; native execution not tested)

```powershell
py -3.13 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
& .\.venv\Scripts\python.exe verify.py
& .\.venv\Scripts\python.exe tests/test_distribution.py
& .\.venv\Scripts\python.exe reproduce.py --numeric-only
& .\.venv\Scripts\python.exe verify.py --outputs --numeric-only
```

The commands above are for software reproduction, not repository administration. Installation requires access to the Python package index. Execution uses local files. A fresh installation and native Windows/macOS execution have not been validated. `--numeric-only` regenerates the numerical outputs and CSV tables without rendering figures. Figure bytes can differ across rendering environments. Timings are measured separately and are not included in the deterministic output manifest.

Run `verify.py` **before** replay to check the distribution. After replay use `verify.py --outputs`; the timing files will have changed. The expected output manifest is kept unchanged. Do not run the validation scripts with Python's `-O` option, which disables assertions.

## Documentation

| Resource | Contents |
| --- | --- |
| [Mathematical specification](docs/MATHEMATICAL_SPECIFICATION_EN.md) | Definitions, exact certificates, proofs, complexity and counterexamples |
| [Experimental protocol](docs/EXPERIMENTAL_PROTOCOL.md) | Data representations, synthetic designs, comparators and validation |
| [Usage](docs/USAGE.md) | Input convention, worked example and output interpretation |
| [Results index](docs/RESULTS.md) | Output schema, tables, figures and interpretation |
| [Data attribution](data/ATTRIBUTION.md) | Sources, provenance and licensing boundaries |

## Files

| Path | Purpose |
| --- | --- |
| `src/pareto.py` | Exact interval-based solver and Horn closure |
| `src/datasets.py` | Loading, orientation and encoding of benchmark data |
| `src/benchmark.py` | Primary evaluation and sensitivity analysis |
| `src/dense_oracle.py` | Independent empirical enumeration |
| `src/extra_checks.py`, `src/real_joint.py`, `src/timing_fair.py` | Witness checks, joint queries and timing comparisons |
| `tests/verify.py` | Small-domain direct enumeration oracle |
| `src/report.py` | Aggregate tables and figures (SVG, PNG and TIFF) |
| `results/` | Aggregate JSON/CSV outputs and timing records |
| `data/` | Source attribution and expected fingerprints |
| `SHA256SUMS.txt` | Distribution integrity manifest |
| `EXPECTED_DETERMINISTIC_SHA256.txt` | Replay expectations excluding timing records |

## Citation and licences

Use [CITATION.cff](CITATION.cff) to cite the software version. The software and tests are distributed under the [MIT licence](LICENSE). Original documentation, aggregate results and figures are licensed under [CC BY 4.0](LICENSE_DATA_AND_DOCS.txt), subject to third-party rights. Source datasets and third-party dependencies retain their own terms. The package does not redistribute source records or row-level derivatives.
