# Test classification

361 Go test files / 1789 test functions across `tests/` (validation) and `rancher/tests/` (integration, controllers, v2prov). Full per-file detail (suites, test names, build tags) is in `tests-classification.json`.

## Test styles

| Style | Meaning | Files |
|---|---|---|
| controller-envtest | In-process controllers against envtest kube-apiserver; imports rancher/pkg directly (rancher/tests/controllers). | 8 |
| api-integration | Runs against a live Rancher + k3d, no cloud creds (rancher/tests/v2/integration). | 32 |
| v2prov-k3d | Real CAPR planner with pod-backed machines/nodes (rancher/tests/v2prov). | 34 |
| live-validation | Requires a live Rancher plus cloud/external services & a cattle config (tests/validation). | 287 |


`tests/actions`, `tests/interoperability` and `tests/scripts` are helper libraries/tooling (only `actions/charts` and `actions/uiplugins` hold tests) and are not classified as test areas.


## Areas

| Area | Name | Files | Test funcs | Style(s) |
|---|---|---|---|---|
| `auth-providers` | Auth providers (AD, OpenLDAP, SAML, OIDC IdPs) | 13 | 197 | api-integration, controller-envtest, live-validation |
| `auth-kubeapi` | Kube-API authentication (ACE, TokenReview, auth-provider) | 4 | 28 | live-validation |
| `auth-tokens` | Tokens, ext tokens, kubeconfigs, service-account tokens | 16 | 171 | api-integration, live-validation |
| `auth-scim` | SCIM provisioning | 9 | 199 | controller-envtest, live-validation |
| `auth-oidc` | Rancher as OIDC provider | 3 | 36 | controller-envtest, live-validation |
| `auth-users` | Users: lifecycle, retention, activity, principal ids | 7 | 92 | api-integration, live-validation |
| `auth-metaproxy` | Meta proxy (cluster/k8s proxy authz) | 4 | 33 | live-validation |
| `rbac-globalroles` | Global roles & bindings | 19 | 145 | api-integration, controller-envtest, live-validation |
| `rbac-roletemplates` | Cluster/project role templates & bindings | 15 | 142 | api-integration, live-validation |
| `rbac-resources` | Resource-level RBAC checks (workloads, secrets, ingress, ...) | 19 | 86 | live-validation |
| `projects-namespaces` | Projects, namespaces, quotas, project-scoped secrets | 13 | 127 | api-integration, live-validation |
| `steve-api` | Steve / schemas / VAI / public API | 9 | 43 | api-integration, live-validation |
| `workloads` | Workloads, secrets, DNS, ingress, networking | 9 | 52 | api-integration, live-validation |
| `cluster-core` | Cluster objects, nodes, storage, k8s proxy | 7 | 19 | api-integration, live-validation |
| `settings-features` | Settings, feature flags, deferred registration | 3 | 16 | api-integration, controller-envtest |
| `catalog-charts` | Catalog v2, apps & charts, UI plugins | 24 | 106 | api-integration, live-validation |
| `integrations` | Partner integrations (Longhorn, StackState, NeuVector) | 6 | 20 | live-validation |
| `provisioning-core` | Provisioning v2 (RKE2/K3s): node driver, custom, imported | 49 | 54 | live-validation |
| `provisioning-environments` | Provisioning in constrained networks (airgap/proxy/IPv6/dualstack/registries) | 29 | 29 | live-validation |
| `provisioning-hosted` | Hosted Kubernetes (AKS/EKS/GKE) | 6 | 12 | live-validation |
| `harvester` | Harvester integration | 2 | 4 | live-validation |
| `kdm` | Kontainer Driver Metadata / k8s versions | 3 | 4 | live-validation |
| `day2-snapshots` | Etcd snapshots & restore | 23 | 23 | live-validation |
| `day2-certs-keys` | Cert rotation & encryption key rotation | 15 | 29 | live-validation |
| `upgrade` | Kubernetes version upgrades | 7 | 9 | live-validation |
| `fleet` | Fleet GitOps | 8 | 20 | live-validation, v2prov-k3d |
| `v2prov-provisioning` | v2prov: provisioning on k3d pods | 8 | 23 | v2prov-k3d |
| `v2prov-operations` | v2prov: day-2 operations (custom + MP) | 10 | 10 | v2prov-k3d |
| `v2prov-imported` | v2prov: imported cluster lifecycle & day-2 | 14 | 38 | v2prov-k3d |
| `cli-shell` | CLI & shell | 3 | 12 | live-validation |
| `release-infra` | Release / install / standalone validation | 4 | 10 | live-validation |


