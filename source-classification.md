# Source classification (`rancher/`)

1118 source files in 433 packages/dirs (excluding unit tests, generated code and the `tests/` trees). Domains are assigned by ordered path rules (`scripts/model.py` → `RULES`); per-file domain is in `source-classification.json`. Existing in-package unit tests are shown for context only; they are not e2e coverage.

| Domain | Name | Pkgs | Files | Go LOC | Coverage status (pkgs) |
|---|---|---|---|---|---|
| `auth-providers` | Auth providers & login | 39 | 94 | 21814 | direct:15, partial:2, strong:21, uncovered:1 |
| `auth-tokens` | Tokens & kubeconfigs | 10 | 33 | 8531 | direct:3, strong:7 |
| `auth-scim` | SCIM | 2 | 19 | 4052 | direct:1, strong:1 |
| `auth-oidc` | Rancher OIDC provider | 6 | 15 | 2372 | direct:2, strong:4 |
| `auth-users` | Users, retention, activity | 11 | 19 | 2728 | partial:1, strong:10 |
| `auth-audit` | Audit logging | 4 | 15 | 2268 | partial:4 |
| `rbac-globalroles` | Global roles & bindings | 7 | 14 | 3199 | direct:1, strong:6 |
| `rbac-roletemplates` | Role templates, CRTB/PRTB, impersonation | 11 | 61 | 15229 | direct:3, strong:8 |
| `projects-namespaces` | Projects, namespaces, quotas | 18 | 34 | 4160 | direct:1, partial:1, strong:16 |
| `steve-api` | Steve / API server layer | 21 | 52 | 9935 | direct:2, partial:3, strong:16 |
| `norman-api` | Norman (v3) API customizations & stores | 21 | 28 | 3055 | partial:21 |
| `workload-agents` | Downstream workload/network controllers | 15 | 35 | 7350 | partial:15 |
| `settings-features` | Settings & features | 13 | 16 | 2614 | direct:5, strong:8 |
| `cluster-core` | Cluster management core | 43 | 83 | 16870 | partial:41, uncovered:2 |
| `connectivity` | Agent, tunnel & proxies | 23 | 49 | 8238 | indirect-only:11, partial:9, strong:1, uncovered:2 |
| `provisioning-v2` | Provisioning v2 / CAPR | 41 | 104 | 27038 | direct:8, strong:33 |
| `day2-ops` | Day-2 operations | 11 | 29 | 11872 | direct:6, strong:5 |
| `drivers-kdm` | Drivers & KDM | 22 | 38 | 8417 | partial:1, strong:11, uncovered:10 |
| `hosted-clusters` | Hosted clusters (AKS/EKS/GKE/ACK) | 10 | 19 | 6275 | strong:10 |
| `catalog-charts` | Catalog v2, charts, UI plugins | 30 | 77 | 16302 | direct:4, indirect-only:1, strong:25 |
| `fleet` | Fleet integration | 4 | 5 | 916 | strong:4 |
| `platform` | Server bootstrap & platform | 20 | 52 | 9453 | direct:3, partial:17 |
| `telemetry-scc-metrics` | Telemetry, SCC, metrics, monitoring | 22 | 31 | 3041 | indirect-only:21, partial:1 |
| `image-airgap` | Image lists & airgap | 7 | 21 | 3625 | indirect-only:1, partial:6 |
| `packaging-build` | Packaging, build & helm chart for Rancher | 13 | 135 | 1842 | indirect-only:9, uncovered:4 |
| `legacy` | Legacy (compose, legacy controllers) | 4 | 5 | 490 | uncovered:4 |
| `shell-kubectl` | kubectl / shell support | 1 | 1 | 198 | strong:1 |
| `generated-types` | API types & generated code | 4 | 34 | 4671 | direct:2, strong:2 |


### `auth-providers` — Auth providers & login

