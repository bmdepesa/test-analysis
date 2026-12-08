# Recommendations: where to improve e2e test coverage

Based on `source-test-mapping.json`, `source-classification.json` and `tests-classification.json`.

Caveat: apart from the 56 `direct` packages, the links are feature-level inference. The recommendations below point to where coverage looks weakest. Before writing tests, confirm each gap by reading the code or checking CI history.

## How coverage is distributed today

| Observation | Evidence |
|---|---|
| Test effort is concentrated in auth and RBAC. | SCIM (199 test funcs), auth providers (197), tokens (171), global roles (145), role templates (142) and projects (127) make up about 55% of all test funcs. |
| Provisioning has breadth but little depth. | `provisioning-core` has 49 files but 54 funcs (one scenario per file), and `provisioning-environments` has 29 files and 29 funcs. These are matrix tests with little per-controller assertion. |
| Downstream controllers and agent plumbing are never asserted on. | 43 packages are `indirect-only` and 122 are `partial`. Another 23 are `uncovered` (about 11.6k LOC). |
| Nothing exercises the `rancher/pkg/controllers` tree directly. | Only 8 envtest controller test files exist (`authconfig`, `deferRegistration`, `feature`, `globalroles` ×3, `oidc`, `scim`), against about 69k LOC of controllers. |
| Many tests are hard to run. | 287 of 361 files are `live-validation` and need a live Rancher, cloud credentials and build tags. Only 32 `api-integration` and 8 envtest files can run on every PR. |

## Priority 1: high-risk code with no real e2e assertion

### 1. Agent cleanup and AD migration
- **Packages:** `pkg/agent/clean` (1.2k LOC) and `pkg/agent/clean/adunmigration` (1.7k LOC).
- **Status:** `uncovered`. They have only 6 unit-test files between them.
- **Why:** This is destructive migration code that runs in the agent: it deletes duplicate and orphan bindings and migrates AD identities. A regression here causes data loss that surfaces only at upgrade time.
- **Recommend:** Add an `api-integration` or envtest suite. Seed duplicate and orphan CRTB/PRTB/GRB objects and AD-style principals, run the cleanup, and assert on the results. Add an upgrade-path validation that runs it against a populated Rancher.

### 2. Secret migrator
- **Package:** `pkg/controllers/management/secretmigrator` (703 LOC).
- **Status:** `uncovered`.
- **Why:** It moves credentials into Secrets, and a failure silently breaks cluster credentials.
- **Recommend:** Add an envtest suite in the style of `rancher/tests/controllers/*` that builds clusters with inline credentials and asserts they are migrated and the originals cleared.

### 3. Audit logging
- **Packages:** `pkg/auth/audit` (1.8k LOC) and `pkg/controllers/auditlog`.
- **Status:** Only the SCIM audit-log suite (`scim_audit_log_test`) touches them, so both are `partial`.
- **Recommend:**
  - Add an AuditPolicy CR lifecycle test (create, update, invalid policy).
  - Add log-content tests: redaction of secrets and tokens, level filtering, and the verbosity settings.
  - Add a negative test that a denied request is still logged.
  - Do this in the API-integration tier, not live-validation.

### 4. Cluster agent, tunnel and system agent
- **Packages:** `cmd/agent`, `pkg/tunnelserver`, `pkg/dialer`, `pkg/jailer`, `pkg/agent/cluster`, `pkg/agent/rancher`, `pkg/controllers/management/systemagent` and `agentupgrade`.
- **Status:** `indirect-only` or `partial`. Every cluster depends on them, but no test asserts on them.
- **Recommend:**
  - Add disconnect and reconnect tests: kill the agent, assert the cluster goes `Unavailable`, then assert it recovers.
  - Add an agent upgrade test (rolling the agent image or the `cattle-cluster-agent` version).
  - Add a tunnel authorization negative test (bad token or CA).
  - Add a `systemagent` upgrade test (plan applied, version bumped).
  - Today these failures show up only as an unrelated provisioning timeout.

## Priority 2: features that are partly tested

### 5. Auth providers without suites
- **Packages:** GitHub, GitHub App, Google OAuth, Azure AD, Cognito and generic OIDC (about 6k LOC with client code).
- **Status:** Their only e2e touch is the generic `authconfigs` integration test, which imports the packages. This is shallow, and they appear as `direct` in the mapping, which overstates their coverage.
- **Recommend:**
  - Add provider suites in the style of the existing Keycloak, AD and OpenLDAP suites.
  - Use mock or sandbox IdPs: a mock OAuth server for GitHub, Google and Azure, and the existing Keycloak for generic OIDC.
  - Cover config validation, login, group and user mapping, token refresh (`providerrefresh`) and access-mode restrictions.
  - Azure's migration paths (`azure/clients`) are the riskiest.

### 6. Network policy and project isolation
- **Package:** `pkg/controllers/managementuser/networkpolicy` (1.4k LOC).
- **Status:** `partial`. See U06 in the mapping.
- **Recommend:** Clarify what `validation/networking/connectivity/network_policy_test` actually asserts. Then add tests for project network isolation and the policy rules the controller generates: pod to pod across projects, namespace moves, and node ports.

### 7. Downstream workload controllers
- **Packages:** `managementagent/{workload,endpoints,ingress,dnsrecord,targetworkloadservice,externalservice,podresources}` and `managementuser/{nodesyncer,secret,healthsyncer}` (about 7k LOC).
- **Status:** `partial`. Existing workload tests create workloads but don't assert on what these controllers produce.
- **Recommend:**
  - Add assertions on `endpoints` and `targetworkloadservice` (the generated Services and Endpoints).
  - Add assertions on DNS record resolution.
  - Add assertions on `nodesyncer` (node label and taint sync, with RBAC) and `secret` (namespace-scoped secret copying and project-scoped secret propagation).