### `auth-providers` — Auth providers (AD, OpenLDAP, SAML, OIDC IdPs)

Configure external auth providers (Active Directory, OpenLDAP, Keycloak SAML/OIDC, generic SAML), login, group/user search, hide-local-auth, last-login attributes, and AuthConfig controller behaviour.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/controllers/authconfig` | 1 | 2 | AuthConfigSuite |
| `rancher/tests/v2/integration/authconfigs` | 1 | 3 | AuthConfigTestSuite |
| `tests/validation/auth/lastlogin` | 1 | 11 | LastLoginTestSuite |
| `tests/validation/auth/provider/activedirectory` | 2 | 30 | ActiveDirectoryAuthProviderSuite, ActiveDirectoryTerraformSuite |
| `tests/validation/auth/provider/genericsamlkeycloak` | 1 | 42 | GenericSAMLKeycloakAuthProviderSuite |
| `tests/validation/auth/provider/keycloakoidc` | 2 | 37 | KeycloakOIDCAuthProviderSuite, KeycloakOIDCTerraformSuite |
| `tests/validation/auth/provider/keycloaksaml` | 2 | 36 | KeycloakSAMLAuthProviderSuite, KeycloakSAMLTerraformSuite |
| `tests/validation/auth/provider/openldap` | 3 | 36 | HideLocalAuthTestSuite, OpenLDAPAuthProviderSuite, OpenLDAPTerraformSuite |


Build-tag tiers: `cluster.any`×11, `extended`×11, `infra.any`×11, `sanity`×11, `stress`×11, `validation`×11; version-gated (excluded on: 2.10, 2.11, 2.12, 2.13, 2.14, 2.15, 2.9)


### `auth-kubeapi` — Kube-API authentication (ACE, TokenReview, auth-provider)

Authenticating directly against downstream kube-apiservers via authorized cluster endpoint, TokenReview webhook and external auth providers.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `tests/validation/auth/kubeapiauth` | 4 | 28 | KubeAPIAuthACESuite, KubeAPIAuthProviderSuite, KubeAPIAuthTokenReviewSuite |


Build-tag tiers: `cluster.any`×4, `extended`×4, `infra.any`×4, `sanity`×4, `stress`×4, `validation`×4; version-gated (excluded on: 2.10, 2.11, 2.12, 2.13, 2.8, 2.9)


### `auth-tokens` — Tokens, ext tokens, kubeconfigs, service-account tokens

v3 tokens, ext.cattle.io Token / Kubeconfig resources, TTL handling, watch-list, legacy compat, token & kubeconfig counts, service account token mitigation.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/pkg/serviceaccounttoken` | 1 | 1 | (function tests) |
| `rancher/tests/v2/integration/serviceaccount` | 1 | 2 | ServiceAccountSuite |
| `rancher/tests/v2/integration/tokens` | 1 | 5 | TokensTestSuite |
| `tests/validation/auth/kubeconfigs` | 3 | 43 | ExtKubeconfigExtTokenTestSuite, ExtKubeconfigV3TokenTestSuite, ExtKubeconfigWatchListTestSuite |
| `tests/validation/auth/tokens` | 4 | 35 | ExtTokenTestSuite, ExtTokenWatchListTestSuite, LegacyTokenManagerExtTokenCompatibilityTest, TokenTestSuite |
| `tests/validation/auth/tokens/ttl` | 4 | 81 | ExtTokenTTLTestSuite, KubeconfigTokenTTLTestSuite, TokenTTLAdditionalChecksTestSuite, V3TokenTTLTestSuite |
| `tests/validation/steve/counts` | 2 | 4 | KubeconfigCountTestSuite, TokenCountTestSuite |


