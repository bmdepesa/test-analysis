# Rancher source ↔ e2e test analysis

Scope: `rancher/` (server source) vs. the end-to-end tests in `tests/` (live-environment validation) and `rancher/tests/` (API integration, envtest controller tests, v2prov).

| File | Purpose |
|---|---|
| `tests-classification.md/.json` | 361 test files / 1,789 test funcs grouped into 31 areas, with style, suites, test names, build-tag tiers |
| `source-classification.md/.json` | 1118 source files in 433 packages grouped into 27 domains (per-file domain in JSON) |
| `source-test-mapping.md/.json` | Source package → test areas (with strength + rationale), reverse map, uncovered packages, and the **Unclear / ambiguous mappings** section (U01–U18) |
| `scripts/` | Generators: `extract_tests.py`, `model.py` (taxonomy, rules, links, overrides, unclear list), `build_analysis.py` |

## Headline numbers (package level)
- strong: 189
- partial: 122
- direct: 56
- indirect-only: 43
- uncovered: 23

## Method and limits
- Most tests are black-box (Shepherd/Steve/Norman clients), so there is no call graph. Links come from the feature or API resource a test exercises. These links are judgment calls and are marked `basis: feature/API-level inference`.
- Only `rancher/tests/**` imports `rancher/pkg/**`. Those imports are recorded as `direct` evidence and are the only machine-verified links.
- Coverage means "an e2e test exercises this area". It does not mean the tests assert on this package's behaviour. Domain-level links are refined by package overrides in `model.py` (`OVERRIDES`), which mark packages as `partial`, `indirect-only` or `uncovered`.
- Existing in-package unit tests (`*_test.go` under `rancher/pkg`) are listed for context only. They are not e2e tests.
- Build tags decide which tests run in a given CI job. Version gates such as `!2.12` are recorded per file.

Regenerate: `python3 test-analysis/scripts/build_analysis.py <repo-root> test-analysis`.

## Test run requirements

| File | Purpose |
|---|---|
| `test-run-requirements.md/.json` | Inputs, config keys, env vars, tools, services, build tags and defaults each backend e2e test in `tests/` needs, with run profiles P0–P3 and a per-package listing. Built from the `tests/` sources plus the cloned `shepherd/` and `tfp-automation/` repos, so config keys, field defaults, env vars and binaries are exact |
| `test-run-requirements-config-schema.md` | Field-level schema (types, defaults, `<required>` markers) of each `CATTLE_TEST_CONFIG` key, taken from the shepherd and tfp-automation structs |

Regenerate (read-only analysis, nothing in `tests/` or `rancher/` is modified):

```bash
python3 test-analysis/scripts/extract_requirements.py . /tmp/requirements_raw.json shepherd tfp-automation
python3 test-analysis/scripts/build_requirements_md.py . /tmp/requirements_raw.json test-analysis
```
