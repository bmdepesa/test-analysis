# Source → test mapping

## How to read this

- Tests are classified by path into areas (tests-classification.json).
- Source files are classified into domains by ordered path rules (source-classification.json).
- Each domain is linked to test areas with a strength and rationale (feature/API-level inference).
- Direct import evidence from rancher/tests/** to rancher/pkg/** upgrades a link to 'direct'.
- Packages with no link are 'uncovered'; ambiguous areas are listed under 'unclear'.

Strength: **direct** = test imports package · **strong** = feature exercised end-to-end · **partial** = side effect/subset · **indirect** = prerequisite only.


## Domain → test areas


### `auth-providers` — Auth providers & login

| Test area | Strength | Rationale |
|---|---|---|
| `auth-providers` | strong | AD/OpenLDAP/Keycloak(SAML,OIDC)/generic SAML suites configure the provider, log in and check principals/groups. GitHub, Google, Azure, Cognito, GitHub App have no validation suites. |
| `auth-kubeapi` | partial | Auth-provider token review via downstream kube-apiserver. |
| `auth-users` | partial | Local provider & user login exercised by user tests. |


Packages: 39 · coverage: direct=15, partial=2, strong=21, uncovered=1


### `auth-tokens` — Tokens & kubeconfigs

| Test area | Strength | Rationale |
|---|---|---|
| `auth-tokens` | strong | Token / ext Token / Kubeconfig CRUD, TTL, watch-list, legacy compatibility. |
| `auth-kubeapi` | strong | ClusterAuthToken / ACE path validated by kubeapiauth_ace and tokenreview suites. |


Packages: 10 · coverage: direct=3, strong=7


### `auth-scim` — SCIM

| Test area | Strength | Rationale |
|---|---|---|
| `auth-scim` | strong | ~190 test funcs across OpenLDAP, Keycloak SAML, multi-provider, security, login and audit-log suites; envtest token-expiry controller test. |


Packages: 2 · coverage: direct=1, strong=1


### `auth-oidc` — Rancher OIDC provider

| Test area | Strength | Rationale |
|---|---|---|
| `auth-oidc` | strong | OIDC client + provider flow suites and envtest OIDCProviderSuite. |


Packages: 6 · coverage: direct=2, strong=4


### `auth-users` — Users, retention, activity

| Test area | Strength | Rationale |
|---|---|---|
| `auth-users` | strong | User CRUD, retention, activity, immutability suites. |
| `auth-providers` | partial | Group-membership refresh / password-change request touched via AD & OpenLDAP suites. |


Packages: 11 · coverage: partial=1, strong=10


### `auth-audit` — Audit logging

| Test area | Strength | Rationale |
|---|---|---|
| `auth-scim` | partial | Only SCIM audit-log is asserted (scim_audit_log_test); general audit policy / log writer has no e2e test. |


Packages: 4 · coverage: partial=4


### `rbac-globalroles` — Global roles & bindings

| Test area | Strength | Rationale |
|---|---|---|
| `rbac-globalroles` | strong | Large global role / GRB / v2 inherited-rules suites + envtest globalroles controller suites. |
| `rbac-resources` | partial | Restricted admin / standard-user checks in resource RBAC suites. |


Packages: 7 · coverage: direct=1, strong=6


### `rbac-roletemplates` — Role templates, CRTB/PRTB, impersonation

| Test area | Strength | Rationale |
|---|---|---|
| `rbac-roletemplates` | strong | RTB, CRTB/PRTB, aggregated cluster roles, impersonation suites. |
| `rbac-resources` | strong | Per-role verification of workload/secret/ingress/config/cert access depends on these controllers. |
| `projects-namespaces` | partial | Project role bindings exercised in project RBAC suites. |


Packages: 11 · coverage: direct=3, strong=8


### `projects-namespaces` — Projects, namespaces, quotas

| Test area | Strength | Rationale |
|---|---|---|
| `projects-namespaces` | strong | Project/namespace/quota suites. |
| `rbac-roletemplates` | partial | Project member permissions. |
| `steve-api` | partial | Project-scoped secrets listed via VAI/steve. |


Packages: 18 · coverage: direct=1, partial=1, strong=16


### `steve-api` — Steve / API server layer

| Test area | Strength | Rationale |
|---|---|---|
| `steve-api` | strong | Steve API integration suite, schema guard, VAI, CRD generation. |
| `workloads` | partial | Used as transport by most tests. |


Packages: 21 · coverage: direct=2, partial=3, strong=16


### `norman-api` — Norman (v3) API customizations & stores

| Test area | Strength | Rationale |
|---|---|---|
| `workloads` | partial | Norman stores for workload/pod/ingress/secret back the v3 API; v2 tests mostly use steve/k8s so coverage is incidental. |
| `rbac-roletemplates` | partial | v3 role-template/project APIs used by RBAC tests (via v3 clients). |


Packages: 21 · coverage: partial=21


### `workload-agents` — Downstream workload/network controllers

| Test area | Strength | Rationale |
|---|---|---|
| `workloads` | partial | Workload create/ingress/DNS exercised in integration workloads suites; endpoints/dns/targetworkloadservice behaviour not asserted individually. |
| `projects-namespaces` | partial | nslabels / nsserviceaccount side effects. |
| `workloads` | partial | Network policy suite covers networkpolicy package partially. |


Packages: 15 · coverage: partial=15


### `settings-features` — Settings & features

| Test area | Strength | Rationale |
|---|---|---|
| `settings-features` | strong | Settings suite + feature controller envtest suite. |
| `rbac-globalroles` | partial | features_test in rbac integration. |


Packages: 13 · coverage: direct=5, strong=8


### `cluster-core` — Cluster management core

| Test area | Strength | Rationale |
|---|---|---|
| `cluster-core` | partial | Integration cluster tests cover node/PV/PVC/proxy/defaults; lifecycle controllers are exercised via every provisioning test. |
| `provisioning-core` | indirect | Every downstream provisioning test requires cluster controllers but asserts only on outcome. |
| `v2prov-provisioning` | indirect | Same. |


Packages: 43 · coverage: partial=41, uncovered=2


### `connectivity` — Agent, tunnel & proxies

| Test area | Strength | Rationale |
|---|---|---|
| `auth-metaproxy` | strong | meta proxy authz/allowlist/cookie/header tests cover httpproxy. |
| `cluster-core` | partial | k8s_proxy_test + remotedialer proxy test. |
| `provisioning-core` | indirect | Agent/tunnel required for every downstream cluster. |


Packages: 23 · coverage: indirect-only=11, partial=9, strong=1, uncovered=2


### `provisioning-v2` — Provisioning v2 / CAPR

| Test area | Strength | Rationale |
|---|---|---|
| `provisioning-core` | strong | Node-driver/custom/import provisioning, deletion, scaling across rke2/k3s/capipnp. |
| `provisioning-environments` | strong | Airgap/proxy/IPv6/dualstack/registries variants. |
| `v2prov-provisioning` | strong | Imports pkg/capr, pkg/plan, apis and wrangler; runs real planner in k3d. |
| `v2prov-imported` | strong | CAPR RKE2 adoption, imported lifecycle. |
| `upgrade` | strong | Kubernetes upgrade drives planner. |
| `harvester` | partial | Harvester machine provisioning. |


Packages: 41 · coverage: direct=8, strong=33


### `day2-ops` — Day-2 operations

| Test area | Strength | Rationale |
|---|---|---|
| `day2-snapshots` | strong | Snapshot restore/retention/S3. |
| `day2-certs-keys` | strong | Cert & encryption key rotation. |
| `v2prov-operations` | strong | Imports operation.cattle.io types and helpers. |
| `v2prov-imported` | strong | Imported snapshot/rotation tests. |
| `rbac-resources` | partial | snapshot RBAC suite. |


Packages: 11 · coverage: direct=6, strong=5


### `drivers-kdm` — Drivers & KDM

| Test area | Strength | Rationale |
|---|---|---|
| `kdm` | strong | KDM suites validate k8s versions provisioned. |
| `provisioning-core` | partial | Node drivers exercised by node-driver provisioning; kontainer drivers (legacy RKE1) not tested. |
| `rbac-globalroles` | partial | kontainerdriver references in global_roles_test. |


Packages: 22 · coverage: partial=1, strong=11, uncovered=10


### `hosted-clusters` — Hosted clusters (AKS/EKS/GKE/ACK)

| Test area | Strength | Rationale |
|---|---|---|
| `provisioning-hosted` | strong | AKS/EKS/GKE provisioning and scaling. Alibaba ACK has no test. |


Packages: 10 · coverage: strong=10


### `catalog-charts` — Catalog v2, charts, UI plugins

| Test area | Strength | Rationale |
|---|---|---|
| `catalog-charts` | strong | Catalog v2 integration suites + chart validation suites. |
| `integrations` | partial | Chart-based integrations (Longhorn/StackState/NeuVector). |
| `fleet` | partial | Fleet charts needed by fleet tests. |


Packages: 30 · coverage: direct=4, indirect-only=1, strong=25


### `fleet` — Fleet integration

| Test area | Strength | Rationale |
|---|---|---|
| `fleet` | strong | Fleet GitRepo suites; v2prov fleet cluster tests. |
| `v2prov-provisioning` | partial | Fleet cluster creation for provisioned clusters. |


Packages: 4 · coverage: strong=4


### `platform` — Server bootstrap & platform

| Test area | Strength | Rationale |
|---|---|---|
| `release-infra` | partial | HA install / post-release only sanity-check the server. |
| `settings-features` | partial | Bootstrap data seeds settings/features. |


Packages: 20 · coverage: direct=3, partial=17


### `telemetry-scc-metrics` — Telemetry, SCC, metrics, monitoring

| Test area | Strength | Rationale |
|---|---|---|
| `release-infra` | partial | post-release Prime UI test touches SCC registration; telemetry only referenced as chart. |


Packages: 22 · coverage: indirect-only=21, partial=1


### `image-airgap` — Image lists & airgap

| Test area | Strength | Rationale |
|---|---|---|
| `provisioning-environments` | partial | Airgap provisioning consumes image lists indirectly. |


Packages: 7 · coverage: indirect-only=1, partial=6


### `packaging-build` — Packaging, build & helm chart for Rancher

| Test area | Strength | Rationale |
|---|---|---|
| `release-infra` | partial | Rancher HA install covers helm chart install path. |


Packages: 13 · coverage: indirect-only=9, uncovered=4


### `legacy` — Legacy (compose, legacy controllers)

**No e2e tests found.**


Packages: 4 · coverage: uncovered=4


### `shell-kubectl` — kubectl / shell support

| Test area | Strength | Rationale |
|---|---|---|
| `cli-shell` | strong | Shell suite. |


Packages: 1 · coverage: strong=1


### `generated-types` — API types & generated code

| Test area | Strength | Rationale |
|---|---|---|
| `v2prov-provisioning` | strong | Tests import apis types. |


Packages: 4 · coverage: direct=2, strong=2


## Packages with direct (import-level) evidence

| Source package | Importing test dirs |
|---|---|
| `pkg/api/scheme` | rancher/tests/v2/integration/catalogv2, rancher/tests/v2/integration/steveapi |
| `pkg/apis/catalog.cattle.io/v1` | rancher/tests/v2/integration/catalogv2 |
| `pkg/apis/ext.cattle.io/v1` | rancher/tests/v2/integration/steveapi, tests/validation/auth/tokens, tests/validation/auth/users |
| `pkg/apis/management.cattle.io/v3` | rancher/tests/controllers/authconfig, rancher/tests/controllers/feature, rancher/tests/controllers/globalroles, rancher/tests/controllers/oidc, rancher/tests/controllers/scim, rancher/tests/v2/integration/catalogv2, rancher/tests/v2prov/tests/custom, rancher/tests/v2prov/tests/fleet, rancher/tests/v2prov/tests/imported, tests/validation/auth/oidc, tests/validation/auth/provider/activedirectory, tests/validation/auth/provider/genericsamlkeycloak, tests/validation/auth/provider/keycloakoidc, tests/validation/auth/provider/keycloaksaml, tests/validation/auth/provider/openldap, tests/validation/auth/scim, tests/validation/auth/users, tests/validation/certificates, tests/validation/charts, tests/validation/kdm, tests/validation/projects, tests/validation/rbac/aggregatedclusterroles, tests/validation/rbac/clusterandprojectroles, tests/validation/rbac/crtb, tests/validation/rbac/globalroles, tests/validation/rbac/globalrolesv2, tests/validation/rbac/globalrolesv2/inheritednamespacedrules, tests/validation/rbac/grb |
| `pkg/apis/operation.cattle.io/v1alpha1` | rancher/tests/v2prov/tests/imported |
| `pkg/apis/provisioning.cattle.io/v1` | rancher/tests/v2prov/tests/autoscaler, rancher/tests/v2prov/tests/custom, rancher/tests/v2prov/tests/fleet, rancher/tests/v2prov/tests/machineprovisioning, rancher/tests/v2prov/tests/prebootstrap, tests/validation/charts/appco, tests/validation/encryptionkeyrotation/k3s, tests/validation/encryptionkeyrotation/rke2, tests/validation/fleet, tests/validation/fleet/provisioning, tests/validation/fleet/provisioning/airgap, tests/validation/fleet/snapshot, tests/validation/fleet/upgrade, tests/validation/observability, tests/validation/observability/rbac, tests/validation/prime/autoscaling, tests/validation/provisioning/airgap, tests/validation/provisioning/k3s, tests/validation/provisioning/rke2, tests/validation/snapshot/capipnp/k3s, tests/validation/snapshot/capipnp/rke2, tests/validation/snapshot/k3s, tests/validation/snapshot/rke2, tests/validation/upgrade/capipnp/k3s, tests/validation/upgrade/capipnp/rke2, tests/validation/upgrade/k3s, tests/validation/upgrade/rke2, tests/validation/v2prov |
| `pkg/apis/provisioning.cattle.io/v1/snapshotutil` | rancher/tests/v2prov/tests/imported |
| `pkg/apis/rke.cattle.io/v1` | rancher/tests/v2prov/tests/custom, rancher/tests/v2prov/tests/imported, rancher/tests/v2prov/tests/machineprovisioning, rancher/tests/v2prov/tests/prebootstrap, tests/validation/auth/kubeconfigs, tests/validation/provisioning/capipnp/k3s, tests/validation/provisioning/capipnp/rke2, tests/validation/provisioning/k3s, tests/validation/provisioning/proxy, tests/validation/provisioning/rke2, tests/validation/v2prov |
| `pkg/auth/providers/activedirectory` | rancher/tests/v2/integration/authconfigs |
| `pkg/auth/providers/azure` | rancher/tests/v2/integration/authconfigs |
| `pkg/auth/providers/cognito` | rancher/tests/v2/integration/authconfigs |
| `pkg/auth/providers/common` | rancher/tests/controllers/authconfig, rancher/tests/controllers/oidc |
| `pkg/auth/providers/genericoidc` | rancher/tests/v2/integration/authconfigs |
| `pkg/auth/providers/github` | rancher/tests/v2/integration/authconfigs |
| `pkg/auth/providers/githubapp` | rancher/tests/v2/integration/authconfigs |
| `pkg/auth/providers/googleoauth` | rancher/tests/v2/integration/authconfigs |
| `pkg/auth/providers/keycloakoidc` | rancher/tests/v2/integration/authconfigs |
| `pkg/auth/providers/ldap` | rancher/tests/v2/integration/authconfigs |
| `pkg/auth/providers/local` | rancher/tests/v2/integration/authconfigs |
| `pkg/auth/providers/mocks` | rancher/tests/controllers/oidc |
| `pkg/auth/providers/oidc` | rancher/tests/v2/integration/authconfigs |
| `pkg/auth/providers` | rancher/tests/controllers/oidc |
| `pkg/auth/providers/saml` | rancher/tests/v2/integration/authconfigs |
| `pkg/auth/providers/scim` | rancher/tests/controllers/scim |
| `pkg/auth/tokens` | rancher/tests/controllers/oidc |
| `pkg/buildconfig` | rancher/tests/v2/integration/catalogv2 |
| `pkg/capr` | rancher/tests/v2prov/tests/custom, rancher/tests/v2prov/tests/imported, rancher/tests/v2prov/tests/machineprovisioning, rancher/tests/v2prov/tests/prebootstrap |
| `pkg/capr/planner` | rancher/tests/v2prov/tests/imported |
| `pkg/catalogv2/oci` | rancher/tests/v2/integration/catalogv2 |
| `pkg/controllers/dashboard/helm` | rancher/tests/v2/integration/catalogv2 |
| `pkg/controllers/dashboard/plugin` | rancher/tests/v2/integration/catalogv2 |
| `pkg/controllers/dashboardapi/settings` | rancher/tests/controllers/scim |
| `pkg/controllers/management/auth` | rancher/tests/controllers/authconfig, rancher/tests/controllers/globalroles |
| `pkg/controllers/management/auth/globalroles` | rancher/tests/controllers/globalroles |
| `pkg/controllers/management/feature` | rancher/tests/controllers/feature |
| `pkg/controllers/management/oidcprovider` | rancher/tests/controllers/oidc |
| `pkg/controllers/managementuser/rbac` | rancher/tests/controllers/globalroles |
| `pkg/controllers/managementuser/snapshotbackpopulate` | rancher/tests/v2prov/tests/imported |
| `pkg/controllers/operations/certificaterotation` | rancher/tests/v2prov/tests/imported |
| `pkg/controllers/operations/encryptionkeyrotation` | rancher/tests/v2prov/tests/imported |
| `pkg/controllers/operations/etcdsnapshotrestore` | rancher/tests/v2prov/tests/imported |
| `pkg/controllers/operations/etcdsnapshotsave` | rancher/tests/v2prov/tests/imported |
| `pkg/controllers/status` | rancher/tests/controllers/globalroles |
| `pkg/ext/stores/tokens` | rancher/tests/controllers/oidc |
| `pkg/features` | rancher/tests/controllers/feature, rancher/tests/controllers/globalroles, rancher/tests/v2prov/tests/autoscaler |
| `pkg/multiclustermanager` | rancher/tests/controllers/authconfig, rancher/tests/controllers/feature, rancher/tests/controllers/globalroles |
| `pkg/namespace` | rancher/tests/controllers/scim, rancher/tests/v2/integration/catalogv2 |
| `pkg/oidc/provider` | rancher/tests/controllers/oidc |
| `pkg/plan/api/plan.cattle.io/v1alpha1` | rancher/tests/v2prov/tests/imported |
| `pkg/plan` | rancher/tests/v2prov/tests/imported, rancher/tests/v2prov/tests/machineprovisioning |
| `pkg/rbac` | rancher/tests/controllers/globalroles |
| `pkg/restoremode` | rancher/tests/v2prov/tests/imported |
| `pkg/serviceaccounttoken` | rancher/tests/pkg/serviceaccounttoken, rancher/tests/v2/integration/serviceaccount, rancher/tests/v2prov/tests/imported |
| `pkg/settings` | rancher/tests/controllers/oidc, rancher/tests/controllers/scim, tests/validation/charts |
| `pkg/types/config` | rancher/tests/controllers/authconfig, rancher/tests/controllers/globalroles |
| `pkg/wrangler` | rancher/tests/controllers/authconfig, rancher/tests/controllers/deferRegistration, rancher/tests/controllers/feature, rancher/tests/controllers/globalroles, rancher/tests/controllers/oidc, rancher/tests/controllers/scim |


## Test area → source packages


**`auth-providers`** — partial: 15 pkgs; direct: 18 pkgs; strong: 18 pkgs

- direct: `pkg/apis/management.cattle.io/v3`, `pkg/auth/providers/activedirectory`, `pkg/auth/providers/azure`, `pkg/auth/providers/cognito`, `pkg/auth/providers/common`, `pkg/auth/providers/genericoidc`, `pkg/auth/providers/github`, `pkg/auth/providers/githubapp`, `pkg/auth/providers/googleoauth`, `pkg/auth/providers/keycloakoidc`, `pkg/auth/providers/ldap`, `pkg/auth/providers/local`, `pkg/auth/providers/oidc`, `pkg/auth/providers/saml`, `pkg/controllers/management/auth`, `pkg/multiclustermanager`, `pkg/types/config`, `pkg/wrangler`

- strong: `pkg/auth`, `pkg/auth/accessor`, `pkg/auth/api`, `pkg/auth/cleanup`, `pkg/auth/context`, `pkg/auth/data`, `pkg/auth/handler`, `pkg/auth/logout`, `pkg/auth/principals`, `pkg/auth/providerrefresh`, `pkg/auth/providers`, `pkg/auth/providers/activedirectory/guid`, `pkg/auth/providers/common/ldap`, `pkg/auth/providers/local/pbkdf2`, `pkg/auth/providers/publicapi`, `pkg/auth/settings`, `pkg/auth/util`, `pkg/controllers/managementapi/samlconfig`


**`auth-kubeapi`** — partial: 28 pkgs; strong: 15 pkgs

- strong: `pkg/auth/requests`, `pkg/auth/requests/mocks`, `pkg/auth/requests/sar`, `pkg/auth/tokens`, `pkg/auth/tokens/hashers`, `pkg/auth/webhook`, `pkg/controllers/management/auth`, `pkg/controllers/managementuser/clusterauthtoken`, `pkg/controllers/managementuser/clusterauthtoken/common`, `pkg/ext/stores/kubeconfig`, `pkg/ext/stores/tokens`, `pkg/kubeconfig`, `pkg/serviceaccounttoken`, `pkg/systemtokens`, `pkg/types/config/systemtokens`


**`auth-tokens`** — direct: 3 pkgs; strong: 10 pkgs

- direct: `pkg/apis/ext.cattle.io/v1`, `pkg/apis/rke.cattle.io/v1`, `pkg/serviceaccounttoken`

- strong: `pkg/auth/tokens`, `pkg/auth/tokens/hashers`, `pkg/controllers/management/auth`, `pkg/controllers/managementuser/clusterauthtoken`, `pkg/controllers/managementuser/clusterauthtoken/common`, `pkg/ext/stores/kubeconfig`, `pkg/ext/stores/tokens`, `pkg/kubeconfig`, `pkg/systemtokens`, `pkg/types/config/systemtokens`


**`auth-scim`** — partial: 4 pkgs; direct: 6 pkgs; strong: 1 pkgs

- direct: `pkg/apis/management.cattle.io/v3`, `pkg/auth/providers/scim`, `pkg/controllers/dashboardapi/settings`, `pkg/namespace`, `pkg/settings`, `pkg/wrangler`

- strong: `pkg/auth/scimconfig`


**`auth-oidc`** — direct: 10 pkgs; strong: 4 pkgs

- direct: `pkg/apis/management.cattle.io/v3`, `pkg/auth/providers`, `pkg/auth/providers/common`, `pkg/auth/providers/mocks`, `pkg/auth/tokens`, `pkg/controllers/management/oidcprovider`, `pkg/ext/stores/tokens`, `pkg/oidc/provider`, `pkg/settings`, `pkg/wrangler`

- strong: `pkg/oidc/mocks`, `pkg/oidc/provider/error`, `pkg/oidc/provider/session`, `pkg/oidc/randomstring`


**`auth-users`** — strong: 11 pkgs; direct: 2 pkgs; partial: 25 pkgs

- direct: `pkg/apis/ext.cattle.io/v1`, `pkg/apis/management.cattle.io/v3`

- strong: `pkg/api/norman/customization/authn`, `pkg/auth/api/user`, `pkg/auth/userretention`, `pkg/controllers/management/auth`, `pkg/ext/stores`, `pkg/ext/stores/groupmembershiprefreshrequest`, `pkg/ext/stores/passwordchangerequest`, `pkg/ext/stores/selfuser`, `pkg/ext/stores/useractivity`, `pkg/user`, `pkg/user/mocks`


**`auth-metaproxy`** — partial: 6 pkgs; strong: 1 pkgs

- strong: `pkg/httpproxy`


**`rbac-globalroles`** — partial: 22 pkgs; strong: 6 pkgs; direct: 10 pkgs

- direct: `pkg/apis/management.cattle.io/v3`, `pkg/controllers/management/auth`, `pkg/controllers/management/auth/globalroles`, `pkg/controllers/managementuser/rbac`, `pkg/controllers/status`, `pkg/features`, `pkg/multiclustermanager`, `pkg/rbac`, `pkg/types/config`, `pkg/wrangler`

- strong: `pkg/api/norman/customization/globalnamespaceaccess`, `pkg/api/norman/customization/globalrole`, `pkg/api/norman/customization/globalrolebinding`, `pkg/api/norman/store/globalrole`, `pkg/api/norman/store/globalrolebindings`, `pkg/controllers/management/rbac`


**`rbac-roletemplates`** — partial: 38 pkgs; strong: 11 pkgs; direct: 1 pkgs

- direct: `pkg/apis/management.cattle.io/v3`

- strong: `pkg/api/norman/customization/roletemplate`, `pkg/api/norman/customization/roletemplatebinding`, `pkg/api/norman/store/roletemplate`, `pkg/controllers/management/auth`, `pkg/controllers/management/auth/project_cluster`, `pkg/controllers/management/auth/roletemplates`, `pkg/controllers/management/authprovisioningv2`, `pkg/controllers/managementuser/rbac`, `pkg/controllers/managementuser/rbac/roletemplates`, `pkg/impersonation`, `pkg/rbac`


**`rbac-resources`** — partial: 16 pkgs; strong: 11 pkgs

- strong: `pkg/api/norman/customization/roletemplate`, `pkg/api/norman/customization/roletemplatebinding`, `pkg/api/norman/store/roletemplate`, `pkg/controllers/management/auth`, `pkg/controllers/management/auth/project_cluster`, `pkg/controllers/management/auth/roletemplates`, `pkg/controllers/management/authprovisioningv2`, `pkg/controllers/managementuser/rbac`, `pkg/controllers/managementuser/rbac/roletemplates`, `pkg/impersonation`, `pkg/rbac`


**`projects-namespaces`** — strong: 17 pkgs; partial: 24 pkgs; direct: 1 pkgs

- direct: `pkg/apis/management.cattle.io/v3`

- strong: `pkg/api/norman/customization/namespace`, `pkg/api/norman/customization/namespacedresource`, `pkg/api/norman/customization/project`, `pkg/api/norman/store/namespace`, `pkg/api/norman/store/projectsetter`, `pkg/api/norman/store/scoped`, `pkg/api/norman/store/userscope`, `pkg/api/steve/projects`, `pkg/auth/api/secrets`, `pkg/controllers/managementagent/nslabels`, `pkg/controllers/managementagent/nsserviceaccount`, `pkg/controllers/managementuser/nsserviceaccount`, `pkg/controllers/managementuser/resourcequota`, `pkg/controllers/namespace`, `pkg/namespace`, `pkg/project`, `pkg/resourcequota`


**`steve-api`** — partial: 23 pkgs; direct: 2 pkgs; strong: 17 pkgs

- direct: `pkg/api/scheme`, `pkg/apis/ext.cattle.io/v1`

- strong: `pkg/api/steve`, `pkg/api/steve/aggregation`, `pkg/api/steve/norman`, `pkg/crds`, `pkg/crds/dashboard`, `pkg/crds/provisioningv2`, `pkg/ext`, `pkg/ext/common`, `pkg/ext/mocks`, `pkg/schemas/cluster.cattle.io/v3`, `pkg/schemas/factory`, `pkg/schemas/management.cattle.io/v3`, `pkg/schemas/management.cattle.io/v3public`, `pkg/schemas/mapper`, `pkg/schemas/project.cattle.io/v3`, `pkg/schemas/status`, `pkg/types/config`


**`workloads`** — partial: 53 pkgs


**`cluster-core`** — partial: 39 pkgs


**`settings-features`** — partial: 22 pkgs; strong: 11 pkgs; direct: 5 pkgs

- direct: `pkg/apis/management.cattle.io/v3`, `pkg/controllers/management/feature`, `pkg/features`, `pkg/multiclustermanager`, `pkg/wrangler`

- strong: `pkg/api/norman/customization/feature`, `pkg/api/norman/customization/setting`, `pkg/api/norman/store/feature`, `pkg/api/norman/store/setting`, `pkg/api/steve/settings`, `pkg/controllers/dashboardapi`, `pkg/controllers/dashboardapi/feature`, `pkg/controllers/dashboardapi/settings`, `pkg/controllers/management/settings`, `pkg/controllers/status`, `pkg/settings`


**`catalog-charts`** — direct: 10 pkgs; strong: 25 pkgs; indirect: 1 pkgs

- direct: `pkg/api/scheme`, `pkg/apis/catalog.cattle.io/v1`, `pkg/apis/management.cattle.io/v3`, `pkg/apis/provisioning.cattle.io/v1`, `pkg/buildconfig`, `pkg/catalogv2/oci`, `pkg/controllers/dashboard/helm`, `pkg/controllers/dashboard/plugin`, `pkg/namespace`, `pkg/settings`

- strong: `pkg/api/steve/catalog`, `pkg/api/steve/catalog/types`, `pkg/apis/ui.cattle.io/v1`, `pkg/catalogv2`, `pkg/catalogv2/chart`, `pkg/catalogv2/content`, `pkg/catalogv2/git`, `pkg/catalogv2/helm`, `pkg/catalogv2/helmop`, `pkg/catalogv2/http`, `pkg/catalogv2/oci/capturewindowclient`, `pkg/catalogv2/roundtripper`, `pkg/catalogv2/system`, `pkg/catalogv2/system/mocks`, `pkg/controllers/dashboard`, `pkg/controllers/dashboard/apiservice`, `pkg/controllers/dashboard/chart`, `pkg/controllers/dashboard/chart/fake`, `pkg/controllers/dashboard/privateregistry`, `pkg/controllers/dashboard/systemcharts`, `pkg/controllers/dashboard/webhookchart`, `pkg/controllers/provisioningv2/managedchart`, `pkg/helm`, `pkg/managedcharts/cspadapter`, `pkg/ui`


**`integrations`** — partial: 29 pkgs; direct: 1 pkgs

- direct: `pkg/apis/provisioning.cattle.io/v1`


**`provisioning-core`** — indirect: 47 pkgs; partial: 12 pkgs; strong: 39 pkgs; direct: 2 pkgs

- direct: `pkg/apis/provisioning.cattle.io/v1`, `pkg/apis/rke.cattle.io/v1`

- strong: `pkg/api/steve/machine`, `pkg/apis/provisioning.cattle.io/v1/snapshotutil`, `pkg/apis/rke.cattle.io/v1/plan`, `pkg/capr`, `pkg/capr/configserver`, `pkg/capr/installer`, `pkg/capr/planner`, `pkg/controllers/capr`, `pkg/controllers/capr/autoscaler`, `pkg/controllers/capr/bootstrap`, `pkg/controllers/capr/bootstraptoken`, `pkg/controllers/capr/machinenodelookup`, `pkg/controllers/capr/machineprovision`, `pkg/controllers/capr/managesystemagent`, `pkg/controllers/capr/planner`, `pkg/controllers/capr/plansecret`, `pkg/controllers/capr/rkecluster`, `pkg/controllers/capr/rkecontrolplane`, `pkg/controllers/capr/unmanaged`, `pkg/controllers/managementuser/cavalidator`, `pkg/controllers/managementuser/machinerole`, `pkg/controllers/managementuser/machineroletaint`, `pkg/controllers/managementuser/rkecontrolplanecondition`, `pkg/controllers/provisioningv2`, `pkg/controllers/provisioningv2/cluster` …


**`provisioning-environments`** — strong: 39 pkgs; direct: 2 pkgs; partial: 6 pkgs

- direct: `pkg/apis/provisioning.cattle.io/v1`, `pkg/apis/rke.cattle.io/v1`

- strong: `pkg/api/steve/machine`, `pkg/apis/provisioning.cattle.io/v1/snapshotutil`, `pkg/apis/rke.cattle.io/v1/plan`, `pkg/capr`, `pkg/capr/configserver`, `pkg/capr/installer`, `pkg/capr/planner`, `pkg/controllers/capr`, `pkg/controllers/capr/autoscaler`, `pkg/controllers/capr/bootstrap`, `pkg/controllers/capr/bootstraptoken`, `pkg/controllers/capr/machinenodelookup`, `pkg/controllers/capr/machineprovision`, `pkg/controllers/capr/managesystemagent`, `pkg/controllers/capr/planner`, `pkg/controllers/capr/plansecret`, `pkg/controllers/capr/rkecluster`, `pkg/controllers/capr/rkecontrolplane`, `pkg/controllers/capr/unmanaged`, `pkg/controllers/managementuser/cavalidator`, `pkg/controllers/managementuser/machinerole`, `pkg/controllers/managementuser/machineroletaint`, `pkg/controllers/managementuser/rkecontrolplanecondition`, `pkg/controllers/provisioningv2`, `pkg/controllers/provisioningv2/cluster` …


**`provisioning-hosted`** — strong: 10 pkgs

- strong: `pkg/api/norman/customization/aks`, `pkg/api/norman/customization/alibaba`, `pkg/api/norman/customization/gke`, `pkg/controllers/dashboard/hostedcluster`, `pkg/controllers/management/aks`, `pkg/controllers/management/alibaba`, `pkg/controllers/management/alibaba/mocks`, `pkg/controllers/management/clusterupstreamrefresher`, `pkg/controllers/management/eks`, `pkg/controllers/management/gke`


**`harvester`** — partial: 41 pkgs


**`kdm`** — strong: 11 pkgs; direct: 1 pkgs

- direct: `pkg/apis/management.cattle.io/v3`

- strong: `pkg/api/norman/customization/kontainerdriver`, `pkg/api/norman/customization/oci`, `pkg/api/norman/customization/vsphere`, `pkg/channelserver`, `pkg/controllers/capr/dynamicschema`, `pkg/controllers/capr/dynamicschema/sample`, `pkg/controllers/management/drivers`, `pkg/controllers/management/drivers/nodedriver`, `pkg/controllers/managementapi/dynamicschema`, `pkg/controllers/nodedriver`, `pkg/kontainerdrivermetadata`


**`day2-snapshots`** — strong: 9 pkgs; direct: 1 pkgs

- direct: `pkg/apis/provisioning.cattle.io/v1`

- strong: `pkg/apis/operation.cattle.io/v1alpha1`, `pkg/controllers/capr/etcdmgmt`, `pkg/controllers/capr/machinedrain`, `pkg/controllers/managementuser/snapshotbackpopulate`, `pkg/controllers/managementuser/snapshotextrametadata`, `pkg/controllers/operations`, `pkg/controllers/operations/etcdsnapshotrestore`, `pkg/controllers/operations/etcdsnapshotsave`, `pkg/operations`


**`day2-certs-keys`** — direct: 3 pkgs; strong: 7 pkgs

- direct: `pkg/apis/management.cattle.io/v3`, `pkg/apis/provisioning.cattle.io/v1`, `pkg/apis/rke.cattle.io/v1`

- strong: `pkg/apis/operation.cattle.io/v1alpha1`, `pkg/controllers/capr/etcdmgmt`, `pkg/controllers/capr/machinedrain`, `pkg/controllers/operations`, `pkg/controllers/operations/certificaterotation`, `pkg/controllers/operations/encryptionkeyrotation`, `pkg/operations`


**`upgrade`** — strong: 40 pkgs; direct: 1 pkgs; partial: 1 pkgs

- direct: `pkg/apis/provisioning.cattle.io/v1`

- strong: `pkg/api/steve/machine`, `pkg/apis/provisioning.cattle.io/v1/snapshotutil`, `pkg/apis/rke.cattle.io/v1`, `pkg/apis/rke.cattle.io/v1/plan`, `pkg/capr`, `pkg/capr/configserver`, `pkg/capr/installer`, `pkg/capr/planner`, `pkg/controllers/capr`, `pkg/controllers/capr/autoscaler`, `pkg/controllers/capr/bootstrap`, `pkg/controllers/capr/bootstraptoken`, `pkg/controllers/capr/machinenodelookup`, `pkg/controllers/capr/machineprovision`, `pkg/controllers/capr/managesystemagent`, `pkg/controllers/capr/planner`, `pkg/controllers/capr/plansecret`, `pkg/controllers/capr/rkecluster`, `pkg/controllers/capr/rkecontrolplane`, `pkg/controllers/capr/unmanaged`, `pkg/controllers/managementuser/cavalidator`, `pkg/controllers/managementuser/machinerole`, `pkg/controllers/managementuser/machineroletaint`, `pkg/controllers/managementuser/rkecontrolplanecondition`, `pkg/controllers/provisioningv2` …


**`fleet`** — partial: 29 pkgs; direct: 2 pkgs; strong: 4 pkgs

- direct: `pkg/apis/management.cattle.io/v3`, `pkg/apis/provisioning.cattle.io/v1`

- strong: `pkg/controllers/dashboard/fleetcharts`, `pkg/controllers/provisioningv2/fleetcluster`, `pkg/controllers/provisioningv2/fleetworkspace`, `pkg/fleet`


**`v2prov-provisioning`** — indirect: 36 pkgs; strong: 40 pkgs; direct: 6 pkgs; partial: 4 pkgs

- direct: `pkg/apis/management.cattle.io/v3`, `pkg/apis/provisioning.cattle.io/v1`, `pkg/apis/rke.cattle.io/v1`, `pkg/capr`, `pkg/features`, `pkg/plan`

- strong: `pkg/api/steve/machine`, `pkg/apis/cluster.cattle.io/v3`, `pkg/apis/ext.cattle.io/v1`, `pkg/apis/project.cattle.io/v3`, `pkg/apis/provisioning.cattle.io/v1/snapshotutil`, `pkg/apis/rke.cattle.io/v1/plan`, `pkg/capr/configserver`, `pkg/capr/installer`, `pkg/capr/planner`, `pkg/controllers/capr`, `pkg/controllers/capr/autoscaler`, `pkg/controllers/capr/bootstrap`, `pkg/controllers/capr/bootstraptoken`, `pkg/controllers/capr/machinenodelookup`, `pkg/controllers/capr/machineprovision`, `pkg/controllers/capr/managesystemagent`, `pkg/controllers/capr/planner`, `pkg/controllers/capr/plansecret`, `pkg/controllers/capr/rkecluster`, `pkg/controllers/capr/rkecontrolplane`, `pkg/controllers/capr/unmanaged`, `pkg/controllers/managementuser/cavalidator`, `pkg/controllers/managementuser/machinerole`, `pkg/controllers/managementuser/machineroletaint`, `pkg/controllers/managementuser/rkecontrolplanecondition` …


**`v2prov-operations`** — strong: 11 pkgs; direct: 3 pkgs

- direct: `pkg/apis/provisioning.cattle.io/v1`, `pkg/apis/rke.cattle.io/v1`, `pkg/capr`

- strong: `pkg/apis/operation.cattle.io/v1alpha1`, `pkg/controllers/capr/etcdmgmt`, `pkg/controllers/capr/machinedrain`, `pkg/controllers/managementuser/snapshotbackpopulate`, `pkg/controllers/managementuser/snapshotextrametadata`, `pkg/controllers/operations`, `pkg/controllers/operations/certificaterotation`, `pkg/controllers/operations/encryptionkeyrotation`, `pkg/controllers/operations/etcdsnapshotrestore`, `pkg/controllers/operations/etcdsnapshotsave`, `pkg/operations`


**`v2prov-imported`** — strong: 39 pkgs; direct: 15 pkgs

- direct: `pkg/apis/management.cattle.io/v3`, `pkg/apis/operation.cattle.io/v1alpha1`, `pkg/apis/provisioning.cattle.io/v1/snapshotutil`, `pkg/apis/rke.cattle.io/v1`, `pkg/capr`, `pkg/capr/planner`, `pkg/controllers/managementuser/snapshotbackpopulate`, `pkg/controllers/operations/certificaterotation`, `pkg/controllers/operations/encryptionkeyrotation`, `pkg/controllers/operations/etcdsnapshotrestore`, `pkg/controllers/operations/etcdsnapshotsave`, `pkg/plan`, `pkg/plan/api/plan.cattle.io/v1alpha1`, `pkg/restoremode`, `pkg/serviceaccounttoken`

- strong: `pkg/api/steve/machine`, `pkg/apis/provisioning.cattle.io/v1`, `pkg/apis/rke.cattle.io/v1/plan`, `pkg/capr/configserver`, `pkg/capr/installer`, `pkg/controllers/capr`, `pkg/controllers/capr/autoscaler`, `pkg/controllers/capr/bootstrap`, `pkg/controllers/capr/bootstraptoken`, `pkg/controllers/capr/etcdmgmt`, `pkg/controllers/capr/machinedrain`, `pkg/controllers/capr/machinenodelookup`, `pkg/controllers/capr/machineprovision`, `pkg/controllers/capr/managesystemagent`, `pkg/controllers/capr/planner`, `pkg/controllers/capr/plansecret`, `pkg/controllers/capr/rkecluster`, `pkg/controllers/capr/rkecontrolplane`, `pkg/controllers/capr/unmanaged`, `pkg/controllers/managementuser/cavalidator`, `pkg/controllers/managementuser/machinerole`, `pkg/controllers/managementuser/machineroletaint`, `pkg/controllers/managementuser/rkecontrolplanecondition`, `pkg/controllers/managementuser/snapshotextrametadata`, `pkg/controllers/operations` …


**`cli-shell`** — strong: 1 pkgs

- strong: `pkg/kubectl`


**`release-infra`** — indirect: 52 pkgs; partial: 4 pkgs


## Uncovered packages (no e2e test found)


**`auth-providers`** (1): `pkg/auth/providers/authconfigtest`


**`cluster-core`** (2): `pkg/controllers/management/clusterprovisioner`, `pkg/controllers/management/secretmigrator`


**`connectivity`** (2): `pkg/agent/clean/adunmigration`, `pkg/agent/clean`


**`drivers-kdm`** (10): `pkg/controllers/management/drivers/kontainerdriver`, `pkg/kontainer-engine/cluster`, `pkg/kontainer-engine/drivers/import`, `pkg/kontainer-engine/drivers/options`, `pkg/kontainer-engine/drivers/util`, `pkg/kontainer-engine/logstream`, `pkg/kontainer-engine/service`, `pkg/kontainer-engine/store`, `pkg/kontainer-engine/types`, `pkg/kontainerdriver`


**`legacy`** (4): `pkg/controllers/managementlegacy/compose/common`, `pkg/controllers/managementlegacy/compose`, `pkg/controllers/managementlegacy`, `pkg/controllers/managementuserlegacy`


**`packaging-build`** (4): `pkg/codegen/buildconfig`, `pkg/codegen/generator/cleanup`, `pkg/codegen/generator`, `pkg/codegen`


## Unclear / ambiguous mappings

Areas where the source→test link is weak, ambiguous or unverifiable from the repo alone.


### U01 — Black-box tests carry no import link to source

Most of tests/ drives Rancher through Shepherd/Steve/Norman HTTP clients. Mapping to source is by feature & API resource, not by call path. Coverage at package level is inferred.

- Source: `all`
- Candidate test areas: all


### U02 — pkg/controllers/management/auth top-level files

One package mixes tokens, users, CRTB/PRTB, AuthConfig. File-level rules split it; boundaries between user.go / user_attribute_* and user retention are approximate.

- Source: `pkg/controllers/management/auth`
- Candidate test areas: auth-users, rbac-roletemplates, auth-tokens
- Affected packages (1): `pkg/controllers/management/auth`


### U03 — Norman vs Steve API surface

pkg/api/norman stores/customizations are reachable via /v3 but most newer tests use steve /v1 or k8s API. Unclear whether tests hit the Norman code or only the equivalent Steve schema.

- Source: `pkg/api/norman/**`
- Candidate test areas: steve-api, workloads, rbac-roletemplates
- Affected packages (54): `pkg/api/norman/customization/aks`, `pkg/api/norman/customization/alibaba`, `pkg/api/norman/customization/authn`, `pkg/api/norman/customization/cluster`, `pkg/api/norman/customization/clusterregistrationtokens`, `pkg/api/norman/customization/cred`, `pkg/api/norman/customization/etcdbackup`, `pkg/api/norman/customization/feature`, `pkg/api/norman/customization/gke`, `pkg/api/norman/customization/globalnamespaceaccess`, `pkg/api/norman/customization/globalrole`, `pkg/api/norman/customization/globalrolebinding`, `pkg/api/norman/customization/kontainerdriver`, `pkg/api/norman/customization/namespace`, `pkg/api/norman/customization/namespacedresource` …


### U04 — Downstream controllers (managementagent / managementuser)

Controllers like endpoints, dnsrecord, targetworkloadservice, podresources, nodesyncer, healthsyncer run in every cluster but no test asserts their output directly.

- Source: `pkg/controllers/managementagent/**, managementuser/{nodesyncer,healthsyncer,secret,windows}`
- Candidate test areas: workloads, provisioning-core
- Affected packages (15): `pkg/controllers/managementagent`, `pkg/controllers/managementagent/dnsrecord`, `pkg/controllers/managementagent/endpoints`, `pkg/controllers/managementagent/externalservice`, `pkg/controllers/managementagent/ingress`, `pkg/controllers/managementagent/ingresshostgen`, `pkg/controllers/managementagent/nslabels`, `pkg/controllers/managementagent/nsserviceaccount`, `pkg/controllers/managementagent/podresources`, `pkg/controllers/managementagent/targetworkloadservice`, `pkg/controllers/managementagent/workload`, `pkg/controllers/managementuser/healthsyncer`, `pkg/controllers/managementuser/nodesyncer`, `pkg/controllers/managementuser/secret`, `pkg/controllers/managementuser/windows`


### U05 — Windows node support

15 test files mention windows (provisioning/os etc.) but the windows controller and pkg/agent/clean *_windows.go have no distinct assertion.

- Source: `pkg/controllers/managementuser/windows, pkg/agent/clean/*_windows.go`
- Candidate test areas: provisioning-core
- Affected packages (1): `pkg/controllers/managementuser/windows`


### U06 — Network policy

validation/networking/network_policy_test exercises k8s NetworkPolicy; unclear whether Rancher's project network isolation controller (managementuser/networkpolicy) is what is being tested.

- Source: `pkg/controllers/managementuser/networkpolicy`
- Candidate test areas: workloads
- Affected packages (1): `pkg/controllers/managementuser/networkpolicy`


### U07 — Audit logging

Only SCIM audit log is verified. Whether pkg/auth/audit writer and AuditPolicy controller have other e2e coverage is unknown.

- Source: `pkg/auth/audit, pkg/controllers/auditlog`
- Candidate test areas: auth-scim
- Affected packages (3): `pkg/auth/audit`, `pkg/controllers/auditlog/auditpolicy`, `pkg/controllers/auditlog/auditpolicy/fake`


### U08 — Telemetry & SCC

Mentioned in a chart test (telemetry) and postrelease Prime UI test (SCC); no assertions on controller behaviour.

- Source: `pkg/telemetry, pkg/scc`
- Candidate test areas: catalog-charts, release-infra
- Affected packages (19): `pkg/scc/consts`, `pkg/scc/controllers`, `pkg/scc/deployer/clusterrolebinding`, `pkg/scc/deployer`, `pkg/scc/deployer/deployment`, `pkg/scc/deployer/namespace`, `pkg/scc/deployer/params`, `pkg/scc/deployer/serviceaccount`, `pkg/scc/deployer/types`, `pkg/scc`, `pkg/scc/util/generic`, `pkg/scc/util/log`, `pkg/telemetry/consts`, `pkg/telemetry`, `pkg/telemetry/controllers` …


### U09 — Kontainer-engine / RKE1 drivers

Legacy RKE1 code (kontainer-engine, kontainerdriver, compose, clusterprovisioner) has no e2e tests in this tree; tests/validation/standalone/rke may touch RKE1 standalone only.

- Source: `pkg/kontainer-engine/**, managementlegacy`
- Candidate test areas: provisioning-core (none)
- Affected packages (14): `pkg/controllers/management/clusterprovisioner`, `pkg/controllers/managementlegacy/compose/common`, `pkg/controllers/managementlegacy/compose`, `pkg/controllers/managementlegacy`, `pkg/kontainer-engine/cluster`, `pkg/kontainer-engine/drivers/import`, `pkg/kontainer-engine/drivers/options`, `pkg/kontainer-engine/drivers/util`, `pkg/kontainer-engine/logstream`, `pkg/kontainer-engine/service`, `pkg/kontainer-engine/store`, `pkg/kontainer-engine/types`, `pkg/kontainerdriver`, `pkg/kontainerdrivermetadata`


### U10 — Alibaba ACK, vSphere, OCI customizations

Source present; no tests reference them (vSphere appears in 4 files as a provider name only).

- Source: `pkg/controllers/management/alibaba, pkg/api/norman/customization/{alibaba,vsphere,oci}`
- Candidate test areas: provisioning-hosted
- Affected packages (5): `pkg/api/norman/customization/alibaba`, `pkg/api/norman/customization/oci`, `pkg/api/norman/customization/vsphere`, `pkg/controllers/management/alibaba`, `pkg/controllers/management/alibaba/mocks`


### U11 — Imported-cluster code in pkg/cluster

imported*.go is exercised by imported suites in both trees but split between validation/provisioning/*/imported and v2prov imported with unclear divide.