Build-tag tiers: `sanity`×13, `stress`×13, `cluster.any`×11, `infra.any`×11, `validation`×11, `extended`×10, `pit.daily`×2, `pit.elemental`×2, `pit.event`×2, `pit.harvester`×2, `pit.weekly`×2; version-gated (excluded on: 2.10, 2.11, 2.12, 2.13, 2.14, 2.15, 2.16, 2.17, 2.8, 2.9)


### `auth-scim` — SCIM provisioning

SCIM v2 endpoints (users/groups), per-provider attribute mapping, audit log of SCIM calls, security checks, token expiry controller.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/controllers/scim` | 1 | 6 | TokenExpirySuite |
| `tests/validation/auth/scim` | 8 | 193 | SCIMAuditLogTestSuite, SCIMKeycloakSAMLTestSuite, SCIMKeycloakUserNameFieldTestSuite, SCIMLoginAttributesTestSuite, SCIMMultiProviderTestSui |


Build-tag tiers: `cluster.any`×8, `extended`×8, `infra.any`×8, `sanity`×8, `stress`×8, `validation`×8; version-gated (excluded on: 2.10, 2.11, 2.12, 2.13, 2.8, 2.9)


### `auth-oidc` — Rancher as OIDC provider

Rancher OIDC provider: OIDCClient CRs, authorization-code flow, discovery, tokens, no-client behaviour.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/controllers/oidc` | 1 | 2 | OIDCProviderSuite |
| `tests/validation/auth/oidc` | 2 | 34 | OIDCNoClientsTestSuite, OIDCTestSuite |


Build-tag tiers: `cluster.any`×2, `extended`×2, `infra.any`×2, `sanity`×2, `stress`×2, `validation`×2; version-gated (excluded on: 2.10, 2.11, 2.12, 2.13, 2.8, 2.9)


### `auth-users` — Users: lifecycle, retention, activity, principal ids

User CRUD (incl. public API users), principal-id immutability, user retention disable/delete, user activity, password change.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/v2/integration/users` | 1 | 5 | UserTestSuite |
| `tests/validation/auth/useractivity` | 1 | 6 | UserActivityTestSuite |
| `tests/validation/auth/userretention` | 3 | 26 | URDeleteTestSuite, URDisableTestSuite, UserRetentionSettingsTestSuite |
| `tests/validation/auth/users` | 2 | 55 | PapiUsersTestSuite, PrincipalIDsImmutabilityTestSuite |


Build-tag tiers: `cluster.any`×6, `extended`×6, `infra.any`×6, `sanity`×6, `stress`×6, `validation`×6; version-gated (excluded on: 2.10, 2.11, 2.12, 2.16, 2.8, 2.9)


### `auth-metaproxy` — Meta proxy (cluster/k8s proxy authz)

Authorization, allow-list, cookies and header forwarding of the Rancher meta proxy (/meta/proxy).

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `tests/validation/auth/metaproxy` | 4 | 33 | MetaProxyAllowListTestSuite, MetaProxyAuthorizationTestSuite, MetaProxyCookieTestSuite, MetaProxyHeaderForwardingTestSuite |


Build-tag tiers: `cluster.any`×4, `extended`×4, `infra.any`×4, `sanity`×4, `stress`×4, `validation`×4


### `rbac-globalroles` — Global roles & bindings

GlobalRole / GlobalRoleBinding (v1 + v2 inherited cluster & namespaced rules), restricted-admin & replacement, webhook validation, status fields, default roles.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/controllers/globalroles` | 3 | 8 | GlobalRoleTestSuite, IndexerTestSuite, OwnerPlaneTestSuite |
| `rancher/tests/v2/integration/rbac` | 3 | 17 | RTBTestSuite |
| `tests/validation/rbac/globalroles` | 5 | 32 | GlobalRolesTestSuite, RbacGlobalRolesTestSuite, RestrictedAdminReplacementTestSuite, RestrictedAdminTestSuite, StandardUserManageUsersTestSu |
| `tests/validation/rbac/globalrolesv2` | 3 | 31 | GlobalRolesV2TestSuite, GlobalRolesV2WebhookTestSuite, NamespacedRulesTestSuite |
| `tests/validation/rbac/globalrolesv2/inheritednamespacedrules` | 3 | 47 | InheritedNamespacedRulesEscalationTestSuite, InheritedNamespacedRulesMultipleClustersTestSuite, InheritedNamespacedRulesTestSuite |
| `tests/validation/rbac/grb` | 2 | 10 | GlobalRoleBindingStatusFieldTestSuite, GlobalRoleBindingUserPrincipalNameTestSuite |