Provider implementations (AD/LDAP/SAML/OIDC/GitHub/Google/Azure/Cognito/local), login/logout, principals, provider refresh, AuthConfig.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/api/steve/github` | 1 | 76 | 0 |
| `pkg/auth/accessor` | 1 | 59 | 0 |
| `pkg/auth/api` | 1 | 81 | 0 |
| `pkg/auth/cleanup` | 2 | 461 | 2 |
| `pkg/auth/context` | 1 | 34 | 0 |
| `pkg/auth/data` | 1 | 150 | 1 |
| `pkg/auth/handler` | 1 | 151 | 1 |
| `pkg/auth/logout` | 1 | 98 | 1 |
| `pkg/auth/principals` | 2 | 172 | 0 |
| `pkg/auth/providerrefresh` | 2 | 702 | 1 |
| `pkg/auth/providers/activedirectory` | 3 | 1174 | 7 |
| `pkg/auth/providers/activedirectory/guid` | 1 | 130 | 1 |
| `pkg/auth/providers/authconfigtest` | 1 | 469 | 0 |
| `pkg/auth/providers/azure` | 2 | 778 | 5 |
| `pkg/auth/providers/azure/clients` | 4 | 710 | 3 |
| `pkg/auth/providers/cognito` | 1 | 136 | 2 |
| `pkg/auth/providers/common` | 13 | 1873 | 11 |
| `pkg/auth/providers/common/ldap` | 2 | 536 | 1 |
| `pkg/auth/providers/genericoidc` | 1 | 178 | 2 |
| `pkg/auth/providers/github` | 3 | 1025 | 6 |
| `pkg/auth/providers/githubapp` | 5 | 1456 | 8 |
| `pkg/auth/providers/googleoauth` | 5 | 1033 | 4 |
| `pkg/auth/providers/keycloakoidc` | 2 | 533 | 3 |
| `pkg/auth/providers/ldap` | 3 | 1419 | 6 |
| `pkg/auth/providers/local` | 1 | 484 | 2 |
| `pkg/auth/providers/local/pbkdf2` | 1 | 329 | 1 |
| `pkg/auth/providers/mocks` | 3 | 400 | 0 |
| `pkg/auth/providers/oidc` | 3 | 1521 | 7 |
| `pkg/auth/providers` | 2 | 568 | 1 |
| `pkg/auth/providers/publicapi` | 3 | 883 | 3 |
| `pkg/auth/providers/saml` | 7 | 2073 | 8 |
| `pkg/auth/requests` | 6 | 1137 | 6 |
| `pkg/auth/requests/mocks` | 2 | 188 | 0 |
| `pkg/auth/requests/sar` | 2 | 231 | 2 |
| `pkg/auth` | 1 | 231 | 1 |
| `pkg/auth/settings` | 1 | 30 | 0 |
| `pkg/auth/util` | 1 | 131 | 1 |
| `pkg/auth/webhook` | 1 | 82 | 0 |
| `pkg/controllers/managementapi/samlconfig` | 1 | 92 | 1 |


### `auth-tokens` — Tokens & kubeconfigs

v3 tokens, ext.cattle.io Token/Kubeconfig stores, system tokens, service-account tokens, ClusterAuthToken (ACE).

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/auth/tokens` | 5 | 1373 | 5 |
| `pkg/auth/tokens/hashers` | 4 | 300 | 4 |
| `pkg/controllers/managementuser/clusterauthtoken` | 8 | 1243 | 5 |
| `pkg/controllers/managementuser/clusterauthtoken/common` | 3 | 184 | 2 |
| `pkg/ext/stores/kubeconfig` | 2 | 2095 | 1 |
| `pkg/ext/stores/tokens` | 4 | 2287 | 2 |
| `pkg/kubeconfig` | 2 | 342 | 1 |
| `pkg/serviceaccounttoken` | 3 | 585 | 3 |
| `pkg/systemtokens` | 1 | 116 | 0 |
| `pkg/types/config/systemtokens` | 1 | 6 | 0 |


### `auth-scim` — SCIM

SCIM server & configuration.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/auth/providers/scim` | 17 | 3814 | 13 |
| `pkg/auth/scimconfig` | 2 | 238 | 2 |


### `auth-oidc` — Rancher OIDC provider

OIDC provider endpoints and controller.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/controllers/management/oidcprovider` | 1 | 284 | 1 |
| `pkg/oidc/mocks` | 4 | 281 | 0 |
| `pkg/oidc/provider` | 7 | 1503 | 7 |
| `pkg/oidc/provider/error` | 1 | 78 | 1 |
| `pkg/oidc/provider/session` | 1 | 179 | 1 |
| `pkg/oidc/randomstring` | 1 | 47 | 1 |


### `auth-users` — Users, retention, activity

User lifecycle controllers, user retention, user activity, password change, self-user, group membership refresh.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/api/norman/customization/authn` | 1 | 77 | 0 |
| `pkg/api/steve/userpreferences` | 2 | 205 | 0 |
| `pkg/auth/api/user` | 2 | 479 | 2 |
| `pkg/auth/userretention` | 3 | 544 | 3 |
| `pkg/ext/stores/groupmembershiprefreshrequest` | 1 | 163 | 1 |
| `pkg/ext/stores` | 1 | 103 | 0 |
| `pkg/ext/stores/passwordchangerequest` | 1 | 294 | 1 |
| `pkg/ext/stores/selfuser` | 1 | 102 | 1 |
| `pkg/ext/stores/useractivity` | 3 | 399 | 1 |
| `pkg/user` | 2 | 130 | 0 |
| `pkg/user/mocks` | 2 | 232 | 0 |


### `auth-audit` — Audit logging

Audit log writers and AuditPolicy controller.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/apis/auditlog.cattle.io/v1` | 2 | 192 | 0 |
| `pkg/auth/audit` | 11 | 1816 | 12 |
| `pkg/controllers/auditlog/auditpolicy` | 1 | 121 | 1 |
| `pkg/controllers/auditlog/auditpolicy/fake` | 1 | 139 | 0 |


### `rbac-globalroles` — Global roles & bindings