- Source: `pkg/cluster/imported*.go`
- Candidate test areas: provisioning-core, v2prov-imported
- Affected packages (1): `pkg/cluster`


### U12 — Cluster registration & system agent

clusterregistrationtoken, systemagent, agentupgrade are needed by custom clusters but only checked indirectly.

- Source: `pkg/controllers/dashboard/clusterregistrationtoken, pkg/controllers/management/{systemagent,agentupgrade}`
- Candidate test areas: provisioning-core, v2prov-provisioning
- Affected packages (5): `pkg/api/norman/customization/clusterregistrationtokens`, `pkg/api/steve/clusterregistrationtoken`, `pkg/controllers/dashboard/clusterregistrationtoken`, `pkg/controllers/management/agentupgrade`, `pkg/controllers/management/systemagent`


### U13 — Duplicate coverage between validation/ and rancher/tests/v2prov

Both cover provisioning, snapshot, cert and encryption-key rotation; the former on real clouds, the latter on k3d pods. Tiering rather than distinct behaviour.

- Source: `pkg/capr, pkg/controllers/operations`
- Candidate test areas: provisioning-core, v2prov-*, day2-*
- Affected packages (6): `pkg/capr`, `pkg/controllers/operations/certificaterotation`, `pkg/controllers/operations`, `pkg/controllers/operations/encryptionkeyrotation`, `pkg/controllers/operations/etcdsnapshotrestore`, `pkg/controllers/operations/etcdsnapshotsave`