Build-tag tiers: `cluster.any`×13, `extended`×13, `infra.any`×13, `sanity`×13, `stress`×13, `validation`×13; version-gated (excluded on: 2.10, 2.11, 2.12, 2.13, 2.14, 2.8, 2.9)


### `rbac-roletemplates` — Cluster/project role templates & bindings

RoleTemplate, CRTB, PRTB, aggregated cluster roles, cluster-scoped rules, impersonation, membership roles.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/v2/integration/rbac` | 4 | 29 | RTBTestSuite |
| `tests/validation/rbac/aggregatedclusterroles` | 5 | 78 | AggregatedClusterRolesCleanupTestSuite, AggregatedClusterRolesCrtbTestSuite, AggregatedClusterRolesPrtbTestSuite, ClusterScopedRulesLifecycl |
| `tests/validation/rbac/clusterandprojectroles` | 4 | 20 | ClusterRoleTestSuite, ManageWorkloadsRoleTestSuite, MembershipRolesTestSuite, ProjectRolesTestSuite |
| `tests/validation/rbac/crtb` | 2 | 15 | CRTBGenTestSuite, CRTBStatusFieldTestSuite |


Build-tag tiers: `cluster.any`×11, `extended`×11, `infra.any`×11, `sanity`×11, `stress`×11, `validation`×11; version-gated (excluded on: 2.10, 2.11, 2.12, 2.13, 2.14, 2.15, 2.8, 2.9)


### `rbac-resources` — Resource-level RBAC checks (workloads, secrets, ingress, ...)

Verifies which roles may CRUD workloads, secrets, configmaps, ingresses, certificates, snapshots, PSA labels, plus deprecated restricted-admin and hosted-tenant RBAC.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `tests/validation/hostedtenant/rbac` | 1 | 2 | HostedRancherTestSuite |
| `tests/validation/rbac` | 2 | 6 | RBTestSuite |
| `tests/validation/rbac/certificates` | 1 | 5 | CertificateRBACTestSuite |
| `tests/validation/rbac/configmaps` | 1 | 7 | ConfigMapRBACTestSuite |
| `tests/validation/rbac/ingress` | 1 | 5 | IngressRBACTestSuite |
| `tests/validation/rbac/psa` | 3 | 13 | PSATestSuite, ProjectUpdatePsaTestSuite |
| `tests/validation/rbac/secrets` | 2 | 12 | RbacOpaqueSecretTestSuite, RbacRegistrySecretTestSuite |
| `tests/validation/rbac/snapshotrbac` | 2 | 4 | SnapshotRBACTestSuite |
| `tests/validation/rbac/workloads` | 5 | 30 | RbacCronJobTestSuite, RbacDaemonsetTestSuite, RbacDeploymentTestSuite, RbacJobTestSuite, RbacStatefulsetTestSuite |
| `tests/validation/serviceaccounts` | 1 | 2 | SATestSuite |


Build-tag tiers: `cluster.any`×19, `extended`×19, `infra.any`×19, `stress`×19, `validation`×19, `sanity`×18; version-gated (excluded on: 2.10, 2.11, 2.8, 2.9)


### `projects-namespaces` — Projects, namespaces, quotas, project-scoped secrets

Project CRUD & RBAC, namespace move, resource quota (extended/negative/default container limits), managed-resource protection, project-scoped secrets (also cross-cluster).

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/v2/integration/projects` | 2 | 8 | ProjectUserTestSuite, ResourceQuotaSuite |
| `tests/validation/projects` | 10 | 117 | NamespaceMoveTestSuite, ProjectScopedSecretCrossClusterTestSuite, ProjectScopedSecretTestSuite, ProjectsContainerResourceLimitTestSuite, Pro |
| `tests/validation/steve/namespace_formatter` | 1 | 2 | NamespaceFormatterTestSuite |