GlobalRole/GlobalRoleBinding controllers and inherited roles.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/api/norman/customization/globalnamespaceaccess` | 1 | 470 | 0 |
| `pkg/api/norman/customization/globalrole` | 2 | 51 | 0 |
| `pkg/api/norman/customization/globalrolebinding` | 1 | 23 | 0 |
| `pkg/api/norman/store/globalrole` | 1 | 32 | 0 |
| `pkg/api/norman/store/globalrolebindings` | 1 | 63 | 0 |
| `pkg/controllers/management/auth/globalroles` | 7 | 2271 | 6 |
| `pkg/controllers/management/rbac` | 1 | 289 | 0 |


### `rbac-roletemplates` — Role templates, CRTB/PRTB, impersonation

RoleTemplate, CRTB/PRTB handlers (management + downstream), aggregated roles, impersonation.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/api/norman/customization/roletemplate` | 1 | 71 | 1 |
| `pkg/api/norman/customization/roletemplatebinding` | 1 | 90 | 0 |
| `pkg/api/norman/store/roletemplate` | 1 | 53 | 1 |
| `pkg/controllers/management/auth` | 17 | 3829 | 13 |
| `pkg/controllers/management/auth/project_cluster` | 3 | 930 | 4 |
| `pkg/controllers/management/auth/roletemplates` | 5 | 2159 | 6 |
| `pkg/controllers/management/authprovisioningv2` | 7 | 1324 | 3 |
| `pkg/controllers/managementuser/rbac` | 15 | 4033 | 14 |
| `pkg/controllers/managementuser/rbac/roletemplates` | 5 | 1139 | 5 |
| `pkg/impersonation` | 1 | 508 | 1 |
| `pkg/rbac` | 5 | 1093 | 2 |


### `projects-namespaces` — Projects, namespaces, quotas

Project lifecycle, namespace handling, resource quota.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/api/norman/customization/namespace` | 2 | 255 | 0 |
| `pkg/api/norman/customization/namespacedresource` | 1 | 39 | 0 |
| `pkg/api/norman/customization/project` | 2 | 458 | 1 |
| `pkg/api/norman/store/namespace` | 1 | 195 | 0 |
| `pkg/api/norman/store/projectsetter` | 1 | 183 | 1 |
| `pkg/api/norman/store/scoped` | 1 | 60 | 1 |
| `pkg/api/norman/store/userscope` | 1 | 131 | 0 |
| `pkg/api/steve/projects` | 3 | 241 | 1 |
| `pkg/auth/api/secrets` | 3 | 211 | 2 |
| `pkg/controllers/managementagent/nslabels` | 1 | 115 | 0 |
| `pkg/controllers/managementagent/nsserviceaccount` | 1 | 70 | 0 |
| `pkg/controllers/managementuser/nsserviceaccount` | 1 | 97 | 0 |
| `pkg/controllers/managementuser/resourcequota` | 6 | 1338 | 4 |
| `pkg/controllers/namespace` | 1 | 64 | 1 |
| `pkg/namespace/clients` | 4 | 154 | 0 |
| `pkg/namespace` | 3 | 359 | 2 |
| `pkg/project` | 1 | 36 | 0 |
| `pkg/resourcequota` | 1 | 154 | 1 |


### `steve-api` — Steve / API server layer

Steve aggregation, schemas, ext API server, CRD registration, type definitions.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/api/scheme` | 1 | 113 | 0 |
| `pkg/api/steve` | 2 | 134 | 0 |
| `pkg/api/steve/aggregation` | 2 | 265 | 0 |
| `pkg/api/steve/norman` | 1 | 131 | 0 |
| `pkg/cert` | 1 | 130 | 0 |
| `pkg/crds` | 2 | 480 | 1 |
| `pkg/crds/dashboard` | 1 | 267 | 1 |
| `pkg/crds/provisioningv2` | 1 | 135 | 0 |
| `pkg/ext` | 4 | 3511 | 1 |
| `pkg/ext/common` | 1 | 107 | 0 |
| `pkg/ext/mocks` | 2 | 72 | 0 |
| `pkg/ref` | 1 | 38 | 0 |
| `pkg/resourcelink` | 1 | 14 | 0 |
| `pkg/schemas/cluster.cattle.io/v3` | 2 | 206 | 0 |
| `pkg/schemas/factory` | 1 | 32 | 0 |
| `pkg/schemas/management.cattle.io/v3` | 2 | 689 | 0 |
| `pkg/schemas/management.cattle.io/v3public` | 1 | 257 | 0 |
| `pkg/schemas/mapper` | 19 | 1362 | 2 |
| `pkg/schemas/project.cattle.io/v3` | 4 | 1292 | 0 |
| `pkg/schemas/status` | 1 | 23 | 0 |
| `pkg/types/config` | 2 | 677 | 2 |


### `norman-api` — Norman (v3) API customizations & stores