### U14 — Test dirs with schemas/defaults only

Directories like hostedprovider, deleting/defaults, elemental have config but no *_test.go (build-tag gated or helper-only).

- Source: `tests/validation/{hostedprovider,elemental}`
- Candidate test areas: provisioning-hosted, harvester


### U15 — UI, chart & release plumbing

pkg/ui, chart/, package/, scripts/ only covered by install tests and post-release UI check; behaviour is not asserted.

- Source: `pkg/ui, chart/, package/`
- Candidate test areas: release-infra
- Affected packages (4): `chart/`, `package/`, `pkg/ui`, `scripts/`


### U16 — Rancher Prime / appco charts

tests/validation/charts/appco and prime tags test Prime-only paths; corresponding source (pkg/image/appco, scc) is under-tested.

- Source: `pkg/image/appco, pkg/scc`
- Candidate test areas: catalog-charts, release-infra
- Affected packages (13): `pkg/image/appco`, `pkg/scc/consts`, `pkg/scc/controllers`, `pkg/scc/deployer/clusterrolebinding`, `pkg/scc/deployer`, `pkg/scc/deployer/deployment`, `pkg/scc/deployer/namespace`, `pkg/scc/deployer/params`, `pkg/scc/deployer/serviceaccount`, `pkg/scc/deployer/types`, `pkg/scc`, `pkg/scc/util/generic`, `pkg/scc/util/log`


### U17 — Extension API server stores

ext stores for passwordchange / selfuser / groupmembershiprefresh are touched in AD/OpenLDAP/users tests and steve_api; not each store has dedicated cases.

- Source: `pkg/ext/stores/{passwordchangerequest,selfuser,groupmembershiprefreshrequest}`
- Candidate test areas: auth-users, auth-providers, steve-api
- Affected packages (3): `pkg/ext/stores/groupmembershiprefreshrequest`, `pkg/ext/stores/passwordchangerequest`, `pkg/ext/stores/selfuser`


### U18 — Build-tag gated tests

Many tests need tags (validation, extended, sanity, recurring, pit.*, version-gated 2.x) so which run in a given CI job is not derivable from the repo alone.

- Source: `tests/validation/**`
- Candidate test areas: all