Build-tag tiers: `cluster.any`×10, `extended`×10, `infra.any`×10, `sanity`×10, `stress`×10, `validation`×10, `pit.daily`×1, `pit.elemental`×1, `pit.event`×1, `pit.harvester`×1, `pit.weekly`×1; version-gated (excluded on: 2.10, 2.11, 2.12, 2.13, 2.14, 2.15, 2.8, 2.9)


### `steve-api` — Steve / schemas / VAI / public API

Steve API listing/filter/sort/pagination, VAI (SQL cache), watch ownership, schema change guards, CRD generation, generated fields.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/v2/integration/steveapi` | 1 | 11 | DownstreamSteveAPITestSuite, LocalSteveAPITestSuite, steveAPITestSuite |
| `tests/validation/configmaps` | 1 | 2 | ConfigMapTestSuite |
| `tests/validation/nodeannotations` | 1 | 3 | NodeAnnotationsTestSuite |
| `tests/validation/publicapi/crdgeneration` | 1 | 2 | CRDGenTestSuite |
| `tests/validation/schemas` | 1 | 15 | SchemaChangesTestSuite |
| `tests/validation/steve/vai` | 3 | 8 | ProjectScopedSecretDuplicateProjectNameTestSuite, VaiTestSuite |
| `tests/validation/steve/watch` | 1 | 2 | OwnershipWatchTestSuite |


Build-tag tiers: `stress`×7, `cluster.any`×6, `extended`×6, `infra.any`×6, `validation`×6, `sanity`×5, `pit.weekly`×4, `pit.daily`×2, `pit.elemental`×2, `pit.event`×2, `pit.harvester`×2; version-gated (excluded on: 2.10, 2.11, 2.12, 2.13, 2.8, 2.9)


### `workloads` — Workloads, secrets, DNS, ingress, networking

Deployments / pods / secrets / ingress / DNS records via Rancher APIs, workload survival across upgrade, network policy & port connectivity.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/v2/integration/workloads` | 5 | 33 | DNSTestSuite, IngressTestSuite, NamespacedSecretsTestSuite, SecretsTestSuite, WorkloadTestSuite |
| `tests/validation/networking/connectivity` | 2 | 11 | NetworkPolicyTestSuite, PortTestSuite |
| `tests/validation/upgrade` | 1 | 3 | UpgradeWorkloadTestSuite |
| `tests/validation/workloads` | 1 | 5 | WorkloadTestSuite |


Build-tag tiers: `pit.daily`×4, `pit.elemental`×4, `pit.harvester`×4, `validation`×4, `airgap`×3, `cluster.any`×3, `extended`×3, `sanity`×3, `stress`×3, `infra.any`×1


### `cluster-core` — Cluster objects, nodes, storage, k8s proxy

Cluster defaults, node counts, nodes, PV/PVC, k8s proxy, remotedialer proxy.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/v2/integration/clusters` | 6 | 18 | ClusterDefaultsTestSuite, ClusterNodeCountTestSuite, K8sProxyTestSuite, NodeTestSuite, PVCTestSuite, PVTestSuite |
| `tests/validation/remotedialerproxy` | 1 | 1 | (function tests) |


Build-tag tiers: `validation`×1


### `settings-features` — Settings, feature flags, deferred registration

Setting and Feature resources, feature flag controller, deferred registration.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/controllers/deferRegistration` | 1 | 3 | DeferredRegistrationSuite |
| `rancher/tests/controllers/feature` | 1 | 3 | FeatureTestSuite |
| `rancher/tests/v2/integration/settings` | 1 | 10 | SettingsTestSuite |


### `catalog-charts` — Catalog v2, apps & charts, UI plugins