Legacy v3 API validators/stores per resource.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/api/norman/customization/persistentvolumeclaim` | 1 | 47 | 0 |
| `pkg/api/norman/customization/secret` | 1 | 64 | 0 |
| `pkg/api/norman/customization/workload` | 2 | 357 | 0 |
| `pkg/api/norman/customization/yaml` | 2 | 83 | 0 |
| `pkg/api/norman` | 1 | 20 | 0 |
| `pkg/api/norman/server/managementstored` | 1 | 382 | 0 |
| `pkg/api/norman/server` | 1 | 48 | 0 |
| `pkg/api/norman/server/userstored` | 2 | 209 | 0 |
| `pkg/api/norman/store/apiservice` | 1 | 64 | 1 |
| `pkg/api/norman/store/cert` | 1 | 66 | 0 |
| `pkg/api/norman/store/crd` | 1 | 19 | 0 |
| `pkg/api/norman/store/hpa` | 1 | 60 | 0 |
| `pkg/api/norman/store/ingress` | 1 | 344 | 0 |
| `pkg/api/norman/store/nocondition` | 1 | 25 | 0 |
| `pkg/api/norman/store/noopwatching` | 1 | 17 | 0 |
| `pkg/api/norman/store/pod` | 2 | 209 | 0 |
| `pkg/api/norman/store/preference` | 1 | 40 | 0 |
| `pkg/api/norman/store/secret` | 1 | 75 | 0 |
| `pkg/api/norman/store/service` | 1 | 109 | 0 |
| `pkg/api/norman/store/storageclass` | 1 | 50 | 1 |
| `pkg/api/norman/store/workload` | 4 | 767 | 1 |


### `workload-agents` — Downstream workload/network controllers

managementagent + managementuser controllers for workloads, endpoints, ingress, DNS, network policy, secrets, windows nodes.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/controllers/managementagent` | 1 | 32 | 0 |
| `pkg/controllers/managementagent/dnsrecord` | 1 | 278 | 0 |
| `pkg/controllers/managementagent/endpoints` | 5 | 799 | 0 |
| `pkg/controllers/managementagent/externalservice` | 1 | 137 | 0 |
| `pkg/controllers/managementagent/ingress` | 2 | 315 | 0 |
| `pkg/controllers/managementagent/ingresshostgen` | 1 | 86 | 1 |
| `pkg/controllers/managementagent/podresources` | 1 | 146 | 0 |
| `pkg/controllers/managementagent/targetworkloadservice` | 1 | 319 | 0 |
| `pkg/controllers/managementagent/workload` | 2 | 1137 | 0 |
| `pkg/controllers/managementuser/healthsyncer` | 1 | 224 | 2 |
| `pkg/controllers/managementuser/networkpolicy` | 11 | 1411 | 1 |
| `pkg/controllers/managementuser/nodesyncer` | 3 | 1207 | 2 |
| `pkg/controllers/managementuser/secret` | 2 | 761 | 3 |
| `pkg/controllers/managementuser/windows` | 2 | 77 | 1 |
| `pkg/ingresswrapper` | 1 | 421 | 1 |


### `settings-features` — Settings & features

Setting/Feature definitions and controllers.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/api/norman/customization/feature` | 1 | 79 | 1 |
| `pkg/api/norman/customization/setting` | 1 | 77 | 0 |
| `pkg/api/norman/store/feature` | 1 | 20 | 0 |
| `pkg/api/norman/store/setting` | 1 | 107 | 0 |
| `pkg/api/steve/settings` | 1 | 20 | 0 |
| `pkg/controllers/dashboardapi` | 1 | 17 | 0 |
| `pkg/controllers/dashboardapi/feature` | 1 | 70 | 1 |
| `pkg/controllers/dashboardapi/settings` | 1 | 222 | 1 |
| `pkg/controllers/management/feature` | 1 | 223 | 0 |
| `pkg/controllers/management/settings` | 1 | 52 | 0 |
| `pkg/controllers/status` | 1 | 91 | 1 |
| `pkg/features` | 2 | 685 | 1 |
| `pkg/settings` | 3 | 951 | 1 |


### `cluster-core` — Cluster management core

Cluster object lifecycle, cluster manager, user-controllers, stats/status, node objects, cloud credentials, system agent.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/api/norman/customization/cluster` | 6 | 1515 | 3 |
| `pkg/api/norman/customization/clusterregistrationtokens` | 1 | 150 | 1 |
| `pkg/api/norman/customization/cred` | 1 | 194 | 1 |
| `pkg/api/norman/customization/etcdbackup` | 1 | 21 | 0 |
| `pkg/api/norman/customization/node` | 2 | 415 | 0 |
| `pkg/api/norman/store/cluster` | 2 | 414 | 0 |
| `pkg/api/norman/store/node` | 1 | 200 | 0 |
| `pkg/api/steve/clusterregistrationtoken` | 1 | 80 | 0 |
| `pkg/api/steve/clusters` | 5 | 679 | 1 |
| `pkg/api/steve/disallow` | 1 | 66 | 0 |
| `pkg/api/steve/health` | 1 | 18 | 0 |
| `pkg/api/steve/navlinks` | 2 | 98 | 0 |
| `pkg/api/steve/supportconfigs` | 1 | 268 | 1 |
| `pkg/cluster` | 8 | 1185 | 7 |
| `pkg/clustermanager` | 3 | 947 | 9 |
| `pkg/clusterprovisioninglogger` | 1 | 141 | 0 |
| `pkg/controllers/dashboard/clusterregistrationtoken` | 4 | 923 | 4 |
| `pkg/controllers/dashboard/kubernetesprovider` | 1 | 97 | 0 |
| `pkg/controllers/dashboard/mcmagent` | 1 | 17 | 0 |
| `pkg/controllers/dashboard/scaleavailable` | 1 | 103 | 0 |
| `pkg/controllers/management/agentupgrade` | 1 | 82 | 0 |
| `pkg/controllers/management/certsexpiration` | 1 | 173 | 0 |
| `pkg/controllers/management/cloudcredential` | 1 | 193 | 1 |
| `pkg/controllers/management/cluster` | 2 | 79 | 0 |
| `pkg/controllers/management/clusterconfigcopier` | 1 | 45 | 0 |
| `pkg/controllers/management/clusterconnected` | 1 | 141 | 0 |
| `pkg/controllers/management/clusterdeploy` | 1 | 918 | 1 |
| `pkg/controllers/management/clustergc` | 1 | 123 | 1 |
| `pkg/controllers/management/clusteroperator` | 1 | 222 | 0 |
| `pkg/controllers/management/clusterprovisioner` | 3 | 1057 | 0 |
| `pkg/controllers/management/clusterstats` | 1 | 373 | 0 |
| `pkg/controllers/management/clusterstatus` | 1 | 55 | 0 |
| `pkg/controllers/management/config` | 1 | 520 | 1 |
| `pkg/controllers/management` | 2 | 107 | 0 |
| `pkg/controllers/management/k3sbasedupgrade` | 4 | 725 | 3 |
| `pkg/controllers/management/node` | 3 | 126 | 1 |
| `pkg/controllers/management/secretmigrator` | 5 | 703 | 2 |
| `pkg/controllers/management/systemagent` | 1 | 1397 | 1 |
| `pkg/controllers/management/usercontrollers` | 2 | 856 | 2 |
| `pkg/node` | 1 | 195 | 1 |
| `pkg/systemaccount` | 1 | 155 | 0 |
| `pkg/systemtemplate` | 3 | 957 | 2 |
| `pkg/taints` | 1 | 137 | 1 |


