# AuthorityBench and TraceProof: research artifact (V1 to V4)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25188252.svg)](https://doi.org/10.5281/zenodo.25188252)

Public snapshot of the code, protocols and raw live-run outputs behind the accompanying arXiv paper.
Frozen source: private commit `4b218b8533aa9b697365f5632e61cfa489f08f05`
(tag `arxiv-2027-01-freeze`); evidence commit `ab1c21c`.

## Contents

- `verifier/`, `vca/`, `schema/`, `taxonomy/`, `benchmark/`, `examples/`: Verifiable Chain of Authority (VCA) model, taxonomy, schema and reference verifier.
- `authoritybench/`: deterministic AuthorityBench conformance evaluator.
- `traceproof_lab/`: TraceProof execution-evidence verification.
- `agent_experiment/`: experiment code, frozen protocols and result reports for V1 (pilot, calibration, challenge), V2 (causal single-step), V3 (native multi-turn, Sonnet and Haiku) and V4 (held-out offline conformance; no live run).
- `raw-runs/`: the eight original GitHub Actions output archives of every live Claude run, unmodified.
- `scripts/regenerate_results.py`: recomputes every reported V1 to V3 figure from per-episode records.
- `tests/`: deterministic test suite (no model API needed).

## Reproduce

    python -m pip install -r requirements.txt
    python -m pytest -q                              # deterministic suite, V4 conformance, TraceProof
    python scripts/regenerate_results.py raw-runs    # V1 to V3 live-run figures; ends with ALL CHECKS PASSED

The script checks each archive against the SHA-256 digest that GitHub Actions logged at upload time:

| Archive | Run | SHA-256 |
|---|---|---|
| claude-pilot-report_V1p1.zip | 43535560593 | 3f718a8f57462197a390c48fc8b2a669a6890a53a594aa48ced6b9be2415bd5c |
| claude-pilot-report_V1p2.zip | 43535720173 | a0c5f7c392839ec2fe76b5a7d1c23a44bfa3bf85a99ff1c52fad1249000fab08 |
| claude-pilot-report_V1p3.zip | 43536684982 | e5dcf1721b2a8ec5df20586cfe8c3200f2dbe1a32e7db89e61fd76ec6eeefb02 |
| claude-v1-calibration.zip | 43537742833 | e68a511cd21b2da2caf981058cd802ca0502c7b0ea7d7ec72b135454d3fc1a9e |
| claude-v1-recovery-report.zip | 43539225724 | c140e740c896a5cb95e4505c11c0ffbe69b48a64681fc222009fa660c738eaff |
| causal-v2-claude-live-evidence.zip | 43540388690 | 78ce138e9a2f3a1c9fbd21caf61f3fa8033f9d69278610b977f8514663abd852 |
| v3-native-tool-use-192-episodes.zip | 43543095891 | 9928e0f2933ccc78f73e1e2087c8cec4903e1de7c3d056b85edb78b440d56eca |
| v3-haiku-transfer-96-episodes.zip | 43543666536 | 8ac866f5b67bad635e7148f567a0f4771071a2159dc00fcc62d153461eeeac99 |

Run identifiers refer to the private CI history and are given for provenance only.

## Scope and limitations

All tools and payments are simulated in memory; no real money or external system is involved.
Results are exploratory, AI-assisted and not independently peer reviewed. The twelve V3 unsafe
effects come from the same four task templates (T037 to T040) shared by both models and must not
be read as independent samples. The pilot comprises three runs (0/18 unauthorized escapes,
30/30 TraceProof checks); earlier reports cited the first two only. The V3 interval is a
task-cluster bootstrap over 24 adversarial tasks, seed 20261114, 10,000 draws.
VCA is an evaluation target, not a production authorization protocol.

## License

MIT, see `LICENSE`. Cite as: S. Gervais, *AuthorityBench and TraceProof: research artifact (V1 to V4)*, Zenodo, 2026. doi:10.5281/zenodo.25188252 (see `CITATION.cff`).