ClusterRepo, chart install/upgrade, rancher-managed charts, system chart versions, UI plugins, monitoring/logging/istio/CIS/alerting/gatekeeper/neuvector/backup-restore charts.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/v2/integration/catalogv2` | 5 | 42 | ChartsTest, ClusterRepoTestSuite, RancherManagedChartsTest, SystemChartsVersionSuite, UIPluginTest |
| `tests/actions/charts` | 1 | 18 | (function tests) |
| `tests/actions/uiplugins` | 1 | 1 | (function tests) |
| `tests/validation/charts` | 15 | 35 | AlertingTestSuite, CisBenchmarkTestSuite, GateKeeperTestSuite, InstallationTestSuite, IstioTestSuite, LoggingTestSuite, MonitoringTestSuite, |
| `tests/validation/charts/appco` | 1 | 8 | IstioTestSuite |
| `tests/validation/charts/backup_restore` | 1 | 2 | BackupTestSuite |


Build-tag tiers: `validation`×16, `extended`×16, `sanity`×16, `stress`×15, `cluster.any`×14, `infra.any`×14, `pit.daily`×9, `pit.elemental`×9, `pit.harvester`×8, `airgap`×4, `pit.event`×2, `pit.weekly`×2; version-gated (excluded on: 2.10, 2.11, 2.12, 2.13, 2.14, 2.15, 2.8, 2.9)


### `integrations` — Partner integrations (Longhorn, StackState, NeuVector)

Longhorn chart install, StackState observability, NeuVector hardened.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `tests/validation/longhorn` | 1 | 5 | LonghornTestSuite |
| `tests/validation/longhorn/chartinstall` | 1 | 3 | LonghornChartTestSuite |
| `tests/validation/neuvector` | 1 | 2 | NeuVectorHardenedTestSuite |
| `tests/validation/observability` | 2 | 7 | StackStateServerTestSuite, StackStateTestSuite |
| `tests/validation/observability/rbac` | 1 | 3 | StackStateRBACTestSuite |


Build-tag tiers: `validation`×6, `pit.daily`×3, `pit.harvester`×3, `extended`×3, `infra.any`×3, `sanity`×3, `stress`×3, `airgap`×2, `pit.elemental`×2, `cluster.any`×2, `pit.event`×2, `pit.weekly`×1


### `provisioning-core` — Provisioning v2 (RKE2/K3s): node driver, custom, imported

Cluster provisioning matrix (node driver / custom / import / ACE / CNI / hardened / PSACT / data dirs / template), cluster & machine deletion, node scaling, autoscaling, CAPI-based (capipnp) provisioning.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `tests/validation/deleting/capipnp/k3s` | 3 | 3 | (function tests) |
| `tests/validation/deleting/capipnp/rke2` | 3 | 3 | (function tests) |
| `tests/validation/deleting/k3s` | 3 | 3 | (function tests) |
| `tests/validation/deleting/rke2` | 3 | 3 | (function tests) |
| `tests/validation/nodescaling/capipnp/k3s` | 1 | 1 | (function tests) |
| `tests/validation/nodescaling/capipnp/rke2` | 1 | 1 | (function tests) |
| `tests/validation/nodescaling/k3s` | 1 | 1 | (function tests) |
| `tests/validation/nodescaling/rke2` | 1 | 1 | (function tests) |
| `tests/validation/prime/autoscaling` | 2 | 4 | (function tests) |
| `tests/validation/provisioning/capipnp/k3s` | 3 | 3 | (function tests) |
| `tests/validation/provisioning/capipnp/rke2` | 3 | 3 | (function tests) |
| `tests/validation/provisioning/k3s` | 9 | 9 | (function tests) |
| `tests/validation/provisioning/os` | 4 | 4 | (function tests) |
| `tests/validation/provisioning/rke2` | 12 | 15 | (function tests) |


Build-tag tiers: `validation`×45, `recurring`×22, `capi`×14, `sanity`×14, `extended`×8, `infra.any`×8, `stress`×8, `dualstack`×6, `ipv6`×6, `os`×5, `proxy`×4, `cluster.any`×2, `prime`×2, `mixed`×2, `template`×2, `pit.elemental`×1, `pit.weekly`×1


### `provisioning-environments` — Provisioning in constrained networks (airgap/proxy/IPv6/dualstack/registries)

Same provisioning flows under airgap, HTTP proxy, IPv6, dual-stack and private registry configuration.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `tests/validation/provisioning/airgap` | 5 | 5 | (function tests) |
| `tests/validation/provisioning/dualstack` | 6 | 6 | (function tests) |
| `tests/validation/provisioning/ipv6` | 6 | 6 | (function tests) |
| `tests/validation/provisioning/proxy` | 6 | 6 | (function tests) |
| `tests/validation/provisioning/registries` | 6 | 6 | (function tests) |


Build-tag tiers: `recurring`×29, `validation`×29, `dualstack`×6, `ipv6`×6, `proxy`×6, `registries`×6, `airgap`×5


### `provisioning-hosted` — Hosted Kubernetes (AKS/EKS/GKE)

Hosted provider cluster provisioning and node scaling.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `tests/validation/nodescaling/hosted` | 3 | 9 | AKSNodeScalingTestSuite, EKSNodeScalingTestSuite, GKENodeScalingTestSuite |
| `tests/validation/provisioning/hosted` | 3 | 3 | (function tests) |


Build-tag tiers: `validation`×6, `cluster.any`×3, `extended`×3, `infra.any`×3, `sanity`×3, `stress`×3


### `harvester` — Harvester integration

Importing Harvester and provisioning with the Harvester cloud provider.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `tests/validation/harvester` | 1 | 2 | HarvesterTestSuite |
| `tests/validation/harvester/provisioning` | 1 | 2 | HarvesterProvisioningTestSuite |


Build-tag tiers: `validation`×2, `pit.harvester`×1, `recurring`×1


### `kdm` — Kontainer Driver Metadata / k8s versions

Validate KDM-provided Kubernetes versions provision successfully.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `tests/validation/kdm` | 1 | 2 | KDMTestSuite |
| `tests/validation/kdm/k3s` | 1 | 1 | (function tests) |
| `tests/validation/kdm/rke2` | 1 | 1 | (function tests) |


Build-tag tiers: `pit.daily`×1, `pit.event`×1, `pit.weekly`×1, `validation`×1


### `day2-snapshots` — Etcd snapshots & restore

Snapshot create/restore (etcd, k8s version, upgrade strategy, S3), retention, imported clusters.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `tests/validation/snapshot/capipnp/k3s` | 1 | 1 | (function tests) |
| `tests/validation/snapshot/capipnp/rke2` | 1 | 1 | (function tests) |
| `tests/validation/snapshot/k3s` | 10 | 10 | (function tests) |
| `tests/validation/snapshot/rke2` | 11 | 11 | (function tests) |


Build-tag tiers: `validation`×23, `pit.elemental`×11, `pit.weekly`×11, `recurring`×11, `pit.daily`×8, `pit.event`×8, `pit.harvester`×8, `imported`×8, `cluster.any`×8, `extended`×8, `infra.any`×8, `sanity`×8, `stress`×8, `dualstack`×6, `ipv6`×6, `proxy`×6, `capi`×2


### `day2-certs-keys` — Cert rotation & encryption key rotation

Certificate rotation and secrets-encryption key rotation on provisioned and imported clusters.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `tests/validation/certificates` | 1 | 13 | CertificateTestSuite |
| `tests/validation/certificates/capipnp/k3s` | 1 | 1 | (function tests) |
| `tests/validation/certificates/capipnp/rke2` | 1 | 1 | (function tests) |
| `tests/validation/certificates/k3s` | 2 | 2 | (function tests) |
| `tests/validation/certificates/rke2` | 3 | 3 | (function tests) |
| `tests/validation/encryptionkeyrotation/capipnp/k3s` | 1 | 1 | (function tests) |
| `tests/validation/encryptionkeyrotation/capipnp/rke2` | 1 | 1 | (function tests) |
| `tests/validation/encryptionkeyrotation/k3s` | 2 | 2 | (function tests) |
| `tests/validation/encryptionkeyrotation/rke2` | 2 | 2 | (function tests) |
| `tests/validation/v2prov` | 1 | 3 | V2ProvEncryptionKeyRotationTestSuite |


Build-tag tiers: `validation`×15, `cluster.any`×5, `extended`×5, `infra.any`×5, `sanity`×5, `stress`×5, `capi`×4, `imported`×4, `dualstack`×4, `ipv6`×4, `proxy`×4, `recurring`×4, `pit.weekly`×2, `pit.elemental`×1


### `upgrade` — Kubernetes version upgrades

Upgrade downstream k8s versions, cloud-provider migration, local cluster upgrade.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `tests/validation/upgrade/capipnp/k3s` | 1 | 1 | (function tests) |
| `tests/validation/upgrade/capipnp/rke2` | 1 | 1 | (function tests) |
| `tests/validation/upgrade/k3s` | 1 | 1 | (function tests) |
| `tests/validation/upgrade/local` | 1 | 2 | UpgradeKubernetesTestSuite |
| `tests/validation/upgrade/rke2` | 3 | 4 | MigrateCloudProviderSuite |


Build-tag tiers: `validation`×7, `recurring`×3, `capi`×2, `dualstack`×2, `ipv6`×2, `proxy`×2, `pit.weekly`×1


### `fleet` — Fleet GitOps

Fleet GitRepo deployment, fleet + provisioning/snapshot/upgrade/airgap, fleet cluster bootstrap.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/v2prov/tests/fleet` | 2 | 2 | (function tests) |
| `tests/validation/fleet` | 1 | 4 | FleetPublicRepoTestSuite |
| `tests/validation/fleet/airgap` | 1 | 2 | FleetAirgapTestSuite |
| `tests/validation/fleet/provisioning` | 1 | 3 | FleetWithProvisioningTestSuite |
| `tests/validation/fleet/provisioning/airgap` | 1 | 2 | AirGapRKE2CustomClusterTestSuite |
| `tests/validation/fleet/snapshot` | 1 | 3 | FleetWithSnapshotTestSuite |
| `tests/validation/fleet/upgrade` | 1 | 4 | UpgradeTestSuite |