### `connectivity` — Agent, tunnel & proxies

Cluster agent, tunnel server, cluster router, k8s proxy, HTTP proxy, dialers, peer manager.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `cmd/agent` | 2 | 679 | 2 |
| `pkg/agent/clean/adunmigration` | 5 | 1704 | 5 |
| `pkg/agent/clean` | 7 | 1208 | 1 |
| `pkg/agent/cluster` | 1 | 121 | 0 |
| `pkg/agent/rancher` | 1 | 190 | 0 |
| `pkg/api/steve/proxy` | 2 | 348 | 2 |
| `pkg/clusterrouter` | 4 | 168 | 1 |
| `pkg/clusterrouter/proxy` | 1 | 367 | 1 |
| `pkg/controllers/managementapi/usercontrollers` | 3 | 576 | 6 |
| `pkg/controllers/managementapi/whitelistproxy/kontainerdriver` | 1 | 34 | 0 |
| `pkg/controllers/managementapi/whitelistproxy/nodedriver` | 1 | 34 | 0 |
| `pkg/controllers/managementapi/whitelistproxy/proxysettings` | 1 | 29 | 0 |
| `pkg/dialer` | 1 | 254 | 0 |
| `pkg/httpproxy` | 5 | 850 | 2 |
| `pkg/jailer` | 3 | 258 | 1 |
| `pkg/k8sproxy` | 1 | 17 | 0 |
| `pkg/multiclustermanager/whitelist` | 1 | 151 | 1 |
| `pkg/peermanager` | 1 | 24 | 0 |
| `pkg/tunnelserver` | 3 | 527 | 3 |
| `pkg/tunnelserver/mcmauthorizer` | 1 | 484 | 1 |
| `pkg/types/config/dialer` | 1 | 24 | 0 |
| `pkg/types/config/dialer/mocks` | 2 | 74 | 0 |
| `pkg/websocket` | 1 | 117 | 1 |


### `provisioning-v2` — Provisioning v2 / CAPR

