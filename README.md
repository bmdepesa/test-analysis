# Rancher test analysis

Analysis of the end-to-end tests for Rancher Manager and how they relate to the server source. It answers three questions:

1. Which source code do the e2e tests cover, and where are the gaps?
2. Where should coverage be improved first?
3. What inputs and configuration does each backend e2e test need to run?

Scope: `rancher/` (server source), the e2e tests in `tests/` (live-environment validation), and `rancher/tests/` (API integration, envtest controller tests and v2prov). For the run requirements it also reads the cloned `shepherd/` and `tfp-automation/` repos.

The analysis is static. Nothing in `tests/`, `rancher/`, `shepherd/` or `tfp-automation/` was modified, and no tests were run.

## Files

### Coverage mapping

| File | Contents |
|---|---|
| [`tests-classification.md`](tests-classification.md) / [`.json`](tests-classification.json) | 361 test files and 1,789 test functions grouped into 31 areas, with style, suites, test names and build-tag tiers. |
| [`source-classification.md`](source-classification.md) / [`.json`](source-classification.json) | 1,118 source files in 433 packages grouped into 27 domains. The JSON has the domain of each file. |
| [`source-test-mapping.md`](source-test-mapping.md) / [`.json`](source-test-mapping.json) | Source package to test areas, with strength and rationale. It also has a reverse map, the uncovered packages, and the unclear mappings (U01–U18). |
| [`recommendations.md`](recommendations.md) | Where to add coverage, in priority order. |

### Test run requirements

| File | Contents |
|---|---|
| [`test-run-requirements.md`](test-run-requirements.md) / [`.json`](test-run-requirements.json) | What each test needs: how inputs are supplied, the baseline every test needs, run profiles P0–P3, config keys, env vars, tools and services, build tags, package defaults, tests that change server state, per-package requirements and quick wins. |
| [`test-run-requirements-config-schema.md`](test-run-requirements-config-schema.md) | Field-level schema (types, defaults, `<required>` markers) of each `CATTLE_TEST_CONFIG` key, taken from the shepherd and tfp-automation structs. |
| `scripts/` | Generators: `extract_tests.py`, `model.py`, `build_analysis.py` for the mapping, and `extract_requirements.py`, `build_requirements_md.py` for the run requirements. |

## Headline numbers

Source packages by test coverage:

| Rating | Packages |
|---|---|
| strong | 189 |
| partial | 122 |
| direct | 56 |
| indirect-only | 43 |
| uncovered | 23 |

Test files by run profile:

| Profile | Needs | Files |
|---|---|---|
| P0 | A Rancher server only | 10 |
| P1 | Rancher plus an existing downstream cluster | 55 |
| P2 | Extra config or an external service | 86 |
| P3 | Cloud infrastructure | 136 |

Of the 361 test files, 287 are live-validation tests. Only 32 api-integration files and 8 envtest files can run without a live environment.

## Run requirements: key points

- Tests read a YAML file named by `CATTLE_TEST_CONFIG`. Every test needs a `rancher` block with at least `host` and `adminToken`.
- A value of `<required>` in a defaults file fails config verification. Placeholders of the form `<HB_*>` only produce a warning.
- tfp-automation tests run the `terraform` binary through terratest. Only `interoperability/qainfraautomation` uses `tofu` and `ansible-playbook`.
- Shepherd's Helm client looks for a binary named `helm_v3`, not `helm`.
- Build tags (`validation`, `extended`, `sanity`, `recurring`, `pit.*` and version gates such as `!2.12`) decide what runs. The repo doesn't say which tags your CI uses.

## Method and limits

- Most tests are black-box (Shepherd, Steve and Norman clients), so there is no call graph. Links come from the feature or API resource a test exercises. They are judgment calls, marked `basis: feature/API-level inference`.
- Only `rancher/tests/**` imports `rancher/pkg/**`. Those imports are recorded as `direct` and are the only machine-verified links.
- Coverage means an e2e test exercises the area, not that it asserts on the package's behaviour. Package overrides in `model.py` (`OVERRIDES`) refine the domain-level links.
- In-package unit tests (`*_test.go` under `rancher/pkg`) are listed for context only. They aren't e2e tests.
- The run requirements miss anything the code builds at runtime, such as keys assembled from variables, and values that exist only in CI or pipeline configuration.
- A few cloud-related files are flagged as weak evidence and kept at P2 rather than P3.

## Regenerating

Run these from the workspace folder:

```bash
# coverage mapping
python3 test-analysis/scripts/build_analysis.py <repo-root> test-analysis

# run requirements (includes the cloned shepherd and tfp-automation repos)
python3 test-analysis/scripts/extract_requirements.py . /tmp/requirements_raw.json shepherd tfp-automation
python3 test-analysis/scripts/build_requirements_md.py . /tmp/requirements_raw.json test-analysis
```

The feature catalog in [`../rancher-analysis/`](../rancher-analysis/) reads `tests-classification.json`, so regenerate the mapping before regenerating the catalog.