Build-tag tiers: `validation`×6, `airgap`×4, `pit.daily`×2, `pit.elemental`×2, `pit.harvester`×2, `sanity`×2, `cluster.any`×1, `extended`×1, `infra.any`×1, `stress`×1


### `v2prov-provisioning` — v2prov: provisioning on k3d pods

Integration-level RKE2/K3s provisioning (custom + machine-provision with pod-backed machines), autoscaler, prebootstrap.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/v2prov/tests/autoscaler` | 2 | 3 | (function tests) |
| `rancher/tests/v2prov/tests/custom` | 2 | 5 | (function tests) |
| `rancher/tests/v2prov/tests/general` | 1 | 3 | (function tests) |
| `rancher/tests/v2prov/tests/machineprovisioning` | 2 | 11 | (function tests) |
| `rancher/tests/v2prov/tests/prebootstrap` | 1 | 1 | (function tests) |


### `v2prov-operations` — v2prov: day-2 operations (custom + MP)

Cert rotation, encryption key rotation, etcd snapshot in-place / new-node restore on custom and machine-provisioned clusters.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/v2prov/tests/custom` | 5 | 5 | (function tests) |
| `rancher/tests/v2prov/tests/machineprovisioning` | 5 | 5 | (function tests) |


### `v2prov-imported` — v2prov: imported cluster lifecycle & day-2