Planner, plan secrets, bootstrap, machine provisioning, RKE control plane, provisioning cluster controllers, rkecerts.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/api/steve/machine` | 3 | 396 | 0 |
| `pkg/apis/provisioning.cattle.io/v1` | 2 | 612 | 0 |
| `pkg/apis/provisioning.cattle.io/v1/snapshotutil` | 1 | 148 | 1 |
| `pkg/apis/rke.cattle.io/v1` | 12 | 1274 | 0 |
| `pkg/apis/rke.cattle.io/v1/plan` | 2 | 59 | 0 |
| `pkg/capr` | 2 | 1046 | 3 |
| `pkg/capr/configserver` | 4 | 959 | 1 |
| `pkg/capr/installer` | 2 | 260 | 2 |
| `pkg/capr/planner` | 22 | 7338 | 13 |
| `pkg/controllers/capr/autoscaler` | 6 | 1665 | 5 |
| `pkg/controllers/capr/bootstrap` | 1 | 884 | 1 |
| `pkg/controllers/capr/bootstraptoken` | 1 | 95 | 1 |
| `pkg/controllers/capr` | 1 | 63 | 0 |
| `pkg/controllers/capr/machinenodelookup` | 1 | 166 | 0 |
| `pkg/controllers/capr/machineprovision` | 3 | 1631 | 3 |
| `pkg/controllers/capr/managesystemagent` | 1 | 582 | 0 |
| `pkg/controllers/capr/planner` | 1 | 240 | 1 |
| `pkg/controllers/capr/plansecret` | 1 | 265 | 1 |
| `pkg/controllers/capr/rkecluster` | 1 | 87 | 0 |
| `pkg/controllers/capr/rkecontrolplane` | 1 | 136 | 0 |
| `pkg/controllers/capr/unmanaged` | 1 | 863 | 0 |
| `pkg/controllers/managementuser/cavalidator` | 1 | 121 | 1 |
| `pkg/controllers/managementuser/machinerole` | 1 | 154 | 1 |
| `pkg/controllers/managementuser/machineroletaint` | 1 | 380 | 1 |
| `pkg/controllers/managementuser/rkecontrolplanecondition` | 1 | 198 | 1 |
| `pkg/controllers/provisioningv2/cluster` | 6 | 1879 | 5 |
| `pkg/controllers/provisioningv2` | 1 | 50 | 0 |
| `pkg/controllers/provisioningv2/harvestercleanup` | 1 | 183 | 0 |
| `pkg/controllers/provisioningv2/machineconfigcleanup` | 1 | 274 | 0 |
| `pkg/controllers/provisioningv2/machinetemplatecleanup` | 1 | 691 | 1 |
| `pkg/controllers/provisioningv2/provisioningcluster` | 2 | 1259 | 2 |
| `pkg/controllers/provisioningv2/provisioninglog` | 1 | 153 | 1 |
| `pkg/controllers/provisioningv2/secret` | 1 | 136 | 0 |
| `pkg/plan/api/plan.cattle.io/v1alpha1` | 3 | 330 | 1 |
| `pkg/plan` | 8 | 1369 | 3 |
| `pkg/provisioningv2/image` | 1 | 136 | 1 |
| `pkg/provisioningv2/kubeconfig` | 1 | 411 | 1 |
| `pkg/provisioningv2/prebootstrap` | 1 | 87 | 1 |
| `pkg/provisioningv2/systeminfo` | 1 | 51 | 0 |
| `pkg/restoremode` | 1 | 313 | 1 |
| `pkg/rkecerts` | 1 | 94 | 1 |


### `day2-ops` — Day-2 operations

Operations API: snapshot save/restore, cert rotation, encryption key rotation, snapshot back-population.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/apis/operation.cattle.io/v1alpha1` | 7 | 618 | 0 |
| `pkg/controllers/capr/etcdmgmt` | 1 | 54 | 0 |
| `pkg/controllers/capr/machinedrain` | 1 | 319 | 0 |
| `pkg/controllers/managementuser/snapshotbackpopulate` | 1 | 831 | 1 |
| `pkg/controllers/managementuser/snapshotextrametadata` | 1 | 525 | 1 |
| `pkg/controllers/operations/certificaterotation` | 2 | 986 | 1 |
| `pkg/controllers/operations` | 1 | 18 | 0 |
| `pkg/controllers/operations/encryptionkeyrotation` | 1 | 1282 | 1 |
| `pkg/controllers/operations/etcdsnapshotrestore` | 1 | 2624 | 4 |
| `pkg/controllers/operations/etcdsnapshotsave` | 1 | 882 | 1 |
| `pkg/operations` | 12 | 3733 | 9 |


### `drivers-kdm` — Drivers & KDM