### 8. Cluster registration and cluster lifecycle
- **Packages:** `clusterregistrationtoken`, `clusterdeploy`, `usercontrollers`, `clustermanager`, `systemtemplate` and `pkg/cluster`.
- **Status:** `partial`.
- **Recommend:**
  - Add registration-token tests: rotation, import YAML contents, a revoked token being refused, and the private-registry and agent-customization manifest variants.
  - Move the unit-level checks from `pkg/cluster` (private registry, agent customization) into assertions in provisioning tests, such as checking the deployed agent spec.

### 9. Hosted clusters and drivers
- **Packages:** AKS, EKS and GKE operators, Alibaba (ACK), `clusterupstreamrefresher`, and vSphere/OCI customizations.
- **Status:** Hosted has 6 files and 12 funcs. Alibaba, vSphere and OCI have no tests.
- **Recommend:**
  - Add upstream-drift tests (change the cluster at the provider, assert Rancher refreshes it).
  - Add import-hosted-cluster and node-pool update tests.
  - Add ACK and vSphere provisioning smoke tests if the product still supports them. Otherwise record that they are out of scope.

### 10. Catalog and charts
- **Packages:** `pkg/catalogv2/*`, `controllers/dashboard/{chart,helm,plugin,systemcharts}` and `pkg/image/appco`.
- **Status:** Integration coverage is decent, but the chart-validation suites need external services.
- **Recommend:**
  - Add OCI and git repo failure modes: auth failure, unreachable repo, retry and backoff.
  - Add `systemcharts` upgrade and downgrade behaviour.
  - Add private-registry rewriting for system charts.
  - Add AppCo charts and the Prime-only paths (U16) to a tier that runs in CI, not only under the `prime` tag.

## Priority 3: gaps in platform and infrastructure

### 11. Server bootstrap, TLS and data seeding
- **Packages:** `pkg/data/management` (2.9k LOC), `pkg/rancher` (2.3k LOC), `pkg/tls`, `pkg/cacerts` and `pkg/multiclustermanager`.
- **Status:** `partial` or `indirect-only`. Only the HA install and post-release tests touch them.
- **Recommend:**
  - Add a fresh-install suite: default roles, role templates, node drivers and bootstrap admin are present and correct.
  - Add TLS source variations: rancher-generated, secret and Let's Encrypt.
  - Add `cacerts` rotation.
  - Add `rancher` migrations tests (run on an upgrade with seeded legacy objects).
  - Run these in upgrade pipelines, since migrations only matter there.

### 12. Telemetry, SCC and metrics
- **Packages:** `pkg/telemetry` (0.9k LOC), `pkg/scc/**` and `pkg/metrics` (0.5k LOC).
- **Status:** `indirect-only`.
- **Recommend:**
  - SCC: add registration, offline and deregistration flows with a mocked SCC endpoint. Cover `pkg/scc/*` and its deployer.
  - Metrics: add a scrape test (metrics endpoint exists and key counters move).
  - Telemetry: add a collection test with a stubbed endpoint.

### 13. Legacy RKE1 code
- **Packages:** `pkg/kontainer-engine/**` (about 3.9k LOC), `managementlegacy/compose`, `clusterprovisioner` and `drivers/kontainerdriver` (about 2.1k LOC).
- **Status:** `uncovered`, with almost no unit tests either.
- **Recommend:** Don't add new e2e tests until the support status is confirmed. If RKE1 is end-of-life, mark these packages as deprecated and remove them. If it is still supported, add a minimal RKE1 provision, scale and delete smoke test, because the code is currently unprotected.

## Priority 4: structural improvements

### 14. Add envtest controller suites for high-churn controllers
The envtest pattern in `rancher/tests/controllers` runs on a PR without a live cluster or cloud credentials. Only 8 files use it.

Best candidates by size and the cost of a regression:
- `pkg/controllers/management/auth` (CRTB/PRTB/token/user handlers)
- `managementuser/rbac`
- `management/clusterprovisioner`-adjacent cluster controllers
- `dashboard/chart`
- `operations/*`

### 15. Move assertions down the pyramid for provisioning matrices
Many `provisioning-*` files differ only by provider, OS, network mode or distro. Keep one deep scenario per code path. Where the difference is only configuration, move it into table-driven checks in the v2prov tier, which runs without cloud credentials.

### 16. Make tier and gating visible
Build tags (`validation`, `extended`, `sanity`, `recurring`, `pit.*` and version gates like `!2.12`) decide what runs, and they can't be resolved from the repo (U18). Publish a generated CI-tier manifest per area. Then a package like `pkg/controllers/dashboard/helm` can be shown as covered by a test that actually runs on PRs, not only nightly or on demand.

### 17. Resolve the unclear items
Several uncertain mappings (U02–U17) are cheap to settle by reading a test for 10 minutes. They would turn `partial` ratings into either real coverage or real gaps. Start with U03 (Norman vs Steve), U06 (network policy) and U07 (audit).

### 18. Replace import-level "direct" for the authconfig test
`rancher/tests/v2/integration/authconfigs` imports almost every provider package but exercises each one only through the generic AuthConfig path. Treat those `direct` ratings as `partial` until provider suites exist (recommendation 5).

## Suggested order

1. Items 1, 2 and 3: destructive or silent-failure code with no tests.
2. Items 4 and 14: they give the most coverage for the least infrastructure, because envtest suites can run on every PR.
3. Items 5, 6, 7 and 8: finish features that are already half-tested.
4. Items 11 and 12, with the upgrade pipeline.
5. Items 9, 10 and 13 once product scope is confirmed.
6. Items 15 to 18 as ongoing hygiene.