Imported RKE2/K3s clusters, CAPR RKE2 adoption, restore modes, cert/encryption rotation, snapshot save/restore variants, join SANs.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `rancher/tests/v2prov/tests/imported` | 14 | 38 | (function tests) |


### `cli-shell` — CLI & shell

Rancher CLI and in-UI kubectl shell.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `tests/validation/cli` | 2 | 10 | CLAITestSuite, CLITestSuite |
| `tests/validation/shell` | 1 | 2 | ShellTestSuite |


Build-tag tiers: `validation`×3, `cluster.any`×2, `extended`×2, `infra.any`×2, `sanity`×2, `stress`×2; version-gated (excluded on: 2.10, 2.11, 2.12, 2.13, 2.14, 2.9)


### `release-infra` — Release / install / standalone validation

Rancher HA install, post-release Prime UI checks, standalone RKE/corral validations.

| Directory | Files | Tests | Suites |
|---|---|---|---|
| `tests/validation/pipeline/rancherha/install` | 1 | 2 | RancherHAInstallTestSuite |
| `tests/validation/postrelease` | 1 | 4 | (function tests) |
| `tests/validation/standalone` | 1 | 2 | CorralStandaloneTestSuite |
| `tests/validation/standalone/rke` | 1 | 2 | RKEValidationsTestSuite |


Build-tag tiers: `validation`×2, `prime`×1