Node drivers, kontainer drivers, kontainer-engine, KDM metadata, channel server, dynamic schemas.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/api/norman/customization/kontainerdriver` | 4 | 249 | 0 |
| `pkg/api/norman/customization/oci` | 2 | 503 | 0 |
| `pkg/api/norman/customization/vsphere` | 3 | 801 | 1 |
| `pkg/channelserver` | 1 | 209 | 0 |
| `pkg/controllers/capr/dynamicschema` | 1 | 458 | 0 |
| `pkg/controllers/capr/dynamicschema/sample` | 1 | 54 | 0 |
| `pkg/controllers/management/drivers` | 3 | 599 | 0 |
| `pkg/controllers/management/drivers/kontainerdriver` | 1 | 498 | 0 |
| `pkg/controllers/management/drivers/nodedriver` | 3 | 705 | 1 |
| `pkg/controllers/managementapi/dynamicschema` | 1 | 94 | 0 |
| `pkg/controllers/nodedriver` | 1 | 61 | 1 |
| `pkg/data/management/driverdata` | 2 | 153 | 0 |
| `pkg/kontainer-engine/cluster` | 2 | 500 | 0 |
| `pkg/kontainer-engine/drivers/import` | 1 | 197 | 0 |
| `pkg/kontainer-engine/drivers/options` | 1 | 51 | 0 |
| `pkg/kontainer-engine/drivers/util` | 1 | 136 | 0 |
| `pkg/kontainer-engine/logstream` | 1 | 127 | 0 |
| `pkg/kontainer-engine/service` | 1 | 600 | 1 |
| `pkg/kontainer-engine/store` | 1 | 45 | 0 |
| `pkg/kontainer-engine/types` | 5 | 2208 | 0 |
| `pkg/kontainerdriver` | 1 | 41 | 0 |
| `pkg/kontainerdrivermetadata` | 1 | 128 | 0 |


### `hosted-clusters` — Hosted clusters (AKS/EKS/GKE/ACK)

Hosted k8s operators integration & upstream refresh.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/api/norman/customization/aks` | 2 | 1006 | 0 |
| `pkg/api/norman/customization/alibaba` | 2 | 872 | 0 |
| `pkg/api/norman/customization/gke` | 2 | 658 | 0 |
| `pkg/controllers/dashboard/hostedcluster` | 1 | 265 | 1 |
| `pkg/controllers/management/aks` | 1 | 482 | 3 |
| `pkg/controllers/management/alibaba` | 1 | 480 | 1 |
| `pkg/controllers/management/alibaba/mocks` | 3 | 685 | 0 |
| `pkg/controllers/management/clusterupstreamrefresher` | 5 | 637 | 0 |
| `pkg/controllers/management/eks` | 1 | 677 | 3 |
| `pkg/controllers/management/gke` | 1 | 513 | 3 |


### `catalog-charts` — Catalog v2, charts, UI plugins

Helm/catalog v2, ClusterRepo, system charts, UI plugin controller, chart webhooks.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/api/steve/catalog` | 4 | 630 | 2 |
| `pkg/api/steve/catalog/types` | 1 | 104 | 0 |
| `pkg/apis/catalog.cattle.io/v1` | 4 | 457 | 0 |
| `pkg/apis/ui.cattle.io/v1` | 3 | 173 | 0 |
| `pkg/catalogv2/chart` | 1 | 82 | 0 |
| `pkg/catalogv2/content` | 2 | 568 | 1 |
| `pkg/catalogv2/git` | 7 | 1390 | 6 |
| `pkg/catalogv2/helm` | 5 | 589 | 2 |
| `pkg/catalogv2/helmop` | 2 | 1633 | 2 |
| `pkg/catalogv2/http` | 2 | 332 | 1 |
| `pkg/catalogv2/internal/legacytypes/helmv2api` | 10 | 2423 | 0 |
| `pkg/catalogv2/oci/capturewindowclient` | 1 | 99 | 1 |
| `pkg/catalogv2/oci` | 2 | 771 | 2 |
| `pkg/catalogv2/roundtripper` | 1 | 27 | 0 |
| `pkg/catalogv2` | 1 | 20 | 0 |
| `pkg/catalogv2/system/mocks` | 6 | 1399 | 0 |
| `pkg/catalogv2/system` | 1 | 736 | 3 |
| `pkg/controllers/dashboard/apiservice` | 2 | 252 | 0 |
| `pkg/controllers/dashboard/chart` | 2 | 210 | 2 |
| `pkg/controllers/dashboard/chart/fake` | 1 | 80 | 0 |
| `pkg/controllers/dashboard` | 1 | 129 | 0 |
| `pkg/controllers/dashboard/helm` | 6 | 1499 | 2 |
| `pkg/controllers/dashboard/plugin` | 3 | 676 | 3 |
| `pkg/controllers/dashboard/privateregistry` | 1 | 579 | 1 |
| `pkg/controllers/dashboard/systemcharts` | 1 | 747 | 1 |
| `pkg/controllers/dashboard/webhookchart` | 1 | 248 | 1 |
| `pkg/controllers/provisioningv2/managedchart` | 1 | 236 | 1 |
| `pkg/helm` | 1 | 30 | 0 |
| `pkg/managedcharts/cspadapter` | 1 | 63 | 0 |
| `pkg/ui` | 3 | 120 | 1 |


### `fleet` — Fleet integration

Fleet workspaces, fleet cluster sync, fleet charts.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/controllers/dashboard/fleetcharts` | 1 | 172 | 1 |
| `pkg/controllers/provisioningv2/fleetcluster` | 1 | 447 | 1 |
| `pkg/controllers/provisioningv2/fleetworkspace` | 1 | 213 | 1 |
| `pkg/fleet` | 2 | 84 | 1 |


### `platform` — Server bootstrap & platform

main, rancher server wiring, TLS/cacerts, default data, wrangler, utils, crons, version.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `internal/http/request` | 1 | 28 | 1 |
| `internal/http/route` | 1 | 10 | 1 |
| `pkg/buildconfig` | 1 | 26 | 0 |
| `pkg/cacerts` | 1 | 94 | 1 |
| `pkg/controllers/managementapi` | 1 | 51 | 0 |
| `pkg/controllers/managementuser` | 1 | 193 | 0 |
| `pkg/controllers` | 1 | 54 | 0 |
| `pkg/cron` | 1 | 84 | 0 |
| `pkg/crondaemon` | 1 | 154 | 1 |
| `pkg/data/dashboard` | 7 | 562 | 1 |
| `pkg/data/management` | 16 | 2913 | 7 |
| `pkg/encryptedstore` | 1 | 172 | 0 |
| `pkg/k8slookup` | 1 | 45 | 0 |
| `pkg/logserver` | 1 | 71 | 0 |
| `pkg/multiclustermanager` | 3 | 595 | 1 |
| `pkg/rancher` | 3 | 2292 | 3 |
| `pkg/tls` | 3 | 797 | 3 |
| `pkg/utils` | 3 | 115 | 3 |
| `pkg/version` | 1 | 53 | 1 |
| `pkg/wrangler` | 4 | 1144 | 0 |


### `telemetry-scc-metrics` — Telemetry, SCC, metrics, monitoring

Telemetry, SUSE Customer Center registration, metrics, monitoring helpers.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/apis/telemetry.cattle.io/v1` | 2 | 95 | 0 |
| `pkg/metrics` | 3 | 458 | 0 |
| `pkg/monitoring` | 1 | 94 | 0 |
| `pkg/scc/consts` | 2 | 40 | 1 |
| `pkg/scc/controllers` | 1 | 144 | 0 |
| `pkg/scc/deployer/clusterrolebinding` | 1 | 80 | 0 |
| `pkg/scc/deployer` | 1 | 82 | 0 |
| `pkg/scc/deployer/deployment` | 2 | 107 | 0 |
| `pkg/scc/deployer/namespace` | 1 | 150 | 0 |
| `pkg/scc/deployer/params` | 2 | 255 | 1 |
| `pkg/scc/deployer/serviceaccount` | 1 | 79 | 0 |
| `pkg/scc/deployer/types` | 1 | 8 | 0 |
| `pkg/scc` | 1 | 46 | 0 |
| `pkg/scc/util/generic` | 1 | 94 | 0 |
| `pkg/scc/util/log` | 1 | 53 | 1 |
| `pkg/telemetry/consts` | 1 | 7 | 0 |
| `pkg/telemetry` | 4 | 910 | 3 |
| `pkg/telemetry/controllers` | 1 | 66 | 0 |
| `pkg/telemetry/controllers/secretrequest` | 1 | 166 | 0 |
| `pkg/telemetry/initcond` | 1 | 74 | 0 |
| `pkg/telemetry/schemas` | 1 | 2 | 0 |
| `pkg/telemetry/schemas/generator` | 1 | 31 | 0 |


### `image-airgap` — Image lists & airgap

System image lists, AppCo, origins, airgap helper.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `hack/` | 3 | 159 | 0 |
| `pkg/image/appco` | 5 | 198 | 0 |
| `pkg/image` | 9 | 1672 | 10 |
| `pkg/image/export` | 1 | 112 | 0 |
| `pkg/image/external` | 1 | 276 | 1 |
| `pkg/image/origins` | 1 | 206 | 0 |
| `pkg/image/utilities` | 1 | 1002 | 1 |


### `packaging-build` — Packaging, build & helm chart for Rancher

Rancher helm chart, Dockerfiles, scripts, updatecli, codegen.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `.` | 7 | 287 | 1 |
| `chart/` | 38 | 0 | 0 |
| `cleanup/` | 6 | 0 | 0 |
| `dev-scripts/` | 6 | 0 | 0 |
| `docs/` | 2 | 0 | 0 |
| `gotools/` | 7 | 0 | 0 |
| `package/` | 8 | 0 | 0 |
| `pkg/codegen/buildconfig` | 6 | 1044 | 6 |
| `pkg/codegen/generator/cleanup` | 1 | 67 | 0 |
| `pkg/codegen/generator` | 2 | 189 | 0 |
| `pkg/codegen` | 1 | 255 | 0 |
| `scripts/` | 46 | 0 | 0 |
| `updatecli/` | 5 | 0 | 0 |


### `legacy` — Legacy (compose, legacy controllers)

Compose and legacy management controllers.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/controllers/managementlegacy/compose/common` | 2 | 131 | 0 |
| `pkg/controllers/managementlegacy/compose` | 1 | 331 | 0 |
| `pkg/controllers/managementlegacy` | 1 | 13 | 0 |
| `pkg/controllers/managementuserlegacy` | 1 | 15 | 0 |


### `shell-kubectl` — kubectl / shell support

kubectl shell pod support.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/kubectl` | 1 | 198 | 0 |


### `generated-types` — API types & generated code

pkg/apis types, generated clients; covered implicitly wherever the type is used.

| Package | Files | LOC | Unit-test files |
|---|---|---|---|
| `pkg/apis/cluster.cattle.io/v3` | 2 | 62 | 0 |
| `pkg/apis/ext.cattle.io/v1` | 2 | 441 | 0 |
| `pkg/apis/management.cattle.io/v3` | 28 | 3973 | 2 |
| `pkg/apis/project.cattle.io/v3` | 2 | 195 | 0 |
