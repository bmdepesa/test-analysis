# Inputs and configuration required to run the backend e2e tests

Scope: the Go end-to-end tests in `tests/` (287 test files, 1,508 test functions). `rancher/tests/` is not covered here.

**How this was produced.** The listing comes from static analysis of the test code, the helper packages in `tests/actions` and `tests/interoperability`, the **shepherd** and **tfp-automation** repositories, the 97 READMEs and the 42 `defaults/*.yaml` files. Nothing was run, and no test or source file was changed. Treat it as a map to verify, not a guarantee. The main limits are:

- Helper packages are followed **one level deep**. Deeper helpers (for example provider-specific machine configs) are covered by the README and defaults-file requirements, not by code tracing.
- **shepherd** (`shepherd/`) and **tfp-automation** (`tfp-automation/`) at their local clones are now part of the analysis: their config constants, structs, environment variables and binaries are resolved from source. Behaviour that depends on their runtime state (for example registry lookups) is described but not executed.
- Provider-conditional config (for example `awsMachineConfigs` only when `clusterConfig.provider: aws`) is shown as required if any code path loads it.
- Service names come from keyword matches in the test package, so false positives are possible.

## Contents

- [1. How tests receive their inputs](#1-how-tests-receive-their-inputs)
- [2. Baseline needed by every test](#2-baseline-needed-by-every-test)
- [3. Run profiles (how hard is each test to run?)](#3-run-profiles-how-hard-is-each-test-to-run)
- [4. Configuration key reference](#4-configuration-key-reference)
- [5. Environment variables](#5-environment-variables)
- [6. External tools and services](#6-external-tools-and-services)
- [7. Build tags](#7-build-tags)
- [8. Package defaults and placeholders](#8-package-defaults-and-placeholders)
- [9. Tests that change server state](#9-tests-that-change-server-state)
- [10. Per-package requirements](#10-per-package-requirements)
- [11. Findings and quick wins for making tests easier to run](#11-findings-and-quick-wins-for-making-tests-easier-to-run)

## 1. How tests receive their inputs

1. **One YAML config file**, whose path is given by the environment variable `CATTLE_TEST_CONFIG`. Shepherd loads it, and top-level keys such as `rancher`, `clusterConfig` and `awsCredentials` are read by the tests and helpers (see [section 4](#4-configuration-key-reference)).
2. **Go build tags** select which tests compile (`-tags=validation` for most). See [section 7](#7-build-tags).
3. **Package defaults.** 48 test files call `defaults.LoadPackageDefaults`. It merges the package's `defaults/<provider>.yaml`, then the parent's, under the user's file, with the user's values winning. The provider defaults to `aws`.
   - `<required>` values must be supplied by the user. `VerifyCattleConfig` fails the test when one is left.
   - `<HB_*>` and `<AWS_*>` values are placeholders the CI pipeline substitutes. Left in place they only produce warnings, but tests then run with a literal `<HB_...>` string.
4. **AWS Secrets Manager.** 43 test files call `LoadSecretsManagerDefaults`. It fills `<placeholder>` values from AWS Secrets Manager when AWS credentials are configured (default credential chain first, then `awsCredentials` from the config), and it silently skips this if `awsCredentials.defaultRegion` is not set.
5. **Environment variables** for a few suites (registries, AppCo, Rancher HA, upgrade pipeline). See [section 5](#5-environment-variables).
6. **Test self-setup.** Most suites create their own users, projects and clusters through the Rancher API using the admin token and clean up with the session (unless `rancher.cleanup: false`).

Example invocation (from the READMEs):

```bash
export CATTLE_TEST_CONFIG=/path/to/cattle-config.yaml
gotestsum --format standard-verbose --packages=github.com/rancher/tests/validation/<pkg> \
  --junitfile results.xml -- -tags=validation -run '^Test<Suite>$' -timeout=1h -v
```

## 2. Baseline needed by every test

Every suite creates a shepherd client (`rancher.NewClient`) and a session, so all of them need a reachable Rancher server and an admin credential:

```yaml
rancher:
  host: "rancher.example.com"        # required
  adminToken: "token-xxxxx:yyyy"     # required (admin API token)
  insecure: true                     # default true: skip TLS verification
  cleanup: true                      # default true: delete created resources at the end
  clusterName: "downstream-name"     # default "": required by tests that use an existing cluster (P1)
  adminPassword: "..."               # default "": needed by tests that log in as the admin user
  caFile: ""                         # default "": CA bundle file for a private CA
  caCerts: ""                        # default "": inline CA certificates
  shellImage: ""                     # default "": override shell image (tests that use it)
  rancherCLI: false                  # default false: set true to enable the legacy `rancher` CLI suite
```

Fields and defaults above are taken from `shepherd/clients/rancher/config.go` (`Config`). Shepherd loads the file with `config.LoadConfig`, applies `default:` tags and logs (does not fail) if the file or a key is missing, so a missing `rancher` block shows up later as a connection error.

Also needed everywhere: Go toolchain (module requires Go 1.27), network access from the test runner to the Rancher host, and `gotestsum` if you use the documented commands.

## 3. Run profiles (how hard is each test to run?)

Each test file is placed in the *most demanding* profile that applies. The rules are heuristic; per-file evidence is in section 10.

| Profile | Meaning | Test files | Test functions |
|---|---|---|---|
| **P0 Rancher only** | Only `rancher.host` and `rancher.adminToken`. The suite creates what it needs on the Rancher server (users, projects, roles, settings). | 10 | 26 |
| **P1 + existing cluster** | Also needs a **downstream or local cluster that already exists** (`rancher.clusterName`). | 55 | 521 |
| **P2 + extra config/service** | Also needs extra config blocks, env vars, binaries or an **external service** (LDAP/AD/Keycloak, S3, registries, StackState, Harvester, Fleet git repo, ...). | 86 | 747 |
| **P3 + cloud infrastructure** | Also needs **cloud credentials / machine configs / Terraform / EC2 instances**: the test provisions real infrastructure. | 136 | 214 |

Classification rules, in order:

- **P3** if the file or its own package loads a cloud key (`*Credentials`, `*MachineConfigs`, `terraform`, `awsEC2Configs`, `capipnp`, `*ClusterConfig`), if the package's defaults file requires cloud credentials, if its README lists Cloud Credential, Machine Config or Terraform, or if it uses tfp-automation, the EC2 API or corral.
- A file whose **only** cloud evidence is a direct helper package that can load cloud config (for example `actions/provisioning`, which loads every provider's machine config depending on `clusterConfig.provider`) stays at **P2** and is flagged "helpers can load cloud config" in section 10. Whether it really needs cloud access depends on the test body; verify before relying on it.
- **P2** if it loads config keys beyond the generic set (`rancher`, `logging`, `clusterConfig`, `provisioningInput`, `workloadConfigs`) in its own package or direct helpers, reads env vars, runs external binaries, or matches a service keyword. A file that only uses `clusterConfig` is also P2.
- **P1** if it reads `RancherConfig.ClusterName`, or its README prerequisites say an existing/downstream cluster is required.
- Otherwise **P0**.

Package-level view:

| Package group | Files | P0 | P1 | P2 | P3 |
|---|---|---|---|---|---|
| `actions/charts` | 1 |  |  | 1 |  |
| `actions/uiplugins` | 1 |  |  | 1 |  |
| `validation/auth/kubeapiauth` | 4 |  | 2 | 2 |  |
| `validation/auth/kubeconfigs` | 3 |  | 1 | 2 |  |
| `validation/auth/lastlogin` | 1 |  |  | 1 |  |
| `validation/auth/metaproxy` | 4 |  |  | 4 |  |
| `validation/auth/oidc` | 2 |  |  | 2 |  |
| `validation/auth/provider` | 10 |  |  | 6 | 4 |
| `validation/auth/scim` | 8 |  |  | 8 |  |
| `validation/auth/tokens` | 8 |  | 8 |  |  |
| `validation/auth/useractivity` | 1 | 1 |  |  |  |
| `validation/auth/userretention` | 3 |  |  | 3 |  |
| `validation/auth/users` | 2 |  | 1 | 1 |  |
| `validation/certificates` | 8 |  |  |  | 8 |
| `validation/charts` | 15 |  |  | 15 |  |
| `validation/charts/appco` | 1 |  |  | 1 |  |
| `validation/charts/backup_restore` | 1 |  |  |  | 1 |
| `validation/cli` | 2 | 1 |  | 1 |  |
| `validation/configmaps` | 1 | 1 |  |  |  |
| `validation/deleting` | 12 |  |  | 2 | 10 |
| `validation/encryptionkeyrotation` | 6 |  |  |  | 6 |
| `validation/fleet` | 1 |  |  | 1 |  |
| `validation/fleet/airgap` | 1 |  |  | 1 |  |
| `validation/fleet/provisioning` | 2 |  |  |  | 2 |
| `validation/fleet/snapshot` | 1 |  |  | 1 |  |
| `validation/fleet/upgrade` | 1 |  |  | 1 |  |
| `validation/harvester` | 2 |  |  | 2 |  |
| `validation/hostedtenant` | 1 |  |  |  | 1 |
| `validation/kdm` | 3 |  |  |  | 3 |
| `validation/longhorn` | 2 |  |  | 1 | 1 |
| `validation/networking` | 2 |  |  | 2 |  |
| `validation/neuvector` | 1 |  |  | 1 |  |
| `validation/nodeannotations` | 1 |  | 1 |  |  |
| `validation/nodescaling` | 7 |  |  |  | 7 |
| `validation/observability` | 3 |  |  | 3 |  |
| `validation/pipeline` | 1 |  |  | 1 |  |
| `validation/postrelease` | 1 |  |  | 1 |  |
| `validation/prime` | 2 |  |  |  | 2 |
| `validation/projects` | 10 |  | 7 | 3 |  |
| `validation/provisioning/airgap` | 5 |  |  |  | 5 |
| `validation/provisioning/capipnp` | 6 |  |  | 6 |  |
| `validation/provisioning/dualstack` | 6 |  |  |  | 6 |
| `validation/provisioning/hosted` | 3 |  |  |  | 3 |
| `validation/provisioning/ipv6` | 6 |  |  |  | 6 |
| `validation/provisioning/k3s` | 9 |  |  |  | 9 |
| `validation/provisioning/os` | 4 |  |  |  | 4 |
| `validation/provisioning/proxy` | 6 |  |  |  | 6 |
| `validation/provisioning/registries` | 6 |  |  |  | 6 |
| `validation/provisioning/rke2` | 12 |  |  |  | 12 |
| `validation/publicapi` | 1 | 1 |  |  |  |
| `validation/rbac` | 2 |  |  | 2 |  |
| `validation/rbac/aggregatedclusterroles` | 5 |  | 5 |  |  |
| `validation/rbac/certificates` | 1 |  | 1 |  |  |
| `validation/rbac/clusterandprojectroles` | 4 |  | 3 | 1 |  |
| `validation/rbac/configmaps` | 1 |  | 1 |  |  |
| `validation/rbac/crtb` | 2 |  | 2 |  |  |
| `validation/rbac/globalroles` | 5 |  | 3 | 2 |  |
| `validation/rbac/globalrolesv2` | 6 |  | 2 | 1 | 3 |
| `validation/rbac/grb` | 2 |  | 2 |  |  |
| `validation/rbac/ingress` | 1 |  | 1 |  |  |
| `validation/rbac/psa` | 3 | 1 | 2 |  |  |
| `validation/rbac/secrets` | 2 |  | 1 | 1 |  |
| `validation/rbac/snapshotrbac` | 2 | 1 | 1 |  |  |
| `validation/rbac/workloads` | 5 |  | 5 |  |  |
| `validation/remotedialerproxy` | 1 |  |  |  | 1 |
| `validation/schemas` | 1 |  | 1 |  |  |
| `validation/serviceaccounts` | 1 |  | 1 |  |  |
| `validation/shell` | 1 | 1 |  |  |  |
| `validation/snapshot` | 23 |  |  |  | 23 |
| `validation/standalone` | 2 |  |  | 1 | 1 |
| `validation/steve` | 7 | 3 | 3 | 1 |  |
| `validation/upgrade` | 8 |  |  | 2 | 6 |
| `validation/v2prov` | 1 |  | 1 |  |  |
| `validation/workloads` | 1 |  |  | 1 |  |

## 4. Configuration key reference

Top-level keys in the `CATTLE_TEST_CONFIG` file. Field lists come from the Go config structs in this repo, **shepherd** and **tfp-automation** (the latter two now read from their local clones). Full field tables, including nested fields, are in the companion file [`test-run-requirements-config-schema.md`](test-run-requirements-config-schema.md). *Used by* counts test files that load the key in their own package or in a directly imported package (one level).

| Key | Purpose | Go type | Top-level fields | Used by (own pkg / via imports) |
|---|---|---|---|---|
| `rancher` | Connection to the Rancher server under test (shepherd client). | `shepherd/clients/rancher.Config`<br>`actions/cli.CLAISettings` | `host`, `adminToken`, `adminPassword`, `insecure`, `cleanup`, `caFile`, `caCerts`, `clusterName`, `shellImage`, `rancherCLI` | 10 / 269 |
| `terraform` | Terraform settings (tfp-automation) for custom/airgap/proxy/IPv6 clusters, auth-provider setup and Rancher HA. | `tfp-automation/config.TerraformConfig` | `awsConfig`, `awsCredentials`, `azureConfig`, `azureCredentials`, `googleConfig`, `googleCredentials`, `harvesterConfig`, `harvesterCredentials`, `linodeConfig`, `linodeCredentials` …+42 | 19 / 130 |
| `clusterConfig` | Downstream cluster definition used by provisioning/RBAC/workload helpers. | `actions/clusters.ClusterConfig` | `kubernetesVersion`, `cni`, `psact`, `pni`, `machinepools`, `cloudProvider`, `enableNetworkPolicy`, `providers`, `provider`, `nodeProviders` …+21 | 52 / 95 |
| `sshPath` | Location of SSH keys used to reach nodes. | `shepherd/pkg/nodes.SSHPath` | `sshPath` | 0 / 146 |
| `capipnp` | CAPI provider (capipnp) test options. | `actions/capipnp.Config` | `awsTemplate`, `awsCredentials`, `vsphereTemplate`, `vsphereCredentials`, `credYAML`, `clusterNamePrefix`, `kubernetesVersion`, `clusterYAML`, `clusterStaticIdentityYAML`, `provider` …+1 | 0 / 145 |
| `externalNodes` | Pre-provisioned/external nodes for custom clusters (shepherd `pkg/nodes`). | `shepherd/pkg/nodes.ExternalNodeConfig` | `nodes` | 0 / 145 |
| `awsCredentials` | AWS cloud credential for node-driver clusters. | `shepherd/extensions/cloudcredentials.AmazonEC2CredentialConfig`<br>`validation/snapshot.awsCredentialsConfig` | `accessKey`, `secretKey`, `defaultRegion` | 1 / 139 |
| `logging` | Test logger level. | `actions/logging.Logging` | `level` | 68 / 65 |
| `awsEC2Configs` | EC2 instances created directly by tests (custom clusters, registries, bastion hosts). | `shepherd/clients/ec2.AWSEC2Configs` | `awsEC2Config`, `awsAccessKeyID`, `awsSecretAccessKey`, `region` | 15 / 27 |
| `terratest` | Terraform test run settings (tfp-automation): node pools, provisioning, snapshots, `pathToRepo`. | `tfp-automation/config.TerratestConfig` | `aksKubernetesVersion`, `eksKubernetesVersion`, `gkeKubernetesVersion`, `kubernetesVersion`, `localQaseReporting`, `nodepools`, `pathToRepo`, `psact`, `snapshotInput`, `standaloneLogging` …+1 | 0 / 40 |
| `workloadConfigs` | Workload test defaults (images, ports). | `actions/workloads.Workloads` | `deployment`, `daemonset`, `cronjob`, `job`, `statefulset`, `pod`, `isWindows` | 6 / 23 |
| `snapshotInput` | Etcd snapshot test parameters. | `actions/etcdsnapshot.Config` | `upgradeKubernetesVersion`, `snapshotRestore`, `restoreMode`, `controlPlaneConcurrencyValue`, `controlPlaneUnavailableValue`, `workerConcurrencyValue`, `workerUnavailableValue`, `recurringRestores` | 0 / 27 |
| `awsMachineConfigs` | EC2 machine pool templates for node-driver clusters. | `actions/machinepools.AWSMachineConfigs` | `awsMachineConfig`, `region` | 0 / 16 |
| `azureMachineConfigs` | Azure machine pool templates. | `actions/machinepools.AzureMachineConfigs` | `azureMachineConfig`, `environment` | 0 / 16 |
| `doMachineConfigs` | DigitalOcean machine pool templates. | `actions/machinepools.DOMachineConfigs` | `doMachineConfig`, `region` | 0 / 16 |
| `harvesterMachineConfigs` | Harvester machine pool templates. | `actions/machinepools.HarvesterMachineConfigs` | `harvesterMachineConfig`, `vmNamespace` | 0 / 16 |
| `linodeMachineConfigs` | Linode machine pool templates. | `actions/machinepools.LinodeMachineConfigs` | `linodeMachineConfig`, `region` | 0 / 16 |
| `vmwarevsphereMachineConfigs` | vSphere machine pool templates. | `actions/machinepools.VmwarevsphereMachineConfigs` | `vmwarevsphereMachineConfig`, `hostsystem`, `datacenter`, `datastore`, `datastoreURL`, `folder`, `pool` | 0 / 16 |
| `alibabaCredentials` | Alibaba cloud credential. | `shepherd/extensions/cloudcredentials.AlibabaCredentialConfig` | `accessKeyId`, `accessKeySecret` | 0 / 12 |
| `azureCredentials` | Azure cloud credential. | `shepherd/extensions/cloudcredentials.AzureCredentialConfig` | `clientId`, `clientSecret`, `subscriptionId`, `environment` | 0 / 12 |
| `digitalOceanCredentials` | DigitalOcean cloud credential. | `shepherd/extensions/cloudcredentials.DigitalOceanCredentialConfig` | `accessToken` | 0 / 12 |
| `googleCredentials` | GCP cloud credential. | `shepherd/extensions/cloudcredentials.GoogleCredentialConfig` | `authEncodedJson` | 0 / 12 |
| `harvesterCredentials` | Harvester cloud credential. | `shepherd/extensions/cloudcredentials.HarvesterCredentialConfig` | `clusterId`, `clusterType`, `kubeconfigContent` | 0 / 12 |
| `linodeCredentials` | Linode cloud credential. | `shepherd/extensions/cloudcredentials.LinodeCredentialConfig` | `token` | 0 / 12 |
| `vmwarevsphereCredentials` | vSphere cloud credential. | `shepherd/extensions/cloudcredentials.VmwarevsphereCredentialConfig` | `password`, `username`, `vcenter`, `vcenterPort` | 0 / 12 |
| `gitRepo` | Fleet GitRepo spec used by fleet suites. | — | repo, branch, paths | 0 / 10 |
| `provisioningInput` | Legacy provisioning test matrix (providers, CNIs, k8s versions, node roles). | `actions/provisioninginput.Config` | `machinePools`, `cloudProvider`, `enableNetworkPolicy`, `providers`, `nodeProviders`, `hardened`, `compliance`, `addonConfig`, `k3sKubernetesVersion`, `rke2KubernetesVersion` …+19 | 9 / 0 |
| `scimInput` | SCIM suite options. | `actions/kubeapi/scim.SCIMInput` | `buildType` | 0 / 8 |
| `openLdapAuthInput` | OpenLDAP server + test users for auth-provider suites (key from actions/auth). | `actions/auth.AuthConfig` | `group`, `users`, `nestedGroup`, `nestedUsers`, `doubleNestedGroup`, `doubleNestedUsers`, `tripleNestedGroup`, `tripleNestedUsers`, `noGroupUser` | 7 / 0 |
| `metaProxyInput` | Meta proxy suite inputs. | `actions/kubeapi/metaproxy.Input` | `echoHost`, `echoPath`, `echoScheme`, `digestPath`, `postPath` | 0 / 4 |
| `activeDirectoryAuthInput` | Active Directory server + test users (key from actions/auth). | `actions/auth.AuthConfig` | `group`, `users`, `nestedGroup`, `nestedUsers`, `doubleNestedGroup`, `doubleNestedUsers`, `tripleNestedGroup`, `tripleNestedUsers`, `noGroupUser` | 3 / 0 |
| `scalingInput` | Node scaling parameters. | `actions/scalinginput.Config` | `machinePools`, `aksNodePool`, `eksNodePool`, `gkeNodePool`, `nodeProvider` | 3 / 0 |
| `stackstateConfigs` | StackState (observability) server access. | `interoperability/observability.StackStateConfig` | `serviceToken`, `url`, `clusterApiKey`, `upgradeVersion`, `license`, `adminPassword` | 3 / 0 |
| `corralConfigs` | Corral configuration variables. | `shepherd/clients/corral.Configs` | `corralConfigVars`, `corralConfigUser`, `corralSSHPath` | 0 / 2 |
| `corralPackages` | Corral package images and options. | `shepherd/clients/corral.Packages` | `corralPackageImages`, `hasCleanup`, `hasDebug`, `hasCustomRepo` | 0 / 2 |
| `longhorn` | Longhorn chart test settings. | `interoperability/longhorn.TestConfig` | `testProject`, `testStorageClass` | 0 / 2 |
| `oidc` | Rancher OIDC provider suite client settings. | `shepherd/clients/rancher/auth/oidc.Config` | `clientName`, `redirectURI`, `scopes`, `tokenExpirationSeconds`, `refreshTokenExpirationSeconds`, `adminUsername`, `adminPassword` | 2 / 0 |
| `qaInfraAutomation` | QA infra automation (tofu/ansible) settings. | `interoperability/qainfraautomation/config.Config` | `workspace`, `harvester`, `aws`, `customCluster`, `standaloneCluster`, `rancherCluster`, `rancherInstall`, `ansible` | 2 / 0 |
| `rbacInput` | Test users/roles for RBAC suites. | `actions/rbac.Config` | `role`, `username`, `password` | 2 / 0 |
| `registryInput` | Private/global registry settings for registries tests. | `actions/kubeapi/secrets.Config` | `name`, `username`, `password` | 2 / 0 |
| `templateChart` | Chart-based cluster template test options. | `actions/provisioninginput.TemplateConfig` | `repo`, `templateName`, `templateProvider`, `templateValues` | 2 / 0 |
| `upgradeInput` | Kubernetes upgrade targets. | `actions/upgradeinput.Config` | `clusters` | 0 / 2 |
| `aksClusterConfig` | AKS hosted cluster config. | `shepherd/extensions/clusters/aks.ClusterConfig` | `authBaseUrl`, `authorizedIpRanges`, `azureCredentialSecret`, `baseUrl`, `dnsPrefix`, `httpApplicationRouting`, `kubernetesVersion`, `linuxAdminUsername`, `sshPublicKey`, `loadBalancerSku` …+22 | 1 / 0 |
| `backupRestoreInput` | Rancher backup/restore chart inputs (S3/storage). | `interoperability/charts.BackupRestoreConfig` | `backupName`, `s3BucketName`, `s3FolderName`, `s3Region`, `s3Endpoint`, `volumeName`, `credentialSecretNamespace`, `resourceSetName`, `prune`, `accessKey` …+2 | 1 / 0 |
| `eksClusterConfig` | EKS hosted cluster config. | `shepherd/extensions/clusters/eks.ClusterConfig` | `ebsCSIDriver`, `kmsKey`, `kubernetesVersion`, `loggingTypes`, `nodeGroups`, `privateAccess`, `publicAccess`, `publicAccessSources`, `region`, `secretsEncryption` …+4 | 1 / 0 |
| `gkeClusterConfig` | GKE hosted cluster config. | `shepherd/extensions/clusters/gke.ClusterConfig` | `autopilotConfig`, `clusterAddons`, `clusterIpv4Cidr`, `customerManagedEncryptionKey`, `enableKubernetesAlpha`, `ipAllocationPolicy`, `kubernetesVersion`, `labels`, `locations`, `loggingService` …+12 | 1 / 0 |
| `harvester` | Harvester client settings (shepherd). | `shepherd/clients/harvester.Config` | `host`, `adminToken`, `adminPassword`, `insecure`, `cleanup` | 0 / 1 |
| `monitoringTest` | Monitoring chart test options. | `actions/monitoring.MonitoringTestConfig` | `webhookReceiverImage`, `skipWebhookReceiver`, `nodeAddressPreference` | 1 / 0 |
| `neuvectorTest` | NeuVector hardened test options. | `actions/neuvector.NeuVectorTestConfig` | `uiPluginChartsURL`, `uiPluginChartsBranch`, `skipUIExtension` | 1 / 0 |
| `prime` | Prime-only test options. | `actions/prime.Config` | `brand`, `gitCommit`, `isPrime`, `registry`, `sccRegistrationCode`, `sccRegistrationType` | 1 / 0 |
| `tenantRanchers` | Hosted-tenant Rancher instances. | `actions/hostedtenant.Config` | `clients` | 1 / 0 |
| `activeDirectory` | Active Directory server settings (shepherd). | `shepherd/clients/rancher/auth/activedirectory.Config` | `hostname`, `IP`, `port`, `serviceAccount`, `groups`, `users`, `accessMode`, `tls`, `startTLS` | 0 / 0 |
| `clusters` | Pipeline clusters list. | `actions/pipeline.Clusters` | `local`, `rke1`, `rke2`, `k3s`, `hosted` | 0 / 0 |
| `flags` | Environment flags that gate tests (shepherd `pkg/environmentflag`). | `shepherd/pkg/environmentflag.Config` | `desiredflags` | 0 / 0 |
| `ha` | Rancher HA install settings (pipeline). | `actions/pipeline.HAConfig` | `host`, `chartVersion`, `chartVersionToUpgrade`, `imageTag`, `imageTagToUpgrade`, `certOption`, `insecure`, `cleanup`, `helmExtraSettings`, `helmExtraSettingsToUpgrade` …+2 | 0 / 0 |
| `k3d` | k3d local cluster settings (shepherd). | `shepherd/clients/k3d.Config` | `createTimeout` | 0 / 0 |
| `openLDAP` | OpenLDAP server settings (shepherd `clients/rancher/auth/openldap`). | `shepherd/extensions/auth/openldap.Config`<br>`shepherd/clients/rancher/generated/management/v3.LdapConfig` | `hostname`, `IP`, `serviceAccount`, `group`, `users`, `accessMode` | 0 / 0 |
| `tfexec` | Terraform exec client settings (shepherd). | `shepherd/clients/tfexec.Config` | `workspaceName`, `workingDir`, `execPath`, `varFilePath`, `planFilePath`, `planOpts` | 0 / 0 |

`rancher.adminPassword` is read by the 6+ files that log in as the admin user; it is a field of the `rancher` block.

## 5. Environment variables

| Variable | Needed by | Purpose / behaviour when unset |
|---|---|---|
| `CATTLE_TEST_CONFIG` | all suites | Path to the YAML config file. If unset, shepherd logs `No config file path provided` and loads an empty config. |
| `QASE_AUTOMATION_TOKEN`, `QASE_SCHEMA_PREFIX`, `QASE_TEST_RUN_ID`, `QASE_PROJECT_ID`, `QASE_TEST_RUN_COMPLETE` | most provisioning/certificates/snapshot suites (via `actions/qase`) | **Optional.** Qase TestOps reporting. `UpdateSchemaParameters` logs a warning and skips when `QASE_SCHEMA_PREFIX` is empty. Not counted in the run profiles. |
| `APPCO_ACCESS_TOKEN` | `validation/charts/appco/istio_test.go` | SUSE AppCo access token |
| `APPCO_USERNAME` | `validation/charts/appco/istio_test.go` | SUSE AppCo registry user |
| `KUBECONFIG` | `validation/pipeline/rancherha/install/rancher_ha_install_test.go` | kubeconfig path |
| `PEM_FILE` | `validation/standalone/rke/rke_validations_test.go` | SSH private key file |
| `PRIVATE_IP` | `validation/standalone/rke/rke_validations_test.go` | node private IP |
| `PUBLIC_IP` | `validation/standalone/rke/rke_validations_test.go` | node public IP |
| `REGISTRY` | `validation/standalone/rke/rke_validations_test.go` | private registry host |
| `REGISTRY_PASSWORD` | `validation/standalone/rke/rke_validations_test.go` | registry password |
| `REGISTRY_USER` | `validation/standalone/rke/rke_validations_test.go` | registry user |
| `RKE_VERSION` | `validation/standalone/rke/rke_validations_test.go` | RKE version |
| `RANCHER2_PROVIDER_VERSION` | via tfp-automation | Pins the rancher2 Terraform provider version. **Optional.** If unset, the version is taken from `terraform.providerVersion(s)` in the config, then resolved automatically from the Terraform registry (or a local mirror) based on the Rancher server version, so the runner needs network access to `registry.terraform.io` unless a mirror is configured (`TF_CLI_CONFIG_FILE` / `~/.terraformrc`). |
| `CLOUD_PROVIDER_VERSION` | via tfp-automation (15 test files import it) | Version constraint written into the cloud provider block of generated Terraform (aws/azure/harvester/vsphere/...). Not validated; an empty value is passed through unchanged. |
| `LOCALS_PROVIDER_VERSION` | via tfp-automation (15 test files import it) | Version constraint for the Terraform `local` provider in generated modules. |
| `KUBERNETES_PROVIDER_VERSION` | via tfp-automation | Version constraint for the Terraform `kubernetes` provider. |
| `TF_CLI_CONFIG_FILE` | via tfp-automation | Optional Terraform CLI config (provider mirror) used when resolving the rancher2 provider. |
| `RANCHER_CLIENT_DEBUG` | via shepherd (3 test files import it) | `true` enables verbose Rancher API client logging. Optional. |
| `DISABLE_PROTOBUF` | via shepherd (2 test files import it) | `true` disables protobuf encoding in the wrangler client. Optional. |
| `CATTLE_SYNC_ONLY_CHANGED_OBJECTS` | via shepherd (2 test files import it) | Controls whether controllers re-sync only changed objects. Optional. |
| `JOB_NAME` | via tfp-automation reporting | CI job name used in reports. Optional. |
| `BUILD_NUMBER` | via tfp-automation reporting | CI build number. Optional. |
| `HISTORICAL_RETENTION_DAYS` | via tfp-automation reporting | Report retention. Optional. |
| `GOPATH` | via tfp-automation / actions (15 test files import it) | Used to locate repo paths (e.g. scripts, SSH keys). |

Variables used only by CI pipeline code (for example `GITHUB_*`, `SLACK_WEBHOOK`, `HA_HOST`, `HA_TOKEN`, `RANCHER_VERSION`) are not needed by the validation suites themselves.

## 6. External tools and services

### Binaries that must be on `PATH` (verified in test, shepherd and tfp-automation code)

| Binary | Invoked by | Needed for | Test files that reach it |
|---|---|---|---|
| `terraform` | tfp-automation (via gruntwork terratest `terraform.InitAndApply…`; the repo never references `tofu`) | Tests that build Terraform modules: custom/airgap/proxy/IPv6 clusters, auth-provider and RBAC setup via Terraform, Rancher HA | 40 (via tfp-automation import) |
| `tofu` | `tests/interoperability/qainfraautomation` (`tofu init/apply/show`) | QA infra automation (AWS/Harvester/Linode provisioning; Rancher HA install, NeuVector hardened) | 2 (direct import) |
| `ansible-playbook, ssh-add` | `tests/interoperability/qainfraautomation` | Same as above | 2 (direct import) |
| `helm_v3` | shepherd `clients/helm` (binary name is hard-coded as `helm_v3`, not `helm`) | Helm operations in `actions/kubeapi/helm` and shepherd chart helpers | 0 import `actions/kubeapi/helm` directly |
| `k3d` | shepherd `clients/k3d` | Local k3d cluster creation (only suites using the k3d client) | — |
| `corral, git, make` | shepherd `clients/corral` | Corral standalone suite (clones and builds `corral-packages`) | 2 |
| `rancher (CLI)` | shepherd `clients/ranchercli`, `actions/cli` | CLI suites; the binary must already be installed, tests neither download nor pin it | 1 |
| `kubectl` | `tests/actions`, tfp-automation (GKE ingress helper, `google-cloud-sdk/bin` on PATH) | Suites running kubectl locally | 2 |
| `sh, base64` | `tests/actions` helpers | Shell-outs in node/registry helpers | 2 |
| `packer` | `validation/recurring/imageupdater` (a tool, not a test) | Image building for the recurring image updater | 0 tests |

Also needed by tfp-automation runs: a **local checkout of the tfp-automation repo** (`terratest.pathToRepo`), because scripts such as `framework/set/resources/registries/rke2/init-server.sh` and `pipeline/scripts/build_qase_reporter.sh` are read from it, and, for `clusterConfig.pathToRepo`, a local checkout of the tests repo. The `tofu`-based qainfra module code is embedded at build time (no checkout needed).

### Libraries that imply a live external system

| What the code uses (in the test file or its own package) | Files |
|---|---|
| Terraform via tfp-automation (terratest runs the `terraform` binary) | 40 |
| kubectl exec in cluster | 24 |
| AWS EC2 API (live AWS access) | 15 |
| cloud credentials | 12 |
| SSH to nodes | 6 |
| Keycloak server (admin API) | 5 |
| environment flag (config key `environmentFlag`) | 4 |
| SSH keys / SSH to nodes | 4 |
| `rancher` CLI binary on PATH | 2 |
| corral binary + corral packages | 2 |
| AWS SDK (live AWS API access) | 1 |

### External services (keyword-matched, direct only; false positives possible)

| Service | Files | Examples |
|---|---|---|
| Terraform | 38 | `auth/provider/activedirectory/activedirectory_terraform_test.go`, `auth/provider/keycloakoidc/keycloakoidc_terraform_test.go` |
| NeuVector chart/images | 17 | `../actions/charts/action_diagnostics_test.go`, `charts/alerting_test.go` |
| OpenLDAP server | 11 | `auth/kubeapiauth/kubeapiauth_authprovider_test.go`, `auth/provider/openldap/hide_local_auth_provider_test.go` |
| Keycloak server | 10 | `auth/kubeapiauth/kubeapiauth_authprovider_oidc_test.go`, `auth/kubeapiauth/kubeapiauth_authprovider_test.go` |
| Git repo (Fleet GitRepo) | 8 | `../actions/uiplugins/install_retry_test.go`, `charts/appco/istio_test.go` |
| Longhorn chart/images | 4 | `../actions/charts/action_diagnostics_test.go`, `charts/logging_test.go` |
| Harvester cluster | 4 | `fleet/airgap/fleet_airgap_test.go`, `harvester/import_harvester_test.go` |
| Active Directory server | 3 | `auth/kubeapiauth/kubeapiauth_authprovider_test.go`, `auth/provider/activedirectory/activedirectory_terraform_test.go` |
| vSphere | 3 | `auth/metaproxy/metaproxy_cookie_test.go`, `provisioning/rke2/cloud_provider_test.go` |
| S3 / S3-compatible bucket | 3 | `charts/backup_restore/backup_restore_test.go`, `longhorn/longhorn_test.go` |
| StackState server | 3 | `observability/rbac/stackstate_rbac_test.go`, `observability/stackstate_server_test.go` |
| SUSE AppCo registry creds | 1 | `charts/appco/istio_test.go` |

### What tfp-automation needs beyond the config

- Network access to `registry.terraform.io` (or a provider mirror) to download the `rancher2` and cloud providers.
- SSH key files at `terraform.privateKeyPath` (and `windowsPrivateKeyPath` for Windows nodes) readable by the runner.
- Cloud credentials under `terraform.<provider>Credentials` and infrastructure identifiers under `terraform.<provider>Config` (VPC, subnet, security groups, AMI, Route53 zone, ...); see the schema file for the exact field names. Note that the Terraform block uses different field names than the top-level `awsCredentials` block (`awsAccessKey`/`awsSecretKey` vs `accessKey`/`secretKey`).

## 7. Build tags

Every test file has a `//go:build` constraint. The smallest `-tags` value that compiles each file is shown. The tag expression also excludes Rancher versions via `!2.x` gates, so the same file is skipped when you pass the matching version tag.

| Tag expression | Minimal `-tags` | Files |
|---|---|---|
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress` | `validation` | 38 |
| `validation || capi` | `validation` | 22 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.8 && !2.9 && !2.10 && !2.11 && !2.12 && !2.13` | `validation` | 15 |
| `validation` | `validation` | 12 |
| `validation || recurring` | `validation` | 11 |
| `validation || imported` | `validation` | 10 |
| `(validation || infra.any || cluster.any || sanity) && !stress && !extended` | `validation` | 8 |
| `validation || (recurring && dualstack) || dualstack` | `validation` | 6 |
| `validation || (recurring && ipv6) || ipv6` | `validation` | 6 |
| `validation || (recurring && proxy) || proxy` | `validation` | 6 |
| `validation || (recurring && registries) || registries` | `validation` | 6 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.11 && !2.12 && !2.13 && !2.14 && !2.15` | `validation` | 5 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.9 && !2.10 && !2.11 && !2.12 && !2.13 && !2.14` | `validation` | 5 |
| `validation || (recurring && airgap) || airgap` | `validation` | 5 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.8 && !2.9 && !2.10 && !2.11` | `validation` | 4 |
| `(validation || cluster.any || stress) && !infra.any && !infra.aks && !infra.eks && !infra.gke && !infra.rke2k3s && !sanity && !extended` | `validation` | 4 |
| `(validation || infra.any || cluster.any || stress) && !sanity && !extended` | `validation` | 4 |
| `validation || recurring || sanity` | `validation` | 4 |
| `os` | `os` | 4 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.9 && !2.10 && !2.11 && !2.12 && !2.13` | `validation` | 4 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.8 && !2.9 && !2.10` | `validation` | 4 |
| `(validation || pit.daily || pit.elemental || pit.harvester.daily) && !airgap.pit` | `validation` | 3 |
| `(validation || recurring || proxy || ipv6 || dualstack || extended || infra.any || cluster.any) && !sanity && !stress && !pit.daily && !pit.weekly && !pit.event && !pit.harvester.daily && !pit.elemental` | `validation` | 3 |
| `(validation || recurring || proxy || ipv6 || dualstack || extended || infra.any || cluster.any || pit.weekly || pit.elemental) && !sanity && !stress` | `validation` | 3 |
| `!pit.daily && !pit.weekly && !pit.event && !pit.harvester.daily && !pit.elemental && !sanity && !stress && !2.8 && !2.9 && !2.10 && !2.11 && !2.12 && !2.13` | `(none)` | 3 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.8 && !2.9 && !2.10 && !2.11 && !2.12` | `validation` | 2 |
| `(validation || infra.any || cluster.any || sanity || pit.daily || pit.elemental || pit.harvester.daily) && !stress && !extended && !airgap.pit` | `validation` | 2 |
| `(validation || infra.any || cluster.any || sanity || pit.daily || pit.elemental || pit.harvester.daily) && !stress && !extended` | `validation` | 2 |
| `(validation || infra.any || cluster.any || extended || pit.daily || pit.elemental || pit.harvester.daily) && !sanity && !stress && !airgap.pit` | `validation` | 2 |
| `(validation || recurring || proxy || ipv6 || dualstack || infra.rke2k3s) && !infra.any && !infra.aks && !infra.eks && !infra.gke && !stress && !sanity && !extended` | `validation` | 2 |
| `(validation || recurring || ipv6 || dualstack || infra.rke2k3s) && !infra.any && !infra.aks && !infra.eks && !infra.gke && !stress && !sanity && !extended` | `validation` | 2 |
| `validation || recurring || proxy || ipv6 || dualstack` | `validation` | 2 |
| `validation || recurring || proxy || ipv6 || dualstack || pit.weekly` | `validation` | 2 |
| `validation && airgap` | `validation,airgap` | 2 |
| `kdm` | `kdm` | 2 |
| `(validation || infra.rke2k3s || cluster.any || sanity || pit.daily || pit.elemental || pit.harvester.daily) && !stress && !extended && !airgap.pit` | `validation` | 2 |
| `validation || prime` | `validation` | 2 |
| `validation || ace` | `validation` | 2 |
| `validation || recurring || sanity || mixed` | `validation` | 2 |
| `validation || template` | `validation` | 2 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.10 && !2.11 && !2.12 && !2.13 && !2.14 && !2.15` | `validation` | 2 |
| `(validation || infra.any || cluster.any || stress) && !sanity && !extended && (2.8 || 2.9 || 2.10)` | `see expr` | 2 |
| `(validation || recurring) && !pit.daily && !pit.weekly && !pit.event && !pit.harvester.daily && !pit.elemental` | `validation` | 2 |
| `(validation || imported) && !pit.daily && !pit.weekly && !pit.event && !pit.harvester.daily && !pit.elemental` | `validation` | 2 |
| `!pit.daily && !pit.weekly && !pit.event && !pit.harvester.daily && !pit.elemental` | `(none)` | 2 |
| `(validation || infra.any || cluster.any || extended) && !stress && !2.8 && !2.9 && !2.10 && !2.11` | `validation` | 2 |
| `(none)` | `(none — runs with plain `go test`)` | 1 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.10 && !2.11 && !2.12 && !2.13 && !2.14` | `validation` | 1 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.8 && !2.9 && !2.10 && !2.11 && !2.15 && !2.16 && !2.17` | `validation` | 1 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.8 && !2.9 && !2.10 && !2.11 && !2.12 && !2.13 && !2.14` | `validation` | 1 |
| `(validation || infra.any || cluster.any || sanity) && !stress` | `validation` | 1 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.8 && !2.9 && !2.10 && !2.11 && !2.12 && !2.16` | `validation` | 1 |
| `(validation || recurring || proxy || ipv6 || dualstack || infra.rke2k3s || cluster.any || stress) && !infra.any && !infra.aks && !infra.eks && !infra.gke && !sanity && !extended` | `validation` | 1 |
| `(validation || recurring || proxy || ipv6 || dualstack || infra.rke2k3s || cluster.any || stress || pit.weekly || pit.elemental) && !infra.any && !infra.aks && !infra.eks && !infra.gke && !sanity && !extended` | `validation` | 1 |
| `(validation || windows || infra.rke2k3s || cluster.any || stress) && !infra.any && !infra.aks && !infra.eks && !infra.gke && !sanity && !extended` | `validation` | 1 |
| `(validation || infra.any || cluster.any || sanity || pit.daily || pit.elemental || pit.harvester.daily) && !stress && !extended && !2.15` | `validation` | 1 |
| `(2.8 || 2.9 || 2.10) && validation` | `see expr` | 1 |
| `(validation || infra.rke1 || cluster.any || stress || pit.daily || pit.elemental || pit.harvester.daily) && !infra.any && !infra.aks && !infra.eks && !infra.gke && !infra.rke2k3s && !sanity && !extended && !airgap.pit` | `validation` | 1 |
| `(validation || infra.rke1 || cluster.any || stress || pit.daily || pit.elemental) && !infra.any && !infra.aks && !infra.eks && !infra.gke && !infra.rke2k3s && !sanity && !extended` | `validation` | 1 |
| `!pit.daily && !pit.weekly && !pit.event && !pit.harvester.daily && !pit.elemental && !sanity && !extended && !stress && !2.8 && !2.9 && !2.10 && !2.11 && !2.12 && !2.13 && !2.14` | `(none)` | 1 |
| `!pit.daily && !pit.weekly && !pit.event && !pit.harvester.daily && !pit.elemental && !sanity && !extended && !2.8 && !2.9 && !2.10 && !2.11 && !2.12 && !2.13` | `(none)` | 1 |
| `(validation || infra.any || cluster.any || stress) && !sanity && !extended && !2.8 && !2.9 && !2.10 && !2.11 && !2.12 && !2.13` | `validation` | 1 |
| `(infra.any || cluster.any || sanity || validation || pit.weekly) && !stress && !extended` | `validation` | 1 |
| `(infra.rke2k3s || validation || recurring) && !infra.any && !infra.aks && !infra.eks && !infra.gke && !stress && !sanity && !extended` | `validation` | 1 |
| `(validation || recurring || infra.rke2k3s) && !infra.any && !infra.aks && !infra.eks && !infra.gke && !stress && !sanity && !extended` | `validation` | 1 |
| `(validation || sanity || pit.daily || pit.elemental || pit.harvester.daily) && !airgap.pit` | `validation` | 1 |
| `validation || harvester` | `validation` | 1 |
| `validation || recurring || pit.harvester.daily` | `validation` | 1 |
| `(validation || infra.any || cluster.any || extended) && !stress` | `validation` | 1 |
| `validation && !pit.daily && !pit.weekly && !pit.event` | `validation` | 1 |
| `(validation || infra.any || cluster.any || sanity || pit.event) && !stress && !extended` | `validation` | 1 |
| `(validation || infra.any || cluster.any || extended || pit.weekly) && !sanity && !stress` | `validation` | 1 |
| `(validation || infra.aks || extended) && !infra.any && !infra.eks && !infra.gke && !infra.rke2k3s && !cluster.any && !cluster.custom && !cluster.nodedriver && !sanity && !stress` | `validation` | 1 |
| `(validation || infra.eks || extended) && !infra.any && !infra.aks && !infra.gke && !infra.rke2k3s && !cluster.any && !cluster.custom && !cluster.nodedriver && !sanity && !stress` | `validation` | 1 |
| `(validation || infra.gke || extended) && !infra.any && !infra.aks && !infra.eks && !infra.rke2k3s && !cluster.any && !cluster.custom && !cluster.nodedriver && !sanity && !stress` | `validation` | 1 |
| `(validation || recurring || proxy || ipv6 || dualstack || infra.rke2k3s || cluster.custom || stress) && !infra.any && !infra.aks && !infra.eks && !infra.gke && !cluster.any && !cluster.nodedriver && !sanity && !extended` | `validation` | 1 |
| `(validation || recurring || proxy || ipv6 || dualstack || infra.rke2k3s || cluster.custom || stress || pit.weekly || pit.elemental) && !infra.any && !infra.aks && !infra.eks && !infra.gke && !cluster.any && !cluster.nodedriver && !sanity && !extended` | `validation` | 1 |
| `(validation || infra.any || cluster.k3s || sanity) && !stress && !extended` | `validation` | 1 |
| `!pit.daily && !pit.weekly && !pit.event && !pit.harvester.daily && validation` | `validation` | 1 |
| `rancherinstall` | `rancherinstall` | 1 |
| `prime` | `prime` | 1 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.8` | `validation` | 1 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.8 && !2.9 && !2.10 && !2.11 && !2.12 && !2.13 && !2.14 && !2.15` | `validation` | 1 |
| `validation || aks` | `validation` | 1 |
| `validation || eks` | `validation` | 1 |
| `validation || gke` | `validation` | 1 |
| `validation || recurring || os` | `validation` | 1 |
| `(validation || infra.any || cluster.any || sanity) && !stress && !extended && (2.8 || 2.9 || 2.10)` | `see expr` | 1 |
| `(validation || infra.any || cluster.any || extended) && !sanity && !stress && !2.8 && !2.9` | `validation` | 1 |
| `(validation || infra.any || cluster.any || stress) && !sanity && !extended && !2.8 && !2.9 && !2.10` | `validation` | 1 |
| `(validation || infra.any || cluster.any || extended) && !stress && !sanity && (2.8 || 2.9 || 2.10)` | `see expr` | 1 |
| `(validation || infra.any || cluster.any || sanity) && !stress && !extended && (2.9 || 2.10 || 2.11)` | `see expr` | 1 |
| `(validation || infra.any || cluster.any) && !stress && !sanity && !extended` | `validation` | 1 |
| `(validation || extended || infra.any || cluster.any) && !sanity && !stress && !pit.daily && !pit.weekly && !pit.event && !pit.harvester.daily && !pit.elemental` | `validation` | 1 |
| `(validation || extended || infra.any || cluster.any) && !sanity && !stress` | `validation` | 1 |
| `(validation || infra.rke2k3s || cluster.any || stress) && !infra.any && !infra.aks && !infra.eks && !infra.gke && !sanity && !extended` | `validation` | 1 |

Version gates in use (a file is excluded when that tag is passed): `2.8` (40 files), `2.9` (48 files), `2.10` (50 files), `2.11` (50 files), `2.12` (43 files), `2.13` (40 files), `2.14` (16 files), `2.15` (10 files), `2.16` (2 files), `2.17` (1 files).

## 8. Package defaults and placeholders

Defaults live in `defaults/<provider>.yaml` beside the tests and in the parent directory. Values marked `<required>` must be supplied by the user. Placeholders such as `<HB_AWS_VPC_ID>` are filled by CI or by AWS Secrets Manager.

| Defaults file | `<required>` values | Distinct `<…>` placeholders |
|---|---|---|
| `tests/validation/certificates/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType`, `awsMachineConfigs.awsMachineConfig.vpcId` …+2 | 0 |
| `tests/validation/deleting/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.vpcId`, `rancher.adminToken` …+1 | 0 |
| `tests/validation/encryptionkeyrotation/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType`, `awsMachineConfigs.awsMachineConfig.vpcId` …+2 | 0 |
| `tests/validation/hostedtenant/rbac/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName` …+10 | 0 |
| `tests/validation/kdm/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.instanceType`, `awsMachineConfigs.awsMachineConfig.rootSize`, `awsMachineConfigs.awsMachineConfig.sshUser` …+4 | 0 |
| `tests/validation/networking/connectivity/defaults/aws.yaml` | — | 0 |
| `tests/validation/nodescaling/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName` …+10 | 0 |
| `tests/validation/prime/autoscaling/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.rootSize`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType` …+1 | 0 |
| `tests/validation/prime/defaults/aws.yaml` | `prime.brand`, `prime.rancherVersion`, `prime.registry`, `rancher.adminToken`, `rancher.host` | 0 |
| `tests/validation/provisioning/airgap/defaults/aws.yaml` | `rancher.adminToken`, `rancher.host`, `terraform.airgapBastion` | 20 |
| `tests/validation/provisioning/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.defaultRegion`, `awsCredentials.secretKey`, `rancher.adminToken`, `rancher.host`, `terraform.standalone.k3sVersion` …+1 | 39 |
| `tests/validation/provisioning/defaults/vsphere.yaml` | `rancher.adminToken`, `rancher.host`, `terraform.standalone.k3sVersion`, `terraform.standalone.rke2Version` | 23 |
| `tests/validation/provisioning/dualstack/defaults/aws.yaml` | — | 21 |
| `tests/validation/provisioning/hosted/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.defaultRegion`, `awsCredentials.secretKey`, `eksClusterConfig.nodeGroups.nodegroupName` | 4 |
| `tests/validation/provisioning/hosted/defaults/azure.yaml` | `aksClusterConfig.dnsPrefix`, `aksClusterConfig.resourceGroup` | 5 |
| `tests/validation/provisioning/hosted/defaults/google.yaml` | `gkeClusterConfig.nodePools.name` | 8 |
| `tests/validation/provisioning/ipv6/defaults/aws.yaml` | — | 22 |
| `tests/validation/provisioning/k3s/defaults/aws.yaml` | — | 8 |
| `tests/validation/provisioning/os/defaults/aws.yaml` | `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.instanceType`, `awsMachineConfigs.awsMachineConfig.rootSize`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType`, `terraform.awsConfig.ami` …+6 | 3 |
| `tests/validation/provisioning/os/defaults/vsphere.yaml` | `terraform.vsphereConfig.cloneFrom`, `terraform.vsphereConfig.cpuCount`, `terraform.vsphereConfig.diskSize`, `terraform.vsphereConfig.guestID`, `terraform.vsphereConfig.memorySize`, `terraform.vsphereConfig.sshPassword` …+7 | 0 |
| `tests/validation/provisioning/proxy/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `rancher.adminToken`, `rancher.host`, `terraform.proxy.proxyBastion` | 21 |
| `tests/validation/provisioning/registries/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsSecretAccessKey`, `rancher.adminToken`, `rancher.host` …+3 | 17 |
| `tests/validation/provisioning/rke2/defaults/aws.yaml` | — | 8 |
| `tests/validation/recurring/infrastructure/setuprancher/airgap/defaults/aws.yaml` | `rancher.host`, `terraform.standalone.chartVersion`, `terraform.standalone.rancherTagVersion` | 38 |
| `tests/validation/recurring/infrastructure/setuprancher/dualstack/defaults/aws.yaml` | `rancher.host`, `terraform.standalone.chartVersion`, `terraform.standalone.rancherTagVersion` | 37 |
| `tests/validation/recurring/infrastructure/setuprancher/hosted/defaults/aws.yaml` | — | 28 |
| `tests/validation/recurring/infrastructure/setuprancher/hosted/defaults/azure.yaml` | `terraform.azureConfig.keyPath`, `terraform.azureConfig.resourceGroup` | 23 |
| `tests/validation/recurring/infrastructure/setuprancher/hosted/defaults/google.yaml` | `terraform.googleConfig.keyPath` | 25 |
| `tests/validation/recurring/infrastructure/setuprancher/ipv6/defaults/aws.yaml` | `rancher.host`, `terraform.standalone.chartVersion`, `terraform.standalone.rancherTagVersion` | 38 |
| `tests/validation/recurring/infrastructure/setuprancher/proxy/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `rancher.host`, `terraform.standalone.chartVersion`, `terraform.standalone.rancherHostname`, `terraform.standalone.rancherTagVersion` | 39 |
| `tests/validation/recurring/infrastructure/setuprancher/registry/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `rancher.host`, `terraform.standalone.chartVersion`, `terraform.standalone.rancherTagVersion`, `terraform.standalone.rke2Version` …+3 | 40 |
| `tests/validation/recurring/infrastructure/setuprancher/standard/defaults/aws.yaml` | `rancher.host`, `terraform.standalone.chartVersion`, `terraform.standalone.rancherTagVersion` | 36 |
| `tests/validation/recurring/infrastructure/upgraderancher/airgap/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `rancher.adminPassword`, `rancher.host`, `terraform.standalone.upgradedRancherChartVersion`, `terraform.standalone.upgradedRancherTagVersion` | 44 |
| `tests/validation/recurring/infrastructure/upgraderancher/dualstack/defaults/aws.yaml` | `rancher.host`, `terraform.standalone.upgradedRancherChartVersion`, `terraform.standalone.upgradedRancherTagVersion` | 43 |
| `tests/validation/recurring/infrastructure/upgraderancher/ipv6/defaults/aws.yaml` | `rancher.host`, `terraform.standalone.upgradedRancherChartVersion`, `terraform.standalone.upgradedRancherTagVersion` | 43 |
| `tests/validation/recurring/infrastructure/upgraderancher/postrelease/defaults/aws.yaml` | `rancher.host`, `terraform.standalone.upgradedRancherChartVersion`, `terraform.standalone.upgradedRancherTagVersion` | 45 |
| `tests/validation/recurring/infrastructure/upgraderancher/proxy/defaults/aws.yaml` | `rancher.host`, `terraform.standalone.upgradedRancherChartVersion`, `terraform.standalone.upgradedRancherTagVersion` | 47 |
| `tests/validation/recurring/infrastructure/upgraderancher/standard/defaults/aws.yaml` | `rancher.host`, `terraform.standalone.upgradedRancherChartVersion`, `terraform.standalone.upgradedRancherTagVersion` | 45 |
| `tests/validation/remotedialerproxy/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName` …+10 | 0 |
| `tests/validation/snapshot/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName` …+9 | 0 |
| `tests/validation/upgrade/defaults/aws.yaml` | `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName` …+9 | 0 |
| `tests/validation/workloads/defaults/defaults.yaml` | — | 0 |

Most common placeholders (across 42 files, 143 distinct): `HB_AWS_REGION`, `HB_AWS_ROOT_SIZE`, `HB_AWS_VOLUME_TYPE`, `HB_CNI`, `HB_SSH_PRIVATE_KEY_NAME`, `HB_AWS_VPC_ID`, `HB_LOGGING_LEVEL`, `HB_AWS_ZONE_LETTER`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `HB_PATH_TO_TFP_REPO`, `HB_TFP_SSH_PRIVATE_KEY_PATH`, `HB_AWS_SECURITY_GROUPS_PRIME`, `HB_AWS_SUBNET_ID`, `HB_AWS_SECURITY_GROUP_NAMES_PRIME`, `HB_CERT_MANAGER_VERSION`, `HB_RANCHER_ADMIN_PASSWORD`, `HB_AWS_OS_USER`, `HB_DEFAULT_AMI`, `HB_AWS_ROUTE_53_ZONE`, `HB_SSH_CONNECTION_TYPE`, `HB_SSH_TIMEOUT`, `HB_IP_ADDRESS_TYPE`, `HB_TARGET_TYPE`, `HB_HOSTNAME_PREFIX`.

## 9. Tests that change server state

These suites change shared Rancher state and so cannot be safely run in parallel with others or against a shared environment. They are detected from imports/calls to feature/setting helpers or restart/rollout logic. Not exhaustive.

| File | Effect |
|---|---|
| `auth/kubeconfigs/kubeconfigs_exttoken_test.go` | toggles feature flags, modifies Rancher settings |
| `auth/kubeconfigs/kubeconfigs_v3token_test.go` | toggles feature flags, modifies Rancher settings |
| `auth/lastlogin/last_login_test.go` | toggles feature flags |
| `auth/metaproxy/metaproxy_allowlist_test.go` | modifies Rancher settings |
| `auth/metaproxy/metaproxy_authorization_test.go` | modifies Rancher settings |
| `auth/metaproxy/metaproxy_cookie_test.go` | modifies Rancher settings |
| `auth/metaproxy/metaproxy_headers_test.go` | modifies Rancher settings |
| `auth/oidc/oidc_no_clients_test.go` | toggles feature flags |
| `auth/oidc/oidc_test.go` | toggles feature flags |
| `auth/provider/activedirectory/activedirectory_terraform_test.go` | toggles feature flags |
| `auth/provider/activedirectory/activedirectory_test.go` | toggles feature flags |
| `auth/provider/openldap/hide_local_auth_provider_test.go` | toggles feature flags |
| `auth/provider/openldap/openldap_terraform_test.go` | toggles feature flags |
| `auth/provider/openldap/openldap_test.go` | toggles feature flags |
| `auth/scim/scim_audit_log_test.go` | toggles feature flags, modifies Rancher settings, may restart Rancher/workloads |
| `auth/scim/scim_keycloaksaml_test.go` | toggles feature flags, modifies Rancher settings |
| `auth/scim/scim_keycloaksaml_username_test.go` | toggles feature flags, modifies Rancher settings |
| `auth/scim/scim_login_test.go` | toggles feature flags, modifies Rancher settings |
| `auth/scim/scim_multiprovider_test.go` | toggles feature flags, modifies Rancher settings |
| `auth/scim/scim_openldap_test.go` | toggles feature flags, modifies Rancher settings, may restart Rancher/workloads |
| `auth/scim/scim_prime_test.go` | toggles feature flags, modifies Rancher settings, may restart Rancher/workloads |
| `auth/scim/scim_security_test.go` | toggles feature flags, modifies Rancher settings, may restart Rancher/workloads |
| `auth/tokens/ext_token_test.go` | modifies Rancher settings |
| `auth/tokens/ext_token_watchlist_test.go` | modifies Rancher settings |
| `auth/tokens/legacy_token_manager_ext_compatibility_test.go` | modifies Rancher settings |
| `auth/tokens/ttl/additional_checks_ttl_test.go` | modifies Rancher settings, may restart Rancher/workloads |
| `auth/tokens/ttl/ext_token_ttl_test.go` | modifies Rancher settings |
| `auth/tokens/ttl/kubeconfig_token_ttl_test.go` | modifies Rancher settings |
| `auth/tokens/ttl/v3_token_ttl_test.go` | modifies Rancher settings |
| `auth/useractivity/useractivity_test.go` | modifies Rancher settings |
| `auth/userretention/userretention_delete_user_test.go` | toggles feature flags, modifies Rancher settings |
| `auth/userretention/userretention_disable_user_test.go` | toggles feature flags, modifies Rancher settings |
| `auth/userretention/userretention_settings_test.go` | toggles feature flags, modifies Rancher settings |
| `auth/users/principalids_immutability_test.go` | toggles feature flags |
| `auth/users/users_test.go` | toggles feature flags, modifies Rancher settings |
| `charts/deprecated_restrictedadmin_webhook_test.go` | toggles feature flags |
| `charts/webhook_auth_user_info_max_age_test.go` | modifies Rancher settings |
| `charts/backup_restore/backup_restore_test.go` | toggles feature flags |
| `cli/clai_test.go` | toggles feature flags |
| `fleet/provisioning/new_cluster_existing_gitrepo_test.go` | toggles feature flags |
| `fleet/provisioning/airgap/fleet_in_airgap_test.go` | toggles feature flags |
| `hostedtenant/rbac/hosted_tenant_rbac_test.go` | toggles feature flags |
| `observability/rbac/stackstate_rbac_test.go` | toggles feature flags |
| `provisioning/airgap/k3s_ace_test.go` | toggles feature flags |
| `provisioning/airgap/k3s_custom_test.go` | toggles feature flags |
| `provisioning/airgap/rke2_ace_test.go` | toggles feature flags |
| `provisioning/airgap/rke2_custom_test.go` | toggles feature flags |
| `provisioning/airgap/ui_offline_preferred_test.go` | toggles feature flags |
| `provisioning/registries/auth_registry_test.go` | toggles feature flags |
| `provisioning/registries/ecr_registry_test.go` | toggles feature flags |
| `provisioning/registries/global_registry_test.go` | toggles feature flags |
| `provisioning/registries/global_registry_wins_test.go` | toggles feature flags |
| `provisioning/registries/unauth_registry_test.go` | toggles feature flags |
| `provisioning/registries/unauth_registry_wins_test.go` | toggles feature flags |
| `rbac/deprecated_restrictedadmin_test.go` | toggles feature flags |
| `rbac/rbac_test.go` | toggles feature flags |
| `rbac/aggregatedclusterroles/aggregated_cluster_roles_cleanup_test.go` | toggles feature flags |
| `rbac/aggregatedclusterroles/aggregated_cluster_roles_crtb_test.go` | toggles feature flags |
| `rbac/aggregatedclusterroles/aggregated_cluster_roles_prtb_test.go` | toggles feature flags |
| `rbac/aggregatedclusterroles/cluster_scoped_rules_lifecycle_test.go` | toggles feature flags, may restart Rancher/workloads |
| `rbac/aggregatedclusterroles/cluster_scoped_rules_test.go` | toggles feature flags |
| `rbac/crtb/crtb_create_steve_test.go` | toggles feature flags |
| `rbac/globalroles/deprecated_restrictedadmin_role_test.go` | toggles feature flags, modifies Rancher settings |
| `rbac/globalroles/global_roles_test.go` | toggles feature flags |
| `rbac/globalroles/rbac_global_roles_test.go` | toggles feature flags |
| `rbac/globalroles/restrictedadmin_replacement_role_test.go` | toggles feature flags, modifies Rancher settings |
| `rbac/globalroles/standarduser_manage_users_test.go` | toggles feature flags |
| `rbac/globalrolesv2/globalroles_v2_test.go` | toggles feature flags |
| `rbac/globalrolesv2/globalroles_v2_webhook_test.go` | toggles feature flags |
| `rbac/globalrolesv2/namespacedrules_test.go` | toggles feature flags |
| `rbac/grb/grb_status_field_test.go` | toggles feature flags |
| `rbac/grb/grb_upn_test.go` | toggles feature flags |
| `rbac/psa/deprecated_restrictedadmin_test.go` | toggles feature flags |
| `rbac/psa/psa_test.go` | toggles feature flags |
| `rbac/snapshotrbac/deprecated_restrictedadmin_test.go` | toggles feature flags |
| `steve/vai/project_scoped_secret_duplicate_project_name_test.go` | toggles feature flags |
| `steve/vai/vai_state_test.go` | toggles feature flags |
| `steve/vai/vai_test.go` | toggles feature flags |
| `v2prov/encryption_key_rotation_test.go` | toggles feature flags |

README notes on state changes: the OIDC suite toggles the `oidc-provider` feature flag and restarts Rancher (restored on cleanup); the SCIM audit suite turns on audit logging at level 2, which restarts Rancher. Their READMEs say the original state is restored on teardown.

## 10. Per-package requirements

For each test package: documentation, then one row per test file. Columns:

- **Tests**: functions (suite methods are run through their `Test…Suite` entry point).
- **Profile**: from section 3.
- **Config keys**: keys loaded in the file or its package. *Via helpers*: keys loaded by directly imported helper packages (possibly provider-conditional).
- **Other**: env vars, binaries, libraries, services, state changes, README-required configuration.

### `actions/charts`

No README in this directory; parent README: [`tests/README.md`](../tests/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `action_diagnostics_test.go` | 18: `TestChartActionWithRetryCapturesStatusAndBody`, `TestChartActionWithRetryRecoversAfterTransientFailures`, `TestChartActionWithRetryBoundsHungAttempts` …+15 | `validation` | P2 | —<br>*via helpers:* `rancher` | uses: kubectl exec in cluster<br>svc: Longhorn chart/images; NeuVector chart/images |

### `actions/uiplugins`

No README in this directory; parent README: [`tests/README.md`](../tests/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `install_retry_test.go` | 1: `TestIsTransientInstallError` | `(none — runs with plain `go test`)` | P2 | —<br>*via helpers:* `rancher` | svc: Git repo (Fleet GitRepo) |

### `validation/auth/kubeapiauth`

README: [`tests/validation/auth/kubeapiauth/README.md`](../tests/validation/auth/kubeapiauth/README.md) · config blocks documented: `activeDirectory`, `activeDirectoryAuthInput`, `keycloakoidc`, `keycloaksaml`, `openLDAP`, `openLdapAuthInput`, `rancher`

Documented prerequisites:
- Ensure you have an existing downstream RKE2 or K3s cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.
- The suites enable the Authorized Cluster Endpoint themselves and restore it afterwards, so it does not have to be enabled beforehand.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `kubeapiauth_ace_test.go` | 13: `TestACELoginAsClusterOwner`, `TestACEResolvesTheRancherIdentity`, `TestACEHonoursTheRancherRole` …+10 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `kubeapiauth_authprovider_oidc_test.go` | 1: `TestACEAuthenticatesAKeycloakOIDCGroupMember` | `validation` | P2 | — | `rancher.clusterName` (existing cluster, per README)<br>svc: Keycloak server |
| `kubeapiauth_authprovider_test.go` | 4: `TestACEAuthenticatesAnOpenLDAPGroupMember`, `TestACEAuthenticatesAnActiveDirectoryGroupMember`, `TestACEAuthenticatesAKeycloakSAMLGroupMember` …+1 | `validation` | P2 | `activeDirectoryAuthInput`, `openLdapAuthInput`<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>svc: Active Directory server; Keycloak server; OpenLDAP server |
| `kubeapiauth_tokenreview_test.go` | 10: `TestTokenReviewAcceptsVersionOne`, `TestTokenReviewAcceptsVersionOneBeta`, `TestTokenReviewDefaultsAnAbsentVersion` …+7 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |

### `validation/auth/kubeconfigs`

README: [`tests/validation/auth/kubeconfigs/README.md`](../tests/validation/auth/kubeconfigs/README.md) · config blocks documented: `awsCredentials`, `awsMachineConfigs`, `clusterConfig`, `rancher`, `sshPath`

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `kubeconfigs_exttoken_test.go` | 23: `TestCreateKubeconfigForLocalCluster`, `TestCreateKubeconfigAsAdmin`, `TestCreateKubeconfigAsClusterOwner` …+20 | `validation` | P2 | `clusterConfig`<br>*via helpers:* `awsCredentials`, `awsMachineConfigs`, `azureMachineConfigs`, `capipnp`, `doMachineConfigs`, `externalNodes` …+6 | `rancher.clusterName` (existing cluster)<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>state: toggles feature flags, modifies Rancher settings<br>package defaults + Secrets Manager |
| `kubeconfigs_v3token_test.go` | 18: `TestCreateKubeconfigAsAdminWithV3Token`, `TestCreateKubeconfigAsClusterOwnerWithV3Token`, `TestCreateKubeconfigForAceClusterWithV3Token` …+15 | `validation` | P2 | `clusterConfig`<br>*via helpers:* `awsCredentials`, `awsMachineConfigs`, `azureMachineConfigs`, `capipnp`, `doMachineConfigs`, `externalNodes` …+6 | `rancher.clusterName` (existing cluster)<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>state: toggles feature flags, modifies Rancher settings<br>package defaults + Secrets Manager |
| `kubeconfigs_watchlist_test.go` | 2: `TestWatchListForKubeconfigs`, `TestKubeconfigWatchListTestSuite` | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |

### `validation/auth/lastlogin`

README: [`tests/validation/auth/lastlogin/README.md`](../tests/validation/auth/lastlogin/README.md)

Documented prerequisites:
- This test runs all the validations on a local cluster. This can be run on an rancher server without any downstream clusters.
- We need default admin password to be updated in the config below. Tests use the admin password to login to rancher as default admin.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `last_login_test.go` | 11: `TestLastLoginAdmin`, `TestLastLoginStandardUser`, `TestReLoginUpdatesLastLogin` …+8 | `validation` | P2 | `rancher.adminPassword`<br>*via helpers:* `rancher` | state: toggles feature flags |

### `validation/auth/metaproxy`

README: [`tests/validation/auth/metaproxy/README.md`](../tests/validation/auth/metaproxy/README.md) · config blocks documented: `metaProxyInput`, `rancher`

Documented prerequisites:
- Ensure you have an echo host that answers with the request headers it received, as JSON under a `headers` key. The suites fail and say so when `metaProxyInput.echoHost` is not set or the host does not reflect the headers it is sent.
- Ensure the echo host is reachable from the Rancher pod. The suites add it to the `whitelist-domain` setting themselves and restore the original value afterwards, so it does not have to be allow listed beforehand.
- Prefer an echo host you control, and a throwaway admin token. The suites send the caller's own credentials through the proxy on purpose, to check that the proxy does not pass them on.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `metaproxy_allowlist_test.go` | 6: `TestHostNotOnAllowListIsRefused`, `TestAllowListedHostIsUnaffected`, `TestHostOutsideEveryProxyEndpointIsRefused` …+3 | `validation` | P2 | —<br>*via helpers:* `alibabaCredentials`, `awsCredentials`, `azureCredentials`, `digitalOceanCredentials`, `googleCredentials`, `harvesterCredentials` …+4 | uses: cloud credentials<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>state: modifies Rancher settings |
| `metaproxy_authorization_test.go` | 9: `TestBearerTokenIsNotForwardedWithoutSigner`, `TestBasicTokenIsNotForwardedWithoutSigner`, `TestCredentialHeaderCaseVariantsAreRefused` …+6 | `validation` | P2 | —<br>*via helpers:* `alibabaCredentials`, `awsCredentials`, `azureCredentials`, `digitalOceanCredentials`, `googleCredentials`, `harvesterCredentials` …+4 | uses: cloud credentials<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>state: modifies Rancher settings |
| `metaproxy_cookie_test.go` | 13: `TestSessionCookieIsNotForwardedOnBearerSignerPath`, `TestSessionCookieIsNotForwardedOnBasicSignerPath`, `TestSessionCookieIsNotForwardedOnDigestSignerPath` …+10 | `validation` | P2 | —<br>*via helpers:* `alibabaCredentials`, `awsCredentials`, `azureCredentials`, `digitalOceanCredentials`, `googleCredentials`, `harvesterCredentials` …+4 | uses: cloud credentials<br>svc: vSphere<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>state: modifies Rancher settings |
| `metaproxy_headers_test.go` | 5: `TestBenignHeadersAreForwarded`, `TestRequestBodyIsForwarded`, `TestRefusedHeadersAreNotForwarded` …+2 | `validation` | P2 | —<br>*via helpers:* `alibabaCredentials`, `awsCredentials`, `azureCredentials`, `digitalOceanCredentials`, `googleCredentials`, `harvesterCredentials` …+4 | uses: cloud credentials<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>state: modifies Rancher settings |

### `validation/auth/oidc`

README: [`tests/validation/auth/oidc/README.md`](../tests/validation/auth/oidc/README.md) · config blocks documented: `oidc`, `rancher`

Documented prerequisites:
- Rancher v2.14.0 or later
- An existing cluster that the user has access to
- The `server-url` setting must be set on the Rancher install. The OIDC issuer is derived from it, so an

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `oidc_no_clients_test.go` | 11: `TestDiscoveryReturns200WithNoOIDCClients`, `TestJWKSReturns200WithNoOIDCClients`, `TestPublicEndpointsSetSecurityHeadersWithNoOIDCClients` …+8 | `validation` | P2 | `oidc`, `rancher.adminPassword`<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster, per README)<br>env: `RANCHER_CLIENT_DEBUG`<br>state: toggles feature flags |
| `oidc_test.go` | 23: `TestDiscoveryWellKnownEndpointReturns200`, `TestDiscoveryContainsRequiredRFC8414Fields`, `TestDiscoveryContainsMCPRequiredFields` …+20 | `validation` | P2 | `oidc`, `rancher.adminPassword`<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster, per README)<br>state: toggles feature flags |

### `validation/auth/provider/activedirectory`

README: [`tests/validation/auth/provider/activedirectory/README.md`](../tests/validation/auth/provider/activedirectory/README.md) · config blocks documented: `activeDirectory`, `activeDirectoryAuthInput`, `rancher`, `terraform`

Documented prerequisites:
- Active Directory must be configured in your Rancher instance
- AD server must have nested group support enabled
- Test users and groups must exist in your AD directory with the following hierarchy:

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `activedirectory_terraform_test.go` | 4: `TestActiveDirectoryTerraformEnableProvider`, `TestActiveDirectoryTerraformDisableProvider`, `TestActiveDirectoryTerraformDestroyProvider` …+1 | `validation` | P3 | `activeDirectoryAuthInput`<br>*via helpers:* `rancher`, `terraform`, `terratest` | `rancher.clusterName` (existing cluster)<br>env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Active Directory server; Terraform<br>state: toggles feature flags<br>package defaults |
| `activedirectory_test.go` | 26: `TestActiveDirectoryEnableProvider`, `TestActiveDirectoryEnableRequiresExplicitAccessMode`, `TestActiveDirectoryEnableIntoRestrictedAccessModeIsRejected` …+23 | `validation` | P2 | `activeDirectoryAuthInput`<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>svc: Active Directory server<br>state: toggles feature flags |

### `validation/auth/provider/genericsamlkeycloak`

README: [`tests/validation/auth/provider/genericsamlkeycloak/README.md`](../tests/validation/auth/provider/genericsamlkeycloak/README.md) · config blocks documented: `genericsaml`, `keycloaksaml`, `rancher`

Documented prerequisites:
- A reachable Keycloak server and an account that can administer the target realm
- Rancher reachable at the address in `rancher.host`, because that is the address Keycloak issues assertions for

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `genericsaml_keycloak_test.go` | 42: `TestGenericSAMLKeycloakEnableProvider`, `TestGenericSAMLKeycloakDisableAndReenableProvider`, `TestGenericSAMLKeycloakAdminLogin` …+39 | `validation` | P2 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: Keycloak server (admin API)<br>svc: Keycloak server |

### `validation/auth/provider/keycloakoidc`

README: [`tests/validation/auth/provider/keycloakoidc/README.md`](../tests/validation/auth/provider/keycloakoidc/README.md) · config blocks documented: `keycloakoidc`, `rancher`

Documented prerequisites:
- A reachable Keycloak server and an account that can administer the target realm
- Rancher reachable at the address in `rancher.host`, because that is the address Keycloak redirects back to

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `keycloakoidc_terraform_test.go` | 4: `TestKeycloakOIDCTerraformEnableProvider`, `TestKeycloakOIDCTerraformDisableProvider`, `TestKeycloakOIDCTerraformDestroyProvider` …+1 | `validation` | P3 | —<br>*via helpers:* `rancher`, `terraform`, `terratest` | `rancher.clusterName` (existing cluster)<br>env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: Keycloak server (admin API); Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Keycloak server; Terraform<br>package defaults |
| `keycloakoidc_test.go` | 33: `TestKeycloakOIDCEnableProvider`, `TestKeycloakOIDCDisableAndReenableProvider`, `TestKeycloakOIDCConfigureTestReturnsAuthorizationRequest` …+30 | `validation` | P2 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: Keycloak server (admin API)<br>svc: Keycloak server |

### `validation/auth/provider/keycloaksaml`

README: [`tests/validation/auth/provider/keycloaksaml/README.md`](../tests/validation/auth/provider/keycloaksaml/README.md) · config blocks documented: `keycloaksaml`, `rancher`, `terraform`

Documented prerequisites:
- A reachable Keycloak server and an account that can administer the target realm
- Rancher reachable at the address in `rancher.host`, because that is the address Keycloak issues assertions for

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `keycloaksaml_terraform_test.go` | 4: `TestKeycloakSAMLTerraformEnableProvider`, `TestKeycloakSAMLTerraformDisableProvider`, `TestKeycloakSAMLTerraformDestroyProvider` …+1 | `validation` | P3 | —<br>*via helpers:* `rancher`, `terraform`, `terratest` | `rancher.clusterName` (existing cluster)<br>env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: Keycloak server (admin API); Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Keycloak server; Terraform<br>package defaults |
| `keycloaksaml_test.go` | 32: `TestKeycloakSAMLEnableProvider`, `TestKeycloakSAMLDisableAndReenableProvider`, `TestKeycloakSAMLAdminLogin` …+29 | `validation` | P2 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: Keycloak server (admin API)<br>svc: Keycloak server |

### `validation/auth/provider/openldap`

README: [`tests/validation/auth/provider/openldap/README.md`](../tests/validation/auth/provider/openldap/README.md) · config blocks documented: `openLDAP`, `openLdapAuthInput`, `rancher`, `terraform`

Documented prerequisites:
- OpenLDAP must be configured in your Rancher instance
- LDAP server must have nested group support enabled
- Test users and groups must exist in your LDAP directory with the following hierarchy:

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `hide_local_auth_provider_test.go` | 6: `TestHideLocalAuthEnabledWithOpenLDAP`, `TestHideLocalAuthEnabledWithNoExternalAuthEnabled`, `TestUserWithoutManageUsersCannotEditExistingLocalUserWhileHideLocalAuthProviderIsEnabled` …+3 | `validation` | P2 | `openLdapAuthInput`<br>*via helpers:* `rancher` | svc: OpenLDAP server<br>state: toggles feature flags |
| `openldap_terraform_test.go` | 4: `TestOpenLDAPTerraformEnableProvider`, `TestOpenLDAPTerraformDisableProvider`, `TestOpenLDAPTerraformDestroyProvider` …+1 | `validation` | P3 | `openLdapAuthInput`<br>*via helpers:* `rancher`, `terraform`, `terratest` | `rancher.clusterName` (existing cluster)<br>env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: OpenLDAP server; Terraform<br>state: toggles feature flags<br>package defaults |
| `openldap_test.go` | 26: `TestOpenLDAPEnableProvider`, `TestOpenLDAPEnableRequiresExplicitAccessMode`, `TestOpenLDAPEnableIntoRestrictedAccessModeIsRejected` …+23 | `validation` | P2 | `openLdapAuthInput`<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>svc: OpenLDAP server<br>state: toggles feature flags |

### `validation/auth/scim`

README: [`tests/validation/auth/scim/README.md`](../tests/validation/auth/scim/README.md) · config blocks documented: `openLDAP`, `openLdapAuthInput`, `rancher`, `scimInput`

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.
- Ensure OpenLDAP is configured in your Rancher instance. For full OpenLDAP configuration details see the OpenLDAP auth provider README.
- Ensure at least two OpenLDAP users are listed under `openLdapAuthInput`, because the login suite signs both of them in.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `scim_audit_log_test.go` | 24: `TestSCIMAuditEntryNamesProviderAndToken`, `TestSCIMAuditRecordsRequestBody`, `TestSCIMAuditRedactsSensitivePatchValues` …+21 | `validation` | P2 | —<br>*via helpers:* `rancher`, `scimInput` | `rancher.clusterName` (existing cluster, per README)<br>svc: OpenLDAP server<br>state: toggles feature flags, modifies Rancher settings, may restart Rancher/workloads |
| `scim_keycloaksaml_test.go` | 5: `TestSCIMKeycloakLoginKeepsSCIMGroupsWithEmptyGroupsField`, `TestSCIMKeycloakRemovingGroupMemberRevokesAccessWithEmptyGroupsField`, `TestSCIMKeycloakUserKeepsExternalIDAfterLogin` …+2 | `validation` | P2 | —<br>*via helpers:* `rancher`, `scimInput` | `rancher.clusterName` (existing cluster)<br>svc: Keycloak server<br>state: toggles feature flags, modifies Rancher settings |
| `scim_keycloaksaml_username_test.go` | 2: `TestSCIMKeycloakUserNameSurvivesLoginWhenLoginNameDiffers`, `TestSCIMKeycloakUserNameFieldSuite` | `validation` | P2 | —<br>*via helpers:* `rancher`, `scimInput` | `rancher.clusterName` (existing cluster, per README)<br>svc: Keycloak server<br>state: toggles feature flags, modifies Rancher settings |
| `scim_login_test.go` | 12: `TestSCIMUserKeepsExternalIDAfterLogin`, `TestSCIMCreateWritesEmptyEmailWithoutPrimaryEmail`, `TestSCIMFilterByExternalIDAfterLogin` …+9 | `validation` | P2 | `openLdapAuthInput`<br>*via helpers:* `rancher`, `scimInput` | `rancher.clusterName` (existing cluster, per README)<br>svc: OpenLDAP server<br>state: toggles feature flags, modifies Rancher settings |
| `scim_multiprovider_test.go` | 5: `TestSCIMProviderCannotReachAnotherProviderUserByID`, `TestSCIMProviderListExcludesAnotherProviderUser`, `TestSCIMProviderCannotReachAnotherProviderGroupByID` …+2 | `validation` | P2 | —<br>*via helpers:* `rancher`, `scimInput` | `rancher.clusterName` (existing cluster, per README)<br>svc: Keycloak server; OpenLDAP server<br>state: toggles feature flags, modifies Rancher settings |
| `scim_openldap_test.go` | 105: `TestSCIMFeatureFlagEnabled`, `TestSCIMTokenSecretExistsInKubeAPI`, `TestSCIMZFeatureFlagDisableAndReenableEndpoint` …+102 | `validation` | P2 | `openLdapAuthInput`<br>*via helpers:* `rancher`, `scimInput` | `rancher.clusterName` (existing cluster)<br>env: `RANCHER_CLIENT_DEBUG`<br>svc: OpenLDAP server<br>state: toggles feature flags, modifies Rancher settings, may restart Rancher/workloads |
| `scim_prime_test.go` | 10: `TestSCIMFeatureIsRegisteredAsPrime`, `TestSCIMFeatureMatchesPrimeReferenceFeature`, `TestSCIMFeatureValueResolvesToBuildType` …+7 | `validation` | P2 | —<br>*via helpers:* `rancher`, `scimInput` | `rancher.clusterName` (existing cluster, per README)<br>svc: OpenLDAP server<br>state: toggles feature flags, modifies Rancher settings, may restart Rancher/workloads |
| `scim_security_test.go` | 30: `TestSCIMTokenInGlobalDataNamespaceIsRejected`, `TestSCIMTokenInTokenNamespaceAuthenticates`, `TestSCIMStandardUserCannotCreateTokenSecret` …+27 | `validation` | P2 | —<br>*via helpers:* `rancher`, `scimInput` | `rancher.clusterName` (existing cluster)<br>svc: OpenLDAP server<br>state: toggles feature flags, modifies Rancher settings, may restart Rancher/workloads |

### `validation/auth/tokens`

README: [`tests/validation/auth/tokens/README.md`](../tests/validation/auth/tokens/README.md) · config blocks documented: `rancher`

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `ext_token_test.go` | 28: `TestCreateExtTokenAsAdminUser`, `TestCreateExtTokenAsStandardUser`, `TestCreateExtTokenAsBaseUser` …+25 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: modifies Rancher settings |
| `ext_token_watchlist_test.go` | 2: `TestWatchListForExtTokens`, `TestExtTokenWatchListTestSuite` | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster, per README)<br>state: modifies Rancher settings |
| `legacy_token_manager_ext_compatibility_test.go` | 3: `TestAuthenticateWithLegacyTokenManagerUsingExtToken`, `TestDeleteLegacyTokenUsingExtToken`, `TestLegacyTokenManagerExtTokenCompatibilityTest` | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster, per README)<br>state: modifies Rancher settings |
| `token_test.go` | 2: `TestPatchToken`, `TestTokenTestSuite` | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster, per README) |

### `validation/auth/tokens/ttl`

README: [`tests/validation/auth/tokens/ttl/README.md`](../tests/validation/auth/tokens/ttl/README.md) · config blocks documented: `rancher`

Documented prerequisites:
- Ensure you have access to an existing cluster.
- These tests can be run on a Rancher server without any downstream clusters.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `additional_checks_ttl_test.go` | 14: `TestNegativeTTLOnGeneralTokens`, `TestTokenStopsWorkingAfterExpiry`, `TestSessionTokensAreNotAffected` …+11 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster, per README)<br>uses: kubectl exec in cluster<br>state: modifies Rancher settings, may restart Rancher/workloads |
| `ext_token_ttl_test.go` | 18: `TestDefaultTTLAppliesToNewToken`, `TestExplicitTTLBelowMaxRespected`, `TestExplicitTTLExceedingMaxCapped` …+15 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster, per README)<br>state: modifies Rancher settings |
| `kubeconfig_token_ttl_test.go` | 35: `TestKubeconfigDefaultTTLAppliesToNewToken`, `TestKubeconfigExplicitTTLBelowMaxRespected`, `TestExplicitTTLExceedingMaxRejected` …+32 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster, per README)<br>state: modifies Rancher settings |
| `v3_token_ttl_test.go` | 14: `TestV3DefaultTTLAppliesToNewToken`, `TestV3ExplicitTTLBelowMaxRespected`, `TestV3ExplicitTTLExceedingMaxCapped` …+11 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster, per README)<br>state: modifies Rancher settings |

### `validation/auth/useractivity`

README: [`tests/validation/auth/useractivity/README.md`](../tests/validation/auth/useractivity/README.md) · config blocks documented: `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `useractivity_test.go` | 6: `TestGetUserActivity`, `TestUserActivityIdleSessionTimeout`, `TestUserActivitySessionTokenExpired` …+3 | `validation` | P0 | —<br>*via helpers:* `rancher` | state: modifies Rancher settings |

### `validation/auth/userretention`

README: [`tests/validation/auth/userretention/README.md`](../tests/validation/auth/userretention/README.md)

Documented prerequisites:
- The tests are designed to be executed on a local cluster. They can be run on a Rancher server without any downstream clusters.
- Update the default admin password in the configuration file. The tests rely on the admin password to authenticate and perform actions as the default admin user in Rancher.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `userretention_delete_user_test.go` | 6: `TestDefaultAdminUserIsNotDeleted`, `TestAdminUserGetDeleted`, `TestStandardUserGetDeleted` …+3 | `validation` | P2 | `rancher.adminPassword`<br>*via helpers:* `rancher` | state: toggles feature flags, modifies Rancher settings |
| `userretention_disable_user_test.go` | 8: `TestDefaultAdminUserIsNotDisabled`, `TestAdminUserGetDisabled`, `TestStandardUserGetDisabled` …+5 | `validation` | P2 | `rancher.adminPassword`<br>*via helpers:* `rancher` | state: toggles feature flags, modifies Rancher settings |
| `userretention_settings_test.go` | 12: `TestUpdateSettingsForDisableInactiveUserAfterWithPositiveInputValues`, `TestUpdateSettingsForDisableInactiveUserAfterWithNegativeInputValues`, `TestUpdateSettingsForDeleteInactiveUserAfterWithPositiveInputValues` …+9 | `validation` | P2 | `rancher.adminPassword`<br>*via helpers:* `rancher` | state: toggles feature flags, modifies Rancher settings |

### `validation/auth/users`

README: [`tests/validation/auth/users/README.md`](../tests/validation/auth/users/README.md) · config blocks documented: `rancher`

Documented prerequisites:
- Ensure you have access to an existing cluster.
- These tests can be run on a Rancher server without any downstream clusters.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `principalids_immutability_test.go` | 15: `TestLocalUserCreationSetsLocalPrincipal`, `TestPrincipalIDsCannotBeMutatedViaNormanAPI`, `TestPrincipalIDsCannotBeMutatedViaPublicAPI` …+12 | `validation` | P2 | `openLdapAuthInput`<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster, per README)<br>svc: OpenLDAP server<br>state: toggles feature flags |
| `users_test.go` | 40: `TestCreateUserAsAdmin`, `TestCreateUserWithManageUsersRole`, `TestStandardUserCannotCreateUser` …+37 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster, per README)<br>state: toggles feature flags, modifies Rancher settings |

### `validation/certificates/capipnp/k3s`

README: [`tests/validation/certificates/capipnp/k3s/README.md`](../tests/validation/certificates/capipnp/k3s/README.md) · config blocks documented: `capipnp`, `logging`, `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `cert_rotation_test.go` | 1: `TestCAPIPnPCertRotation` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config (with IPv6 settings); Machine Config |

### `validation/certificates/capipnp/rke2`

README: [`tests/validation/certificates/capipnp/rke2/README.md`](../tests/validation/certificates/capipnp/rke2/README.md) · config blocks documented: `capipnp`, `logging`, `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `cert_rotation_test.go` | 1: `TestCAPIPnPCertRotation` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config (with IPv6 settings); Machine Config |

### `validation/certificates`

README: [`tests/validation/certificates/README.md`](../tests/validation/certificates/README.md)

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType`, `awsMachineConfigs.awsMachineConfig.vpcId`, `rancher.adminToken`, `rancher.host`; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `cert_test.go` | 13: `TestCertificateScopes`, `TestMultipleCertificateTypes`, `TestUpdateCertificate` …+10 | `validation` | P3 | `clusterConfig`, `logging`, `rancher`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `sshPath`, `terraform`, `terratest` | `rancher.clusterName` (existing cluster)<br>uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager |

### `validation/certificates/k3s`

README: [`tests/validation/certificates/k3s/README.md`](../tests/validation/certificates/k3s/README.md) · config blocks documented: `logging`, `rancher`, `terraform`

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType`, `awsMachineConfigs.awsMachineConfig.vpcId`, `rancher.adminToken`, `rancher.host`; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `cert_rotation_import_test.go` | 1: `TestCertRotationImported` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `cert_rotation_test.go` | 1: `TestCertRotation` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/certificates/rke2`

README: [`tests/validation/certificates/rke2/README.md`](../tests/validation/certificates/rke2/README.md) · config blocks documented: `logging`, `rancher`, `terraform`

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType`, `awsMachineConfigs.awsMachineConfig.vpcId`, `rancher.adminToken`, `rancher.host`; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `cert_rotation_import_test.go` | 1: `TestCertRotationImported` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `cert_rotation_test.go` | 1: `TestCertRotation` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config (with IPv6 settings); Machine Config |
| `cert_rotation_wins_test.go` | 1: `TestCertRotationWindows` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config (with windows worker nodes); Machine Config |

### `validation/charts`

README: [`tests/validation/charts/README.md`](../tests/validation/charts/README.md) · config blocks documented: `monitoringTest`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `alerting_test.go` | 2: `TestAlertingInstallation`, `TestAlertingTestSuite` | `validation` | P2 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: kubectl exec in cluster<br>svc: NeuVector chart/images |
| `cis_benchmark_test.go` | 2: `TestCISBenchmarkInstallation`, `TestCisBenchmarkTestSuite` | `validation` | P2 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: kubectl exec in cluster<br>svc: NeuVector chart/images |
| `deprecated_restrictedadmin_webhook_test.go` | 2: `TestWebhookEscalationCheck`, `TestWebhookRATestSuite` | `see expr` | P2 | —<br>*via helpers:* `rancher` | uses: kubectl exec in cluster<br>svc: NeuVector chart/images<br>state: toggles feature flags |
| `gatekeeper_test.go` | 3: `TestGatekeeperChart`, `TestUpgradeGatekeeperChart`, `TestGateKeeperTestSuite` | `validation` | P2 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: kubectl exec in cluster<br>svc: NeuVector chart/images |
| `gatekeeperallowednamespaces_test.go` | 1: `TestGateKeeperAllowedNamespaces` | `validation` | P2 | —<br>*via helpers:* `rancher` | uses: environment flag (config key `environmentFlag`); kubectl exec in cluster<br>svc: NeuVector chart/images |
| `gatekeeperallowednamespacespostupgrade_test.go` | 1: `TestGateKeeperAllowedNamespacesPostUpgrade` | `validation` | P2 | —<br>*via helpers:* `rancher` | uses: environment flag (config key `environmentFlag`); kubectl exec in cluster<br>svc: NeuVector chart/images |
| `installations_test.go` | 5: `TestInstallMonitoringChart`, `TestInstallAlertingChart`, `TestInstallLoggingChart` …+2 | `validation` | P2 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: kubectl exec in cluster<br>svc: NeuVector chart/images |
| `istio_test.go` | 3: `TestIstioChart`, `TestUpgradeIstioChart`, `TestIstioTestSuite` | `validation` | P2 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: kubectl exec in cluster<br>svc: NeuVector chart/images |
| `logging_test.go` | 2: `TestLoggingInstallation`, `TestLoggingTestSuite` | `validation` | P2 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: kubectl exec in cluster<br>svc: Longhorn chart/images; NeuVector chart/images |
| `monitoring_test.go` | 3: `TestMonitoringChart`, `TestUpgradeMonitoringChart`, `TestMonitoringTestSuite` | `validation` | P2 | `monitoringTest`<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: kubectl exec in cluster<br>svc: NeuVector chart/images |
| `neuvector_test.go` | 2: `TestNeuVectorChartInstallation`, `TestNeuVectorTestSuite` | `validation` | P2 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: kubectl exec in cluster<br>svc: NeuVector chart/images |
| `webhook_auth_user_info_max_age_test.go` | 3: `TestAuthUserInfoMaxAgeSecondsOnCreate`, `TestAuthUserInfoMaxAgeSecondsOnUpdate`, `TestWebhookAuthUserInfoMaxAgeTestSuite` | `(none)` | P2 | —<br>*via helpers:* `rancher` | uses: kubectl exec in cluster<br>svc: NeuVector chart/images<br>state: modifies Rancher settings |
| `webhook_deployment_customization_test.go` | 2: `TestWebhookDeploymentCustomization`, `TestWebhookDeploymentCustomizationTestSuite` | `(none)` | P2 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: kubectl exec in cluster<br>svc: NeuVector chart/images |
| `webhook_security_settings_test.go` | 2: `TestWebhookSecuritySettings`, `TestWebhookSecuritySettingsTestSuite` | `validation` | P2 | —<br>*via helpers:* `rancher` | uses: kubectl exec in cluster<br>svc: NeuVector chart/images |
| `webhook_test.go` | 2: `TestWebhookChart`, `TestWebhookTestSuite` | `validation` | P2 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: kubectl exec in cluster<br>svc: NeuVector chart/images |

### `validation/charts/appco`

README: [`tests/validation/charts/appco/README.md`](../tests/validation/charts/appco/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `istio_test.go` | 8: `TestSideCarInstallation`, `TestAmbientInstallation`, `TestGatewayStandaloneInstallation` …+5 | `validation` | P2 | —<br>*via helpers:* `gitRepo`, `rancher` | `rancher.clusterName` (existing cluster)<br>env: `APPCO_ACCESS_TOKEN`, `APPCO_USERNAME`<br>uses: kubectl exec in cluster<br>svc: Git repo (Fleet GitRepo); SUSE AppCo registry creds |

### `validation/charts/backup_restore`

README: [`tests/validation/charts/backup_restore/README.md`](../tests/validation/charts/backup_restore/README.md)

Documented prerequisites:
- All tests require configs pulled in from the backupRestoreInput, provisioningInput, awsEC2Configs, and sshPath parameters.
- The tests provision custom clusters, so you will need to provide custom cluster configs for the tests to run properly.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `backup_restore_test.go` | 2: `TestS3InPlaceRestore`, `TestBackupTestSuite` | `validation` | P3 | `backupRestoreInput`, `awsEC2Configs`, `provisioningInput`<br>*via helpers:* `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath`, `terraform` | uses: AWS SDK (live AWS API access); AWS EC2 API (live AWS access)<br>svc: S3 / S3-compatible bucket<br>state: toggles feature flags |

### `validation/cli`

README: [`tests/validation/cli/README.md`](../tests/validation/cli/README.md) · config blocks documented: `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `clai_test.go` | 7: `TestSchemaAndConfiguration`, `TestAuthentication`, `TestReadCommands` …+4 | `validation` | P2 | `rancher` | `rancher.clusterName` (existing cluster)<br>bin: `rancher`, `sh`<br>uses: `rancher` CLI binary on PATH<br>state: toggles feature flags |
| `cli_test.go` | 3: `TestNamespaces`, `TestProjects`, `TestCLITestSuite` | `validation` | P0 | —<br>*via helpers:* `rancher` | uses: `rancher` CLI binary on PATH |

### `validation/configmaps`

No README in this directory; parent README: [`tests/README.md`](../tests/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `generatedfields_test.go` | 2: `TestSteveGeneratedFields`, `TestConfigMapTestSuite` | `validation` | P0 | —<br>*via helpers:* `rancher` | — |

### `validation/deleting/capipnp/k3s`

README: [`tests/validation/deleting/capipnp/k3s/README.md`](../tests/validation/deleting/capipnp/k3s/README.md) · config blocks documented: `capipnp`, `logging`, `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `delete_cluster_test.go` | 1: `TestDeletingCAPIPnPCluster` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `delete_init_machine_test.go` | 1: `TestDeleteInitCAPIPnPMachine` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `delete_machine_test.go` | 1: `TestDeleteMachine` | `validation` | P2 | —<br>*via helpers:* `awsCredentials`, `awsMachineConfigs`, `azureMachineConfigs`, `capipnp`, `clusterConfig`, `doMachineConfigs` …+8 | `rancher.clusterName` (existing cluster)<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>package defaults + Secrets Manager |

### `validation/deleting/capipnp/rke2`

README: [`tests/validation/deleting/capipnp/rke2/README.md`](../tests/validation/deleting/capipnp/rke2/README.md) · config blocks documented: `capipnp`, `logging`, `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `delete_cluster_test.go` | 1: `TestDeletingCAPIPnPCluster` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `delete_init_machine_test.go` | 1: `TestDeleteInitCAPIPnPMachine` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `delete_machine_test.go` | 1: `TestDeleteMachine` | `validation` | P2 | —<br>*via helpers:* `awsCredentials`, `awsMachineConfigs`, `azureMachineConfigs`, `capipnp`, `clusterConfig`, `doMachineConfigs` …+8 | `rancher.clusterName` (existing cluster)<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>package defaults + Secrets Manager |

### `validation/deleting/k3s`

README: [`tests/validation/deleting/k3s/README.md`](../tests/validation/deleting/k3s/README.md) · config blocks documented: `logging`, `rancher`

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.vpcId`, `rancher.adminToken`, `rancher.host`; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `delete_cluster_test.go` | 1: `TestDeletingCluster` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `delete_init_machine_test.go` | 1: `TestDeleteInitMachine` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `delete_machine_test.go` | 1: `TestDeleteMachine` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsMachineConfigs`, `azureMachineConfigs`, `capipnp`, `clusterConfig`, `doMachineConfigs` …+8 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/deleting/rke2`

README: [`tests/validation/deleting/rke2/README.md`](../tests/validation/deleting/rke2/README.md) · config blocks documented: `logging`, `rancher`

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.vpcId`, `rancher.adminToken`, `rancher.host`; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `delete_cluster_test.go` | 1: `TestDeletingCluster` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `delete_init_machine_test.go` | 1: `TestDeleteInitMachine` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `delete_machine_test.go` | 1: `TestDeleteMachine` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsMachineConfigs`, `azureMachineConfigs`, `capipnp`, `clusterConfig`, `doMachineConfigs` …+8 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/encryptionkeyrotation/capipnp/k3s`

README: [`tests/validation/encryptionkeyrotation/capipnp/k3s/README.md`](../tests/validation/encryptionkeyrotation/capipnp/k3s/README.md) · config blocks documented: `capipnp`, `logging`, `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `encryption_key_rotation_test.go` | 1: `TestCAPIPnPEncryptionKeyRotation` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/encryptionkeyrotation/capipnp/rke2`

README: [`tests/validation/encryptionkeyrotation/capipnp/rke2/README.md`](../tests/validation/encryptionkeyrotation/capipnp/rke2/README.md) · config blocks documented: `capipnp`, `logging`, `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `encryption_key_rotation_test.go` | 1: `TestCAPIPnPEncryptionKeyRotation` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/encryptionkeyrotation/k3s`

README: [`tests/validation/encryptionkeyrotation/k3s/README.md`](../tests/validation/encryptionkeyrotation/k3s/README.md) · config blocks documented: `logging`, `rancher`, `terraform`

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType`, `awsMachineConfigs.awsMachineConfig.vpcId`, `rancher.adminToken`, `rancher.host`; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `encryption_key_rotation_import_test.go` | 1: `TestEncryptionKeyRotationImported` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+3 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Terraform Config |
| `encryption_key_rotation_test.go` | 1: `TestEncryptionKeyRotation` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+3 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/encryptionkeyrotation/rke2`

README: [`tests/validation/encryptionkeyrotation/rke2/README.md`](../tests/validation/encryptionkeyrotation/rke2/README.md) · config blocks documented: `logging`, `rancher`, `terraform`

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType`, `awsMachineConfigs.awsMachineConfig.vpcId`, `rancher.adminToken`, `rancher.host`; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `encryption_key_rotation_import_test.go` | 1: `TestEncryptionKeyRotationImported` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+3 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Terraform Config |
| `encryption_key_rotation_test.go` | 1: `TestEncryptionKeyRotation` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+3 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/fleet/airgap`

No README in this directory; parent README: [`tests/validation/fleet/README.md`](../tests/validation/fleet/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `fleet_airgap_test.go` | 2: `TestGitRepoAllDownstreamClusters`, `TestFleetAirgapTestSuite` | `validation,airgap` | P2 | —<br>*via helpers:* `gitRepo`, `rancher` | svc: Git repo (Fleet GitRepo); Harvester cluster |

### `validation/fleet/provisioning/airgap`

README: [`tests/validation/fleet/provisioning/airgap/README.md`](../tests/validation/fleet/provisioning/airgap/README.md) · config blocks documented: `corralConfigs`, `corralPackages`, `provisioningInput`, `registries`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `fleet_in_airgap_test.go` | 2: `TestCustomClusterWithGitRepo`, `TestFleetInAirGapProvisioningTestSuite` | `validation,airgap` | P3 | `provisioningInput`<br>*via helpers:* `awsEC2Configs`, `capipnp`, `clusterConfig`, `corralConfigs`, `corralPackages`, `externalNodes` …+4 | bin: `base64`, `corral`, `git`, `make`<br>uses: corral binary + corral packages; SSH to nodes<br>svc: Git repo (Fleet GitRepo)<br>state: toggles feature flags |

### `validation/fleet/provisioning`

No README in this directory; parent README: [`tests/validation/fleet/README.md`](../tests/validation/fleet/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `new_cluster_existing_gitrepo_test.go` | 3: `TestHardenedAfterAddedGitRepo`, `TestWindowsAfterAddedGitRepo`, `TestFleetWithProvisioningTestSuite` | `validation` | P3 | `awsEC2Configs`, `provisioningInput`<br>*via helpers:* `capipnp`, `clusterConfig`, `externalNodes`, `gitRepo`, `rancher`, `sshPath` …+1 | uses: AWS EC2 API (live AWS access); environment flag (config key `environmentFlag`)<br>svc: Git repo (Fleet GitRepo)<br>state: toggles feature flags |

### `validation/fleet`

README: [`tests/validation/fleet/README.md`](../tests/validation/fleet/README.md) · config blocks documented: `gitRepo`, `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `public_gitrepo_test.go` | 4: `TestGitRepoDeployment`, `TestPublicGitRepoOnLocalCluster`, `TestDynamicGitRepoDeployment` …+1 | `validation` | P2 | `provisioningInput`<br>*via helpers:* `gitRepo`, `rancher` | `rancher.clusterName` (existing cluster)<br>svc: Git repo (Fleet GitRepo) |

### `validation/fleet/snapshot`

README: [`tests/validation/fleet/snapshot/README.md`](../tests/validation/fleet/snapshot/README.md) · config blocks documented: `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `snapshot_restore_existing_gitrepo_test.go` | 3: `TestSnapshotThenFleetRestore`, `TestFleetThenSnapshotRestore`, `TestSnapshotRestoreWithFleetTestSuite` | `validation` | P2 | `provisioningInput`<br>*via helpers:* `gitRepo`, `rancher` | `rancher.clusterName` (existing cluster)<br>svc: Git repo (Fleet GitRepo) |

### `validation/fleet/upgrade`

No README in this directory; parent README: [`tests/validation/fleet/README.md`](../tests/validation/fleet/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `upgrade_test.go` | 4: `TestNewCommitFleetRepo`, `TestGitRepoForceUpdate`, `TestPauseFleetRepo` …+1 | `validation` | P2 | —<br>*via helpers:* `gitRepo`, `rancher`, `sshPath` | `rancher.clusterName` (existing cluster)<br>bin: `sh`<br>uses: SSH to nodes<br>svc: Git repo (Fleet GitRepo) |

### `validation/harvester`

No README in this directory; parent README: [`tests/README.md`](../tests/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `import_harvester_test.go` | 2: `TestImport`, `TestHarvesterTestSuite` | `validation` | P2 | `provisioningInput`<br>*via helpers:* `alibabaCredentials`, `awsCredentials`, `azureCredentials`, `digitalOceanCredentials`, `googleCredentials`, `harvester` …+4 | uses: cloud credentials<br>svc: Harvester cluster<br>helpers can load cloud config (provider-conditional) — not confirmed as required |

### `validation/harvester/provisioning`

No README in this directory; parent README: [`tests/README.md`](../tests/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `cloud_provider_test.go` | 2: `TestCloudProvider`, `TestHarvesterProvisioningTestSuite` | `validation` | P2 | `clusterConfig`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | svc: Harvester cluster<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>package defaults + Secrets Manager |

### `validation/hostedtenant/rbac`

README: [`tests/validation/hostedtenant/rbac/README.md`](../tests/validation/hostedtenant/rbac/README.md) · config blocks documented: `rancher`, `tenantRanchers`

Documented prerequisites:
- Hosted and tenant Rancher instances
- Test harness to get a working hosted tenant environment is here https://github.com/brudnak/hosted-tenant-rancher

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName`, `awsEC2Configs.awsEC2Config.awsSecurityGroups`, `awsEC2Configs.awsEC2Config.awsUser`, `awsEC2Configs.awsSecretAccessKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType` …+4; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `hosted_tenant_rbac_test.go` | 2: `TestGlobalRoleInheritedClusterRoles`, `TestHostedRancherTestSuite` | `validation` | P3 | `tenantRanchers`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+1 | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags<br>package defaults + Secrets Manager |

### `validation/kdm/k3s`

README: [`tests/validation/kdm/k3s/README.md`](../tests/validation/kdm/k3s/README.md) · config blocks documented: `logging`

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.instanceType`, `awsMachineConfigs.awsMachineConfig.rootSize`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType`, `awsMachineConfigs.awsMachineConfig.vpcId`, `rancher.adminToken`, `rancher.host`; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `kdm_test.go` | 1: `TestKDM` | `kdm` | P3 | `clusterConfig`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `logging`, `rancher`, `sshPath` …+1 | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config (with IPv6 settings); Machine Config |

### `validation/kdm`

README: [`tests/validation/kdm/README.md`](../tests/validation/kdm/README.md) · config blocks documented: `rancher`

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.instanceType`, `awsMachineConfigs.awsMachineConfig.rootSize`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType`, `awsMachineConfigs.awsMachineConfig.vpcId`, `rancher.adminToken`, `rancher.host`; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `kdm_test.go` | 2: `TestChangeKDMurl`, `TestKDMTestSuite` | `validation` | P3 | `clusterConfig`, `logging`, `rancher`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `sshPath`, `terraform`, `terratest` | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>package defaults + Secrets Manager |

### `validation/kdm/rke2`

README: [`tests/validation/kdm/rke2/README.md`](../tests/validation/kdm/rke2/README.md) · config blocks documented: `logging`

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.instanceType`, `awsMachineConfigs.awsMachineConfig.rootSize`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType`, `awsMachineConfigs.awsMachineConfig.vpcId`, `rancher.adminToken`, `rancher.host`; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `kdm_test.go` | 1: `TestKDM` | `kdm` | P3 | `clusterConfig`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `logging`, `rancher`, `sshPath` …+1 | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config (with IPv6 settings); Machine Config |

### `validation/longhorn/chartinstall`

No README in this directory; parent README: [`tests/validation/longhorn/README.md`](../tests/validation/longhorn/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `installation_test.go` | 3: `TestChartInstall`, `TestChartInstallStaticCustomConfig`, `TestLonghornChartInstallTestSuite` | `validation` | P2 | —<br>*via helpers:* `longhorn`, `rancher` | `rancher.clusterName` (existing cluster)<br>uses: kubectl exec in cluster<br>svc: Longhorn chart/images |

### `validation/longhorn`

README: [`tests/validation/longhorn/README.md`](../tests/validation/longhorn/README.md) · config blocks documented: `longhorn`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `longhorn_test.go` | 5: `TestRBACIntegration`, `TestScaleStatefulSetWithPVC`, `TestVolumeEncryption` …+2 | `validation` | P3 | `awsCredentials`<br>*via helpers:* `alibabaCredentials`, `azureCredentials`, `digitalOceanCredentials`, `googleCredentials`, `harvesterCredentials`, `linodeCredentials` …+3 | `rancher.clusterName` (existing cluster)<br>uses: cloud credentials<br>svc: Longhorn chart/images; S3 / S3-compatible bucket |

### `validation/networking/connectivity`

No README in this directory; parent README: [`tests/validation/networking/README.md`](../tests/validation/networking/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `network_policy_test.go` | 2: `TestPingPodsFromCPNode`, `TestNetworkPolicyTestSuite` | `validation` | P2 | `logging`, `workloadConfigs`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+1 | `rancher.clusterName` (existing cluster)<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>package defaults + Secrets Manager |
| `port_test.go` | 9: `TestHostPort`, `TestNodePort`, `TestClusterIP` …+6 | `validation` | P2 | `logging`, `workloadConfigs`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+1 | `rancher.clusterName` (existing cluster)<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>package defaults + Secrets Manager |

### `validation/neuvector`

README: [`tests/validation/neuvector/README.md`](../tests/validation/neuvector/README.md) · config blocks documented: `neuvectorTest`, `qaInfraAutomation`, `rancher`

Documented prerequisites:
- A running Rancher instance reachable by the test binary
- **Existing cluster mode**: a downstream cluster already imported/created in Rancher, with `rancher.clusterName` set in the config
- **Self-provisioned cluster mode**: OpenTofu and Ansible in `$PATH`, plus a provider defined in `qaInfraAutomation` for a custom cluster (custom cluster required for hardening)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `neuvector_hardened_test.go` | 2: `TestNeuVectorInstallation`, `TestNeuVectorHardenedTestSuite` | `validation` | P2 | `neuvectorTest`, `qaInfraAutomation`<br>*via helpers:* `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath`, `terraform` | `rancher.clusterName` (existing cluster)<br>bin: `kubectl`<br>svc: NeuVector chart/images<br>helpers can load cloud config (provider-conditional) — not confirmed as required |

### `validation/nodeannotations`

No README in this directory; parent README: [`tests/README.md`](../tests/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `node_annotation_test.go` | 3: `TestRBACAnnotations`, `TestNodeAnnotationsWithTableTests`, `TestNodeAnnotationsTestSuite` | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |

### `validation/nodescaling/capipnp/k3s`

README: [`tests/validation/nodescaling/capipnp/k3s/README.md`](../tests/validation/nodescaling/capipnp/k3s/README.md) · config blocks documented: `awsMachineConfigs`, `capipnp`, `clusterConfig`, `logging`, `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `scaling_test.go` | 1: `TestScalingCAPIPnPNodePools` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsMachineConfigs`, `azureMachineConfigs`, `capipnp`, `clusterConfig`, `doMachineConfigs` …+8 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/nodescaling/capipnp/rke2`

README: [`tests/validation/nodescaling/capipnp/rke2/README.md`](../tests/validation/nodescaling/capipnp/rke2/README.md) · config blocks documented: `awsMachineConfigs`, `capipnp`, `clusterConfig`, `logging`, `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `scaling_test.go` | 1: `TestScalingCAPIPnPNodePools` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsMachineConfigs`, `azureMachineConfigs`, `capipnp`, `clusterConfig`, `doMachineConfigs` …+8 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/nodescaling/hosted`

No README in this directory; parent README: [`tests/README.md`](../tests/README.md)

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName`, `awsEC2Configs.awsEC2Config.awsSecurityGroups`, `awsEC2Configs.awsEC2Config.awsUser`, `awsEC2Configs.awsSecretAccessKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.rootSize`, `awsMachineConfigs.awsMachineConfig.sshUser` …+4; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `scaling_node_driver_aks_test.go` | 3: `TestScalingAKSNodePools`, `TestScalingAKSNodePoolsDynamicInput`, `TestAKSNodeScalingTestSuite` | `validation` | P3 | `scalingInput`<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `scaling_node_driver_eks_test.go` | 3: `TestScalingEKSNodePools`, `TestScalingEKSNodePoolsDynamicInput`, `TestEKSNodeScalingTestSuite` | `validation` | P3 | `scalingInput`<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `scaling_node_driver_gke_test.go` | 3: `TestScalingGKENodePools`, `TestScalingGKENodePoolsDynamicInput`, `TestGKENodeScalingTestSuite` | `validation` | P3 | `scalingInput`<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |

### `validation/nodescaling/k3s`

README: [`tests/validation/nodescaling/k3s/README.md`](../tests/validation/nodescaling/k3s/README.md) · config blocks documented: `awsMachineConfigs`, `clusterConfig`, `logging`, `rancher`

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName`, `awsEC2Configs.awsEC2Config.awsSecurityGroups`, `awsEC2Configs.awsEC2Config.awsUser`, `awsEC2Configs.awsSecretAccessKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.rootSize`, `awsMachineConfigs.awsMachineConfig.sshUser` …+4; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `scaling_test.go` | 1: `TestScalingNodePools` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsMachineConfigs`, `azureMachineConfigs`, `capipnp`, `clusterConfig`, `doMachineConfigs` …+8 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/nodescaling/rke2`

README: [`tests/validation/nodescaling/rke2/README.md`](../tests/validation/nodescaling/rke2/README.md) · config blocks documented: `awsMachineConfigs`, `clusterConfig`, `logging`, `rancher`

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName`, `awsEC2Configs.awsEC2Config.awsSecurityGroups`, `awsEC2Configs.awsEC2Config.awsUser`, `awsEC2Configs.awsSecretAccessKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.rootSize`, `awsMachineConfigs.awsMachineConfig.sshUser` …+4; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `scaling_test.go` | 1: `TestScalingNodePools` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsMachineConfigs`, `azureMachineConfigs`, `capipnp`, `clusterConfig`, `doMachineConfigs` …+8 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/observability/rbac`

No README in this directory; parent README: [`tests/validation/observability/README.md`](../tests/validation/observability/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `stackstate_rbac_test.go` | 3: `TestClusterOwnerInstallStackstate`, `TestMembersCannotInstallStackstate`, `TestStackStateRBACTestSuite` | `validation` | P2 | `stackstateConfigs`<br>*via helpers:* `gitRepo`, `rancher`, `rancher.adminPassword` | `rancher.clusterName` (existing cluster)<br>svc: StackState server<br>state: toggles feature flags |

### `validation/observability`

README: [`tests/validation/observability/README.md`](../tests/validation/observability/README.md) · config blocks documented: `rancher`, `stackstateConfigs`

Documented prerequisites:
- Ensure you have an existing cluster that the user can access. If no downstream cluster is available in Rancher, it is required that the user creates one before running this test.
- A StackState API key in the StackState UI is essential to proceed with the tests. Navigate to the StackState UI and create an instance using the cluster name from the previous step which in turn returns an api key.
- For the tests TestDynamicUpgradeStackstateAgentChart, make sure to provide the version stackstate needs to be upgraded to. Otherwise the test will be skipped.
- For StackState Server tests the following pre-requisites are needed
- The minimum instance size in AWS is t3a.xlarge and the cluster size needs to be 1 Control Plane, ETCD Node and 3 Worker Nodes
- The admin password and clusterAPIKey is created when generating the template yaml for installing the Stackstate server
- The license key has to be obtained from the Observability team
- Documentation for generating the chart value yaml files is located at <https://docs.stackstate.com/self-hosted-setup/install-stackstate/kubernetes_openshift/kubernetes_install>

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `stackstate_server_test.go` | 3: `TestInstallNonHA`, `TestInstallHAValues`, `TestStackStateServerTestSuite` | `validation` | P2 | `rancher.adminPassword`, `stackstateConfigs`<br>*via helpers:* `gitRepo`, `rancher` | `rancher.clusterName` (existing cluster)<br>svc: StackState server |
| `stackstate_test.go` | 4: `TestStackStateAgentChart`, `TestUpgradeStackstateAgentChart`, `TestDynamicUpgradeStackstateAgentChart` …+1 | `validation` | P2 | `stackstateConfigs`<br>*via helpers:* `gitRepo`, `rancher`, `rancher.adminPassword` | `rancher.clusterName` (existing cluster)<br>svc: StackState server |

### `validation/pipeline/rancherha/install`

README: [`tests/validation/pipeline/rancherha/install/README.md`](../tests/validation/pipeline/rancherha/install/README.md) · config blocks documented: `qaInfraAutomation`, `sshPath`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `rancher_ha_install_test.go` | 2: `TestInstallRancherHA`, `TestRancherHAInstallTestSuite` | `rancherinstall` | P2 | `qaInfraAutomation`<br>*via helpers:* `rancher` | env: `KUBECONFIG`<br>bin: `kubectl` |

### `validation/postrelease`

README: [`tests/validation/postrelease/README.md`](../tests/validation/postrelease/README.md) · config blocks documented: `prime`, `rancher`, `terraform`, `terratest`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `post_release_prime_ui_test.go` | 4: `TestLocalClusterRancherImages`, `TestPrimeBrand`, `TestSCCRegistration` …+1 | `prime` | P2 | `clusterConfig`, `logging`, `prime`, `rancher`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `sshPath`, `terraform` | helpers can load cloud config (provider-conditional) — not confirmed as required<br>package defaults + Secrets Manager |

### `validation/prime/autoscaling`

README: [`tests/validation/prime/autoscaling/README.md`](../tests/validation/prime/autoscaling/README.md) · config blocks documented: `logging`

Defaults (`aws.yaml, aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.rootSize`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType`, `awsMachineConfigs.awsMachineConfig.vpcId`, `prime.brand`, `prime.rancherVersion`, `prime.registry`, `rancher.adminToken`, `rancher.host`; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `auto_scaling_kdm_test.go` | 1: `TestAutoScalingKDM` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | package defaults + Secrets Manager |
| `auto_scaling_test.go` | 3: `TestAutoScalingUp`, `TestAutoScalingDown`, `TestAutoScalingPause` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | package defaults + Secrets Manager |

### `validation/projects`

README: [`tests/validation/projects/README.md`](../tests/validation/projects/README.md) · config blocks documented: `rancher`, `registryInput`

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `project_scoped_secrets_cross_cluster_test.go` | 2: `TestProjectIDClusterValidation`, `TestProjectScopedSecretCrossClusterTestSuite` | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `project_scoped_secrets_test.go` | 18: `TestCreateProjectScopedSecretLocalCluster`, `TestCreateProjectScopedOpaqueSecret`, `TestCreateProjectScopedRegistrySecret` …+15 | `validation` | P2 | `registryInput`<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `projects_container_default_resource_limit_test.go` | 12: `TestCpuAndMemoryLimitLessThanRequest`, `TestCpuLimitLessThanRequest`, `TestMemoryLimitLessThanRequest` …+9 | `validation` | P2 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>env: `CATTLE_SYNC_ONLY_CHANGED_OBJECTS`, `DISABLE_PROTOBUF` |
| `projects_extended_resource_quota_test.go` | 20: `TestProjectLevelExtendedResourceQuota`, `TestProjectLevelExtendedPodCountQuota`, `TestProjectLevelExistingResourceQuota` …+17 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `projects_managed_resource_protection_test.go` | 19: `TestUpdateManagedResourceQuotaIsRejected`, `TestDeleteManagedResourceQuotaIsRejected`, `TestCreateResourceQuotaWithMarkerLabelIsRejected` …+16 | `validation` | P2 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>env: `CATTLE_SYNC_ONLY_CHANGED_OBJECTS`, `DISABLE_PROTOBUF` |
| `projects_namespace_move_rbac_test.go` | 10: `TestMoveNamespaceProjectMember`, `TestMoveNamespaceProjectMemberLocal`, `TestMoveNamespaceProjectOwner` …+7 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `projects_negative_resource_quota_test.go` | 13: `TestNegativeNamespaceQuotaFailsValidationOnCreate`, `TestNegativeNamespaceQuotaFailsValidationOnUpdate`, `TestCorrectedNamespaceQuotaPassesValidationOnUpdate` …+10 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `projects_rbac_test.go` | 6: `TestCreateProject`, `TestListProject`, `TestUpdateProject` …+3 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `projects_resource_quota_test.go` | 10: `TestProjectWithoutResourceQuota`, `TestProjectWithResourceQuota`, `TestQuotaPropagationToExistingNamespaces` …+7 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `projects_test.go` | 7: `TestProjectsCrudLocalCluster`, `TestProjectsCrudDownstreamCluster`, `TestDeleteSystemProject` …+4 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |

### `validation/provisioning/airgap`

README: [`tests/validation/provisioning/airgap/README.md`](../tests/validation/provisioning/airgap/README.md) · config blocks documented: `clusterConfig`, `logging`, `terraform`

Defaults (`aws.yaml, aws.yaml, vsphere.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.defaultRegion`, `awsCredentials.secretKey`, `rancher.adminToken`, `rancher.host`, `terraform.airgapBastion`, `terraform.standalone.k3sVersion`, `terraform.standalone.rke2Version`; 41 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `k3s_ace_test.go` | 1: `TestAirgapK3SACE` | `validation` | P3 | `awsEC2Configs`, `clusterConfig`, `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terratest` | env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: AWS EC2 API (live AWS access); Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>state: toggles feature flags<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `k3s_custom_test.go` | 1: `TestCustomK3SAirgap` | `validation` | P3 | `awsEC2Configs`, `clusterConfig`, `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terratest` | env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: AWS EC2 API (live AWS access); Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>state: toggles feature flags<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `rke2_ace_test.go` | 1: `TestAirgapRKE2ACE` | `validation` | P3 | `awsEC2Configs`, `clusterConfig`, `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terratest` | env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: AWS EC2 API (live AWS access); Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>state: toggles feature flags<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `rke2_custom_test.go` | 1: `TestCustomRKE2Airgap` | `validation` | P3 | `awsEC2Configs`, `clusterConfig`, `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terratest` | env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: AWS EC2 API (live AWS access); Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>state: toggles feature flags<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `ui_offline_preferred_test.go` | 1: `TestUIOfflinePreferred` | `validation` | P3 | `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+1 | env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>state: toggles feature flags<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |

### `validation/provisioning/capipnp/k3s`

README: [`tests/validation/provisioning/capipnp/k3s/README.md`](../tests/validation/provisioning/capipnp/k3s/README.md) · config blocks documented: `capipnp`, `logging`, `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `data_directories_test.go` | 1: `TestDataDirectories` | `validation` | P2 | —<br>*via helpers:* `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `sshPath`, `terraform` | helpers can load cloud config (provider-conditional) — not confirmed as required<br>README: Cluster Config; Custom Cluster Config |
| `provisioning_test.go` | 1: `TestProvisioning` | `validation` | P2 | —<br>*via helpers:* `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `sshPath`, `terraform` | helpers can load cloud config (provider-conditional) — not confirmed as required<br>README: Cluster Config; Custom Cluster Config |
| `psact_test.go` | 1: `TestPSACT` | `validation` | P2 | —<br>*via helpers:* `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher`, `sshPath` …+1 | helpers can load cloud config (provider-conditional) — not confirmed as required |

### `validation/provisioning/capipnp/rke2`

README: [`tests/validation/provisioning/capipnp/rke2/README.md`](../tests/validation/provisioning/capipnp/rke2/README.md) · config blocks documented: `capipnp`, `logging`, `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `data_directories_test.go` | 1: `TestDataDirectories` | `validation` | P2 | —<br>*via helpers:* `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `sshPath`, `terraform` | helpers can load cloud config (provider-conditional) — not confirmed as required<br>README: Cluster Config; Custom Cluster Config |
| `provisioning_test.go` | 1: `TestProvisioning` | `validation` | P2 | —<br>*via helpers:* `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `sshPath`, `terraform` | helpers can load cloud config (provider-conditional) — not confirmed as required<br>README: Cluster Config; Custom Cluster Config |
| `psact_test.go` | 1: `TestPSACT` | `validation` | P2 | —<br>*via helpers:* `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher`, `sshPath` …+1 | helpers can load cloud config (provider-conditional) — not confirmed as required |

### `validation/provisioning/dualstack`

README: [`tests/validation/provisioning/dualstack/README.md`](../tests/validation/provisioning/dualstack/README.md) · config blocks documented: `awsCredentials`, `awsMachineConfigs`, `azureCredentials`, `azureMachineConfigs`, `clusterConfig`, `digitalOceanCredentials`, `doMachineConfigs`, `googleCredentials`, `harvesterCredentials`, `harvesterMachineConfigs`, `linodeCredentials`, `linodeMachineConfigs` …+4

Defaults (`aws.yaml, vsphere.yaml, aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.defaultRegion`, `awsCredentials.secretKey`, `rancher.adminToken`, `rancher.host`, `terraform.standalone.k3sVersion`, `terraform.standalone.rke2Version`; 45 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `k3s_custom_test.go` | 1: `TestCustomK3SDualstack` | `validation` | P3 | `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+2 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `k3s_import_test.go` | 1: `TestImportK3SDualstack` | `validation` | P3 | `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+2 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `k3s_node_driver_test.go` | 1: `TestNodeDriverK3S` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `rke2_custom_test.go` | 1: `TestCustomRKE2Dualstack` | `validation` | P3 | `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+2 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `rke2_import_test.go` | 1: `TestImportRKE2Dualstack` | `validation` | P3 | `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+2 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `rke2_node_driver_test.go` | 1: `TestNodeDriverRKE2` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/provisioning/hosted`

README: [`tests/validation/provisioning/hosted/README.md`](../tests/validation/provisioning/hosted/README.md) · config blocks documented: `aksClusterConfig`, `awsCredentials`, `azureCredentials`, `eksClusterConfig`, `gkeClusterConfig`, `googleCredentials`

Defaults (`aws.yaml, vsphere.yaml, aws.yaml, azure.yaml, google.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.defaultRegion`, `awsCredentials.secretKey`, `eksClusterConfig.nodeGroups.nodegroupName`, `rancher.adminToken`, `rancher.host`, `terraform.standalone.k3sVersion`, `terraform.standalone.rke2Version`; 42 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `aks_provisioning_test.go` | 1: `TestProvisioningAKS` | `validation` | P3 | `aksClusterConfig`, `clusterConfig`, `logging`, `rancher`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `sshPath`, `terraform` | package defaults + Secrets Manager<br>README: Cloud Credential; Hosted Provider Config |
| `eks_provisioning_test.go` | 1: `TestProvisioningEKS` | `validation` | P3 | `eksClusterConfig`, `clusterConfig`, `logging`, `rancher`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `sshPath`, `terraform` | package defaults + Secrets Manager<br>README: Cloud Credential; Hosted Provider Config |
| `gke_provisioning_test.go` | 1: `TestProvisioningGKE` | `validation` | P3 | `gkeClusterConfig`, `clusterConfig`, `logging`, `rancher`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `sshPath`, `terraform` | package defaults + Secrets Manager<br>README: Cloud Credential; Hosted Provider Config |

### `validation/provisioning/ipv6`

README: [`tests/validation/provisioning/ipv6/README.md`](../tests/validation/provisioning/ipv6/README.md) · config blocks documented: `awsCredentials`, `awsMachineConfigs`, `azureCredentials`, `azureMachineConfigs`, `clusterConfig`, `digitalOceanCredentials`, `doMachineConfigs`, `googleCredentials`, `harvesterCredentials`, `harvesterMachineConfigs`, `linodeCredentials`, `linodeMachineConfigs` …+4

Defaults (`aws.yaml, vsphere.yaml, aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.defaultRegion`, `awsCredentials.secretKey`, `rancher.adminToken`, `rancher.host`, `terraform.standalone.k3sVersion`, `terraform.standalone.rke2Version`; 48 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `k3s_custom_test.go` | 1: `TestCustomK3SIPv6` | `validation` | P3 | `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+2 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `k3s_import_test.go` | 1: `TestImportK3SIPv6` | `validation` | P3 | `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+2 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `k3s_node_driver_test.go` | 1: `TestNodeDriverK3SIPv6` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `rke2_custom_test.go` | 1: `TestCustomRKE2IPv6` | `validation` | P3 | `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+2 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `rke2_import_test.go` | 1: `TestImportRKE2IPv6` | `validation` | P3 | `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+2 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `rke2_node_driver_test.go` | 1: `TestNodeDriverRKE2IPv6` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/provisioning/k3s`

README: [`tests/validation/provisioning/k3s/README.md`](../tests/validation/provisioning/k3s/README.md) · config blocks documented: `awsCredentials`, `awsMachineConfigs`, `azureCredentials`, `azureMachineConfigs`, `clusterConfig`, `digitalOceanCredentials`, `doMachineConfigs`, `googleCredentials`, `harvesterCredentials`, `harvesterMachineConfigs`, `linodeCredentials`, `linodeMachineConfigs` …+6

Defaults (`aws.yaml, vsphere.yaml, aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.defaultRegion`, `awsCredentials.secretKey`, `rancher.adminToken`, `rancher.host`, `terraform.standalone.k3sVersion`, `terraform.standalone.rke2Version`; 39 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `ace_test.go` | 1: `TestACE` | `validation` | P3 | `clusterConfig`, `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terratest` | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `custom_test.go` | 1: `TestCustom` | `validation` | P3 | `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+2 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Terraform Config; Cluster Config; Custom Cluster Config |
| `data_directories_test.go` | 1: `TestDataDirectories` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `hardened_test.go` | 1: `TestHardened` | `validation` | P3 | `awsEC2Configs`, `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | uses: AWS EC2 API (live AWS access)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `hostname_truncation_test.go` | 1: `TestHostnameTruncation` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `awsMachineConfigs`, `azureMachineConfigs`, `capipnp`, `doMachineConfigs`, `externalNodes` …+6 | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `imported_test.go` | 1: `TestImported` | `validation` | P3 | `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+2 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Terraform Config; Cluster Config; Custom Cluster Config |
| `node_driver_test.go` | 1: `TestNodeDriver` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `psact_test.go` | 1: `TestPSACT` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `template_test.go` | 1: `TestTemplate` | `validation` | P3 | `logging`, `templateChart`<br>*via helpers:* `alibabaCredentials`, `awsCredentials`, `azureCredentials`, `capipnp`, `clusterConfig`, `digitalOceanCredentials` …+8 | uses: cloud credentials<br>package defaults + Secrets Manager<br>README: Cloud Credential; Template Test |

### `validation/provisioning/os`

No README in this directory; parent README: [`tests/validation/provisioning/README.md`](../tests/validation/provisioning/README.md)

Defaults (`aws.yaml, vsphere.yaml, aws.yaml, vsphere.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.defaultRegion`, `awsCredentials.secretKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.instanceType`, `awsMachineConfigs.awsMachineConfig.rootSize`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType`, `rancher.adminToken`, `rancher.host`, `terraform.awsConfig.ami`, `terraform.awsConfig.awsInstanceType` …+7; 39 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `custom_test.go` | 1: `TestCustom` | `os` | P3 | `logging`, `workloadConfigs`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+2 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary); SSH keys / SSH to nodes; SSH to nodes<br>svc: Terraform<br>package defaults + Secrets Manager |
| `imported_test.go` | 1: `TestImported` | `os` | P3 | `logging`, `workloadConfigs`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+2 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary); SSH keys / SSH to nodes; SSH to nodes<br>svc: Terraform<br>package defaults + Secrets Manager |
| `node_driver_test.go` | 1: `TestNodeDriver` | `os` | P3 | `clusterConfig`, `logging`, `workloadConfigs`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | uses: SSH keys / SSH to nodes; SSH to nodes<br>package defaults + Secrets Manager |
| `reboot_test.go` | 1: `TestReboot` | `os` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | uses: SSH keys / SSH to nodes; SSH to nodes<br>package defaults + Secrets Manager |

### `validation/provisioning/proxy`

README: [`tests/validation/provisioning/proxy/README.md`](../tests/validation/provisioning/proxy/README.md) · config blocks documented: `awsCredentials`, `awsMachineConfigs`, `azureCredentials`, `azureMachineConfigs`, `clusterConfig`, `digitalOceanCredentials`, `doMachineConfigs`, `googleCredentials`, `harvesterCredentials`, `harvesterMachineConfigs`, `linodeCredentials`, `linodeMachineConfigs` …+4

Defaults (`aws.yaml, vsphere.yaml, aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.defaultRegion`, `awsCredentials.secretKey`, `rancher.adminToken`, `rancher.host`, `terraform.proxy.proxyBastion`, `terraform.standalone.k3sVersion`, `terraform.standalone.rke2Version`; 39 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `k3s_custom_test.go` | 1: `TestCustomK3SProxy` | `validation` | P3 | `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+1 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `k3s_import_test.go` | 1: `TestImportK3SProxy` | `validation` | P3 | `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+1 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `k3s_proxy_node_driver_test.go` | 1: `TestNodeDriverK3SProxy` | `validation` | P3 | `clusterConfig`, `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terratest` | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `rke2_custom_test.go` | 1: `TestCustomRKE2Proxy` | `validation` | P3 | `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+1 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `rke2_import_test.go` | 1: `TestImportRKE2Proxy` | `validation` | P3 | `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+1 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `rke2_proxy_node_driver_test.go` | 1: `TestNodeDriverRKE2Proxy` | `validation` | P3 | `clusterConfig`, `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terratest` | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/provisioning/registries`

README: [`tests/validation/provisioning/registries/README.md`](../tests/validation/provisioning/registries/README.md) · config blocks documented: `awsCredentials`, `awsMachineConfigs`, `clusterConfig`, `logging`, `terraform`

Defaults (`aws.yaml, vsphere.yaml, aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.defaultRegion`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsSecretAccessKey`, `rancher.adminToken`, `rancher.host`, `terraform.standalone.k3sVersion`, `terraform.standalone.rke2Version`, `terraform.standaloneRegistry.authRegistryFQDN`, `terraform.standaloneRegistry.globalRegistryFQDN`, `terraform.standaloneRegistry.nonAuthRegistryFQDN`; 40 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `auth_registry_test.go` | 1: `TestAuthenticatedRegistry` | `validation` | P3 | `clusterConfig`, `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terratest` | env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>state: toggles feature flags<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `ecr_registry_test.go` | 1: `TestECR` | `validation` | P3 | `clusterConfig`, `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terratest` | env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>state: toggles feature flags<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `global_registry_test.go` | 1: `TestGlobalRegistry` | `validation` | P3 | `clusterConfig`, `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terratest` | env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>state: toggles feature flags<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `global_registry_wins_test.go` | 1: `TestGlobalRegistryWindows` | `validation` | P3 | `awsEC2Configs`, `clusterConfig`, `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terratest` | env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: AWS EC2 API (live AWS access); Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>state: toggles feature flags<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `unauth_registry_test.go` | 1: `TestUnauthenticatedRegistry` | `validation` | P3 | `clusterConfig`, `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terratest` | env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>state: toggles feature flags<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `unauth_registry_wins_test.go` | 1: `TestUnauthenticatedRegistryWindows` | `validation` | P3 | `awsEC2Configs`, `clusterConfig`, `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terratest` | env: `CLOUD_PROVIDER_VERSION`, `GOPATH`, `LOCALS_PROVIDER_VERSION`<br>uses: AWS EC2 API (live AWS access); Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>state: toggles feature flags<br>package defaults + Secrets Manager |

### `validation/provisioning/rke2`

README: [`tests/validation/provisioning/rke2/README.md`](../tests/validation/provisioning/rke2/README.md) · config blocks documented: `awsCredentials`, `awsMachineConfigs`, `azureCredentials`, `azureMachineConfigs`, `clusterConfig`, `digitalOceanCredentials`, `doMachineConfigs`, `googleCredentials`, `harvesterCredentials`, `harvesterMachineConfigs`, `linodeCredentials`, `linodeMachineConfigs` …+6

Defaults (`aws.yaml, vsphere.yaml, aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.defaultRegion`, `awsCredentials.secretKey`, `rancher.adminToken`, `rancher.host`, `terraform.standalone.k3sVersion`, `terraform.standalone.rke2Version`; 40 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `ace_test.go` | 1: `TestACE` | `validation` | P3 | `clusterConfig`, `logging`, `terraform`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terratest` | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `agent_customization_test.go` | 2: `TestAgentCustomization`, `TestAgentCustomizationFailure` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `cloud_provider_test.go` | 3: `TestAWSCloudProvider`, `TestVSphereCloudProvider`, `TestHarvesterCloudProvider` | `validation` | P3 | `clusterConfig`, `logging`, `rancher`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `sshPath`, `terraform` | svc: Harvester cluster; vSphere<br>package defaults + Secrets Manager |
| `cni_test.go` | 1: `TestCNI` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `custom_test.go` | 1: `TestCustom` | `validation` | P3 | `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+2 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Terraform Config; Cluster Config; Custom Cluster Config |
| `data_directories_test.go` | 1: `TestDataDirectories` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `hardened_test.go` | 1: `TestHardened` | `validation` | P3 | `awsEC2Configs`, `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | uses: AWS EC2 API (live AWS access)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Custom Cluster Config |
| `hostname_truncation_test.go` | 1: `TestHostnameTruncation` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `awsMachineConfigs`, `azureMachineConfigs`, `capipnp`, `doMachineConfigs`, `externalNodes` …+6 | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `imported_test.go` | 1: `TestImported` | `validation` | P3 | `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath` …+2 | uses: Terraform via tfp-automation (terratest runs the `terraform` binary)<br>svc: Terraform<br>package defaults + Secrets Manager<br>README: Cloud Credential; Terraform Config; Cluster Config; Custom Cluster Config |
| `node_driver_test.go` | 1: `TestNodeDriver` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | svc: vSphere<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `psact_test.go` | 1: `TestPSACT` | `validation` | P3 | `clusterConfig`, `logging`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `rancher`, `sshPath`, `terraform` | package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `template_test.go` | 1: `TestTemplate` | `validation` | P3 | `logging`, `templateChart`<br>*via helpers:* `alibabaCredentials`, `awsCredentials`, `azureCredentials`, `capipnp`, `clusterConfig`, `digitalOceanCredentials` …+8 | uses: cloud credentials<br>package defaults + Secrets Manager<br>README: Cloud Credential; Template Test |

### `validation/publicapi/crdgeneration`

No README in this directory; parent README: [`tests/README.md`](../tests/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `crd_generation_test.go` | 2: `TestCRDGen`, `TestCRDGenTestSuite` | `validation` | P0 | —<br>*via helpers:* `rancher` | uses: kubectl exec in cluster |

### `validation/rbac/aggregatedclusterroles`

README: [`tests/validation/rbac/aggregatedclusterroles/README.md`](../tests/validation/rbac/aggregatedclusterroles/README.md) · config blocks documented: `rancher`

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `aggregated_cluster_roles_cleanup_test.go` | 10: `TestDeleteRoleTemplateRemovesClusterRoles`, `TestCrtbDeleteRoleTemplateWithInheritance`, `TestPrtbDeleteRoleTemplateWithInheritance` …+7 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags |
| `aggregated_cluster_roles_crtb_test.go` | 13: `TestCrtbInheritanceWithClusterMgmtResources`, `TestCrtbInheritanceWithRegularResources`, `TestCrtbInheritanceWithMgmtAndRegularResources` …+10 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags |
| `aggregated_cluster_roles_prtb_test.go` | 14: `TestPrtbInheritanceWithProjectMgmtResources`, `TestPrtbInheritanceWithRegularResources`, `TestPrtbInheritanceWithMgmtAndRegularResources` …+11 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags |
| `cluster_scoped_rules_lifecycle_test.go` | 17: `TestUpdateExistingRoleTemplateToAddClusterScopedRules`, `TestExpandAndReducePermissions`, `TestRemoveRulesPreservesProjectAccess` …+14 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags, may restart Rancher/workloads |
| `cluster_scoped_rules_test.go` | 24: `TestClusterScopedRulesGrantClusterWideAccess`, `TestClusterScopedRulesForNonNamespacedResource`, `TestPromotedAndExplicitClusterScopedRules` …+21 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags |

### `validation/rbac/certificates`

README: [`tests/validation/rbac/certificates/README.md`](../tests/validation/rbac/certificates/README.md) · config blocks documented: `rancher`

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `certificate_rbac_test.go` | 5: `TestCreateCertificateSecret`, `TestListCertificateSecret`, `TestUpdateCertificateSecret` …+2 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |

### `validation/rbac/clusterandprojectroles`

README: [`tests/validation/rbac/clusterandprojectroles/README.md`](../tests/validation/rbac/clusterandprojectroles/README.md) · config blocks documented: `awsCredentials`, `awsMachineConfigs`, `clusterConfig`, `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `cluster_role_test.go` | 6: `TestClusterOwnerAddsUserAsProjectOwner`, `TestClusterOwnerAddsUserAsClusterOwner`, `TestClusterOwnerAddsClusterMemberAsProjectOwner` …+3 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `manage_workloads_role_test.go` | 7: `TestManageWorkloadsPermissions`, `TestProjectOwnerAssignsManageWorkloadsRole`, `TestManageWorkloadsRoleForPods` …+4 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `membership_roles_test.go` | 3: `TestClusterRolesOnClusterCreationAndDeletion`, `TestRolesOnProjectCreationAndDeletion`, `TestMembershipRolesTestSuite` | `validation` | P2 | `clusterConfig`<br>*via helpers:* `alibabaCredentials`, `awsCredentials`, `awsMachineConfigs`, `azureCredentials`, `azureMachineConfigs`, `capipnp` …+13 | `rancher.clusterName` (existing cluster)<br>uses: cloud credentials<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>package defaults + Secrets Manager |
| `project_role_test.go` | 4: `TestProjectOwnerAddsAndRemovesOtherProjectOwners`, `TestManageProjectUserRoleCannotAddProjectOwner`, `TestProjectOwnerCanAddProjectMember` …+1 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |

### `validation/rbac/configmaps`

README: [`tests/validation/rbac/configmaps/README.md`](../tests/validation/rbac/configmaps/README.md) · config blocks documented: `rancher`

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `configmaps_rbac_test.go` | 7: `TestCreateConfigmapAsVolume`, `TestCreateConfigmapAsEnvVar`, `TestUpdateConfigmap` …+4 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |

### `validation/rbac/crtb`

README: [`tests/validation/rbac/crtb/README.md`](../tests/validation/rbac/crtb/README.md)

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `crtb_create_steve_test.go` | 9: `TestCreateCrtbWithAllRequiredInputValues`, `TestCreateCrtbWithUserPrincipalNameAsInput`, `TestCreateCrtbAndInputLabels` …+6 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags |
| `crtb_status_field_test.go` | 6: `TestCRTBStatusFieldCreateAndVerify`, `TestCRTBStatusFieldVerifyReconciliation`, `TestCRTBStatusFieldUpdateAndVerify` …+3 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: kubectl exec in cluster |

### `validation/rbac`

README: [`tests/validation/rbac/README.md`](../tests/validation/rbac/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `deprecated_restrictedadmin_test.go` | 3: `TestRBACRA`, `TestRBACDynamicInputRA`, `TestRARBACTestSuite` | `see expr` | P2 | `rbacInput`<br>*via helpers:* `rancher` | state: toggles feature flags |
| `rbac_test.go` | 3: `TestRBAC`, `TestRBACDynamicInput`, `TestRBACTestSuite` | `validation` | P2 | `rbacInput`<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags |

### `validation/rbac/globalroles`

README: [`tests/validation/rbac/globalroles/README.md`](../tests/validation/rbac/globalroles/README.md) · config blocks documented: `awsCredentials`, `awsMachineConfigs`, `clusterConfig`, `rancher`

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `deprecated_restrictedadmin_role_test.go` | 8: `TestRestrictedAdminCreateK3sCluster`, `TestRestrictedAdminGlobalSettings`, `TestRestrictedAdminCantUpdateGlobalSettings` …+5 | `see expr` | P2 | `clusterConfig`, `rancher.adminPassword`<br>*via helpers:* `alibabaCredentials`, `awsCredentials`, `awsMachineConfigs`, `azureCredentials`, `azureMachineConfigs`, `capipnp` …+13 | `rancher.clusterName` (existing cluster)<br>uses: cloud credentials<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>state: toggles feature flags, modifies Rancher settings<br>package defaults + Secrets Manager |
| `global_roles_test.go` | 6: `TestGlobalRoleCustom`, `TestBuiltinGlobalRole`, `TestUpdateBuiltinGlobalRoleFails` …+3 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags |
| `rbac_global_roles_test.go` | 5: `TestCreateGlobalRole`, `TestGetGlobalRole`, `TestUpdateGlobalRole` …+2 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags |
| `restrictedadmin_replacement_role_test.go` | 8: `TestRestrictedAdminReplacementCreateCluster`, `TestRestrictedAdminReplacementListGlobalSettings`, `TestRestrictedAdminReplacementCantUpdateGlobalSettings` …+5 | `validation` | P2 | `clusterConfig`, `rancher.adminPassword`<br>*via helpers:* `alibabaCredentials`, `awsCredentials`, `awsMachineConfigs`, `azureCredentials`, `azureMachineConfigs`, `capipnp` …+13 | `rancher.clusterName` (existing cluster)<br>uses: cloud credentials<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>state: toggles feature flags, modifies Rancher settings<br>package defaults + Secrets Manager |
| `standarduser_manage_users_test.go` | 5: `TestStandardUserWithoutManageUsersDelete`, `TestStandardUserWithoutManageUsersEdit`, `TestStandardUserWithManageUsersDelete` …+2 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags |

### `validation/rbac/globalrolesv2`

README: [`tests/validation/rbac/globalrolesv2/README.md`](../tests/validation/rbac/globalrolesv2/README.md) · config blocks documented: `awsCredentials`, `awsEC2Configs`, `awsMachineConfig`, `provisioningInput`, `rancher`, `sshPath`

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.
- Some tests require creating additional downstream cluster. Providing the provisioningInput parameter with appropriate values is mandatory unless you are skipping those tests.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `globalroles_v2_test.go` | 10: `TestCreateUserWithInheritedClusterRoles`, `TestCreateUserWithMultipleInheritedClusterRoles`, `TestCreateUserWithInheritedCustomClusterRole` …+7 | `validation` | P3 | `awsEC2Configs`, `provisioningInput`<br>*via helpers:* `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath`, `terraform` | `rancher.clusterName` (existing cluster, per README)<br>uses: AWS EC2 API (live AWS access)<br>state: toggles feature flags |
| `globalroles_v2_webhook_test.go` | 9: `TestRemoveOwnerLabelRejectedByWebhook`, `TestLockedRoleTemplateInInheritedClusterRole`, `TestAddGlobalRoleWithCustomTemplateAndLockRoleTemplate` …+6 | `validation` | P3 | `awsEC2Configs`, `provisioningInput`<br>*via helpers:* `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath`, `terraform` | `rancher.clusterName` (existing cluster)<br>uses: AWS EC2 API (live AWS access)<br>state: toggles feature flags |
| `namespacedrules_test.go` | 12: `TestCreateUserWithNamespacedRules`, `TestCreateUserWithStarAsKeyInNamespacedRules`, `TestCreateUserWithStarForResourcesAndGroups` …+9 | `validation` | P3 | `awsEC2Configs`, `provisioningInput`<br>*via helpers:* `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath`, `terraform` | `rancher.clusterName` (existing cluster, per README)<br>uses: AWS EC2 API (live AWS access)<br>state: toggles feature flags |

### `validation/rbac/globalrolesv2/inheritednamespacedrules`

No README in this directory; parent README: [`tests/validation/rbac/globalrolesv2/README.md`](../tests/validation/rbac/globalrolesv2/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `inheritednamespacedrules_escalation_test.go` | 15: `TestCannotCreateWithBroaderResourcesAndVerbsReadPermissions`, `TestCannotCreateWithBroaderResourcesAndVerbsEditPermission`, `TestCannotCreateWithWildcardAPIGroupReadPermissions` …+12 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `inheritednamespacedrules_multiple_clusters_test.go` | 7: `TestInheritedNamespacedRulesAllClusters`, `TestInheritedNamespacedRulesSomeClusters`, `TestInheritedNamespacedRulesNonExistentNamespace` …+4 | `validation` | P2 | `clusterConfig`<br>*via helpers:* `alibabaCredentials`, `awsCredentials`, `awsMachineConfigs`, `azureCredentials`, `azureMachineConfigs`, `capipnp` …+13 | `rancher.clusterName` (existing cluster)<br>uses: cloud credentials<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>package defaults + Secrets Manager |
| `inheritednamespacedrules_test.go` | 25: `TestInheritedNamespacedRules`, `TestInheritedNamespacedRulesNonExistentNamespace`, `TestInheritedNamespacedRulesMultipleNamespaces` …+22 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |

### `validation/rbac/grb`

README: [`tests/validation/rbac/grb/README.md`](../tests/validation/rbac/grb/README.md) · config blocks documented: `rancher`

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `grb_status_field_test.go` | 6: `TestGlobalRoleBindingStatusFieldNonAdminGlobalRole`, `TestGlobalRoleBindingStatusFieldAdminGlobalRole`, `TestGlobalRoleBindingStatusFieldReconciliation` …+3 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: kubectl exec in cluster<br>state: toggles feature flags |
| `grb_upn_test.go` | 4: `TestCreateGlobalRoleBindingWithUserPrincipalName`, `TestGlobalRoleBindingPrincipalDisplayNameAnnotation`, `TestGlobalRoleBindingUserPrincipalNameAndGroupPrincipalNameWebhookRejectsRequest` …+1 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags |

### `validation/rbac/ingress`

README: [`tests/validation/rbac/ingress/README.md`](../tests/validation/rbac/ingress/README.md)

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `ingress_rbac_test.go` | 5: `TestCreateIngress`, `TestListIngress`, `TestUpdateIngress` …+2 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |

### `validation/rbac/psa`

README: [`tests/validation/rbac/psa/README.md`](../tests/validation/rbac/psa/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `deprecated_restrictedadmin_test.go` | 3: `TestPSARA`, `TestPsactRBACRA`, `TestRBACPSARATestSuite` | `see expr` | P0 | —<br>*via helpers:* `rancher` | state: toggles feature flags |
| `project_updatepsa_test.go` | 7: `TestCreateNamespaceWithPsaLabelsWithoutUpdatePsa`, `TestCreateNamespaceWithPsaLabelsWithUpdatePsa`, `TestUpdateNamespaceWithPsaLabelsWithoutUpdatePsa` …+4 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `psa_test.go` | 3: `TestPSA`, `TestPsactRBAC`, `TestRBACPSATestSuite` | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags |

### `validation/rbac/secrets`

README: [`tests/validation/rbac/secrets/README.md`](../tests/validation/rbac/secrets/README.md) · config blocks documented: `rancher`, `registryInput`

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `rbac_opaque_secrets_test.go` | 7: `TestCreateSecretAsEnvVar`, `TestCreateSecretAsVolume`, `TestListSecret` …+4 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `rbac_registry_secrets_test.go` | 5: `TestCreateRegistrySecret`, `TestListRegistrySecret`, `TestUpdateRegistrySecret` …+2 | `validation` | P2 | `registryInput`<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |

### `validation/rbac/snapshotrbac`

README: [`tests/validation/rbac/snapshotrbac/README.md`](../tests/validation/rbac/snapshotrbac/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `deprecated_restrictedadmin_test.go` | 2: `TestRKE2K3SSnapshotRBACRA`, `TestRASnapshotRBACTestSuite` | `see expr` | P0 | — | state: toggles feature flags |
| `snapshot_rbac_test.go` | 2: `TestRKE2K3SSnapshotRBAC`, `TestSnapshotRBACTestSuite` | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |

### `validation/rbac/workloads`

README: [`tests/validation/rbac/workloads/README.md`](../tests/validation/rbac/workloads/README.md) · config blocks documented: `rancher`

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `rbac_cronjob_test.go` | 6: `TestCreateCronJob`, `TestListCronJob`, `TestUpdateCronJob` …+3 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `rbac_daemonset_test.go` | 6: `TestCreateDaemonset`, `TestListDaemonset`, `TestUpdateDaemonset` …+3 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `rbac_deployment_test.go` | 6: `TestCreateDeployment`, `TestListDeployment`, `TestUpdateDeployment` …+3 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `rbac_job_test.go` | 6: `TestCreateJob`, `TestListJob`, `TestUpdateJob` …+3 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `rbac_statefulset_test.go` | 6: `TestCreateStatefulSet`, `TestListStatefulset`, `TestUpdateStatefulset` …+3 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |

### `validation/remotedialerproxy`

No README in this directory; parent README: [`tests/README.md`](../tests/README.md)

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName`, `awsEC2Configs.awsEC2Config.awsSecurityGroups`, `awsEC2Configs.awsEC2Config.awsUser`, `awsEC2Configs.awsSecretAccessKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType` …+4; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `remotedialer_proxy_test.go` | 1: `TestRemotedialerProxy` | `validation` | P3 | `logging`<br>*via helpers:* `capipnp`, `clusterConfig`, `externalNodes`, `rancher`, `sshPath`, `terraform` | `rancher.clusterName` (existing cluster) |

### `validation/schemas`

README: [`tests/validation/schemas/README.md`](../tests/validation/schemas/README.md) · config blocks documented: `rancher`

Documented prerequisites:
- Ensure you have an existing cluster that the user has access to. If you do not have a downstream cluster in Rancher, create one first before running this test.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `schemas_test.go` | 15: `TestSchemaEndpointLocalCluster`, `TestSchemaEndpointDownstreamCluster`, `TestExistingSchemaLocalCluster` …+12 | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: kubectl exec in cluster |

### `validation/serviceaccounts`

README: [`tests/validation/serviceaccounts/README.md`](../tests/validation/serviceaccounts/README.md) · config blocks documented: `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `deprecated_sa_test.go` | 2: `TestSAs`, `TestSATestSuite` | `see expr` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |

### `validation/shell`

README: [`tests/validation/shell/README.md`](../tests/validation/shell/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `shell_test.go` | 2: `TestShell`, `TestShellTestSuite` | `validation` | P0 | —<br>*via helpers:* `rancher` | — |

### `validation/snapshot/capipnp/k3s`

README: [`tests/validation/snapshot/capipnp/k3s/README.md`](../tests/validation/snapshot/capipnp/k3s/README.md) · config blocks documented: `capipnp`, `logging`, `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `snapshot_restore_etcd_test.go` | 1: `TestCAPIPnPSnapshotRestoreEtcd` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/snapshot/capipnp/rke2`

README: [`tests/validation/snapshot/capipnp/rke2/README.md`](../tests/validation/snapshot/capipnp/rke2/README.md) · config blocks documented: `capipnp`, `logging`, `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `snapshot_restore_etcd_test.go` | 1: `TestCAPIPnPSnapshotRestoreEtcd` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |

### `validation/snapshot/k3s`

README: [`tests/validation/snapshot/k3s/README.md`](../tests/validation/snapshot/k3s/README.md) · config blocks documented: `logging`, `rancher`, `terraform`

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName`, `awsEC2Configs.awsEC2Config.awsSecurityGroups`, `awsEC2Configs.awsEC2Config.awsUser`, `awsEC2Configs.awsSecretAccessKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType` …+3; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `snapshot_recurring_test.go` | 1: `TestSnapshotRecurringRestores` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `snapshot_restore_all_imported_test.go` | 1: `TestSnapshotRestoreAll` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Terraform Config |
| `snapshot_restore_etcd_import_test.go` | 1: `TestSnapshotRestoreEtcdImported` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Terraform Config |
| `snapshot_restore_etcd_test.go` | 1: `TestSnapshotRestoreEtcd` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `snapshot_restore_k8s_upgrade_imported_test.go` | 1: `TestSnapshotRestoreK8sUpgradeImported` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Terraform Config |
| `snapshot_restore_k8s_upgrade_test.go` | 1: `TestSnapshotRestoreK8sUpgrade` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `snapshot_restore_upgrade_strategy_test.go` | 1: `TestSnapshotRestoreUpgradeStrategy` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `snapshot_retention_test.go` | 1: `TestAutomaticSnapshotRetention` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `clusterConfig`, `logging`, `rancher`, `snapshotInput` …+1 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager |
| `snapshot_s3_restore_import_test.go` | 1: `TestS3SnapshotRestoreImported` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Terraform Config |
| `snapshot_s3_restore_test.go` | 1: `TestS3SnapshotRestore` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config; S3 configuration in etcd section of cluster config |

### `validation/snapshot/rke2`

README: [`tests/validation/snapshot/rke2/README.md`](../tests/validation/snapshot/rke2/README.md) · config blocks documented: `logging`, `rancher`, `terraform`

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName`, `awsEC2Configs.awsEC2Config.awsSecurityGroups`, `awsEC2Configs.awsEC2Config.awsUser`, `awsEC2Configs.awsSecretAccessKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType` …+3; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `snapshot_recurring_test.go` | 1: `TestSnapshotRecurringRestores` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `snapshot_restore_all_imported_test.go` | 1: `TestSnapshotRestoreAll` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Terraform Config |
| `snapshot_restore_etcd_import_test.go` | 1: `TestSnapshotRestoreEtcdImported` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Terraform Config |
| `snapshot_restore_etcd_test.go` | 1: `TestSnapshotRestoreEtcd` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `snapshot_restore_k8s_upgrade_imported_test.go` | 1: `TestSnapshotRestoreK8sUpgradeImported` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Terraform Config |
| `snapshot_restore_k8s_upgrade_test.go` | 1: `TestSnapshotRestoreK8sUpgrade` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `snapshot_restore_upgrade_strategy_test.go` | 1: `TestSnapshotRestoreUpgradeStrategy` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `snapshot_restore_wins_test.go` | 1: `TestSnapshotRestoreWindows` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config |
| `snapshot_retention_test.go` | 1: `TestAutomaticSnapshotRetention` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `clusterConfig`, `logging`, `rancher`, `snapshotInput` …+1 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager |
| `snapshot_s3_restore_import_test.go` | 1: `TestS3SnapshotRestoreImported` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager<br>README: Terraform Config |
| `snapshot_s3_restore_test.go` | 1: `TestS3SnapshotRestore` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+5 | `rancher.clusterName` (existing cluster)<br>svc: S3 / S3-compatible bucket<br>package defaults + Secrets Manager<br>README: Cloud Credential; Cluster Config; Machine Config; S3 configuration in etcd section of cluster config |

### `validation/standalone`

README: [`tests/validation/standalone/README.md`](../tests/validation/standalone/README.md) · config blocks documented: `corralConfigs`, `corralPackages`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `corral_generic_test.go` | 2: `TestGenericCorralPackage`, `TestCorralStandaloneTestSuite` | `validation` | P3 | —<br>*via helpers:* `corralConfigs`, `corralPackages` | bin: `base64`, `corral`, `git`, `make`<br>uses: corral binary + corral packages |

### `validation/standalone/rke`

No README in this directory; parent README: [`tests/validation/standalone/README.md`](../tests/validation/standalone/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `rke_validations_test.go` | 2: `TestRKEValidations`, `TestRKEValidationsTestSuite` | `validation` | P2 | — | env: `PEM_FILE`, `PRIVATE_IP`, `PUBLIC_IP`, `REGISTRY`, `REGISTRY_PASSWORD` …+2 |

### `validation/steve/counts`

No README in this directory; parent README: [`tests/README.md`](../tests/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `kubeconfig_count_test.go` | 2: `TestKubeconfigCountsRespectOwnership`, `TestKubeconfigCountTestSuite` | `(none)` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster) |
| `token_count_test.go` | 2: `TestTokenCountsRespectOwnership`, `TestTokenCountTestSuite` | `(none)` | P0 | —<br>*via helpers:* `rancher` | — |

### `validation/steve/namespace_formatter`

No README in this directory; parent README: [`tests/README.md`](../tests/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `namespace_formatter_test.go` | 2: `TestImplicitNamespaceAccessRedactsMetadata`, `TestNamespaceFormatterTestSuite` | `(none)` | P0 | —<br>*via helpers:* `rancher` | — |

### `validation/steve/vai`

README: [`tests/validation/steve/vai/README.md`](../tests/validation/steve/vai/README.md) · config blocks documented: `rancher`

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `project_scoped_secret_duplicate_project_name_test.go` | 2: `TestProjectScopedSecretDuplicateProjectNames`, `TestProjectScopedSecretDuplicateProjectNameTestSuite` | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags |
| `vai_state_test.go` | 3: `TestVaiAlwaysEnabledVersions`, `TestVaiVersionErrors`, `TestVaiLegacyFeatureState` | `(none)` | P2 | —<br>*via helpers:* `rancher` | env: `RANCHER_CLIENT_DEBUG`<br>state: toggles feature flags |
| `vai_test.go` | 3: `TestVaiDisabled`, `TestVaiEnabled`, `TestVaiTestSuite` | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>state: toggles feature flags |

### `validation/steve/watch`

No README in this directory; parent README: [`tests/README.md`](../tests/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `ownership_watch_test.go` | 2: `TestSubscribeEventsRespectOwnership`, `TestOwnershipWatchTestSuite` | `(none)` | P0 | —<br>*via helpers:* `rancher` | — |

### `validation/upgrade/capipnp/k3s`

No README in this directory; parent README: [`tests/validation/upgrade/README.md`](../tests/validation/upgrade/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `kubernetes_test.go` | 1: `TestUpgradeCAPIPnPKubernetes` | `validation` | P2 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>package defaults + Secrets Manager |

### `validation/upgrade/capipnp/rke2`

No README in this directory; parent README: [`tests/validation/upgrade/README.md`](../tests/validation/upgrade/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `kubernetes_test.go` | 1: `TestUpgradeCAPIPnPKubernetes` | `validation` | P2 | —<br>*via helpers:* `awsCredentials`, `capipnp`, `clusterConfig`, `externalNodes`, `logging`, `rancher` …+2 | `rancher.clusterName` (existing cluster)<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>package defaults + Secrets Manager |

### `validation/upgrade/k3s`

No README in this directory; parent README: [`tests/validation/upgrade/README.md`](../tests/validation/upgrade/README.md)

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName`, `awsEC2Configs.awsEC2Config.awsSecurityGroups`, `awsEC2Configs.awsEC2Config.awsUser`, `awsEC2Configs.awsSecretAccessKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType` …+3; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `kubernetes_test.go` | 1: `TestUpgradeKubernetes` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+3 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager |

### `validation/upgrade/local`

No README in this directory; parent README: [`tests/validation/upgrade/README.md`](../tests/validation/upgrade/README.md)

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName`, `awsEC2Configs.awsEC2Config.awsSecurityGroups`, `awsEC2Configs.awsEC2Config.awsUser`, `awsEC2Configs.awsSecretAccessKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType` …+3; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `kubernetes_test.go` | 2: `TestUpgradeKubernetes`, `TestKubernetesUpgradeTestSuite` | `validation` | P3 | —<br>*via helpers:* `rancher`, `upgradeInput` | — |

### `validation/upgrade/rke2`

No README in this directory; parent README: [`tests/validation/upgrade/README.md`](../tests/validation/upgrade/README.md)

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName`, `awsEC2Configs.awsEC2Config.awsSecurityGroups`, `awsEC2Configs.awsEC2Config.awsUser`, `awsEC2Configs.awsSecretAccessKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType` …+3; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `cloud_provider_aws_migration_test.go` | 2: `TestAWS`, `TestCloudProviderMigrationTestSuite` | `validation` | P3 | `awsEC2Configs`, `clusterConfig`, `logging`, `rancher`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `sshPath`, `terraform` | `rancher.clusterName` (existing cluster)<br>uses: AWS EC2 API (live AWS access)<br>package defaults + Secrets Manager |
| `kubernetes_test.go` | 1: `TestUpgradeKubernetes` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+3 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager |
| `kubernetes_wins_test.go` | 1: `TestUpgradeWindowsKubernetes` | `validation` | P3 | —<br>*via helpers:* `awsCredentials`, `awsEC2Configs`, `capipnp`, `clusterConfig`, `externalNodes`, `logging` …+3 | `rancher.clusterName` (existing cluster)<br>package defaults + Secrets Manager |

### `validation/upgrade`

README: [`tests/validation/upgrade/README.md`](../tests/validation/upgrade/README.md) · config blocks documented: `amazonec2Config`, `awsCredentials`, `awsMachineConfigs`, `capipnp`, `chartUpgrade`, `clusterConfig`, `provisioningInput`, `rancher`, `vmwarevsphereConfig`, `vmwarevsphereCredentials`

Documented prerequisites:
- in-tree provider is enabled
- out-of-tree provider is supported with your selected kubernetes version

Defaults (`aws.yaml`) require: `awsCredentials.accessKey`, `awsCredentials.secretKey`, `awsEC2Configs.awsAccessKeyID`, `awsEC2Configs.awsEC2Config.awsAMI`, `awsEC2Configs.awsEC2Config.awsCICDInstanceTag`, `awsEC2Configs.awsEC2Config.awsSSHKeyName`, `awsEC2Configs.awsEC2Config.awsSecurityGroups`, `awsEC2Configs.awsEC2Config.awsUser`, `awsEC2Configs.awsSecretAccessKey`, `awsMachineConfigs.awsMachineConfig.ami`, `awsMachineConfigs.awsMachineConfig.sshUser`, `awsMachineConfigs.awsMachineConfig.volumeType` …+3; 0 CI placeholders.

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `workload_test.go` | 3: `TestWorkloadPreUpgrade`, `TestWorkloadPostUpgrade`, `TestWorkloadUpgradeTestSuite` | `validation` | P3 | `awsEC2Configs`, `clusterConfig`, `logging`, `rancher`<br>*via helpers:* `awsCredentials`, `capipnp`, `externalNodes`, `sshPath`, `terraform`, `terratest` …+1 | `rancher.clusterName` (existing cluster)<br>uses: AWS EC2 API (live AWS access); Terraform via tfp-automation (terratest runs the `terraform` binary); kubectl exec in cluster<br>package defaults + Secrets Manager |

### `validation/v2prov`

No README in this directory; parent README: [`tests/README.md`](../tests/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `encryption_key_rotation_test.go` | 3: `TestEncryptionKeyRotation`, `TestEncryptionKeyRotationWithVaiEnabled`, `TestEncryptionKeyRotation` | `validation` | P1 | —<br>*via helpers:* `rancher` | `rancher.clusterName` (existing cluster)<br>uses: environment flag (config key `environmentFlag`)<br>state: toggles feature flags |

### `validation/workloads`

No README in this directory; parent README: [`tests/README.md`](../tests/README.md)

| Test file | Tests | Tags (min) | Profile | Config keys | Other |
|---|---|---|---|---|---|
| `workload_test.go` | 5: `TestDeployments`, `TestCronjobs`, `TestDaemonsets` …+2 | `validation` | P2 | `logging`, `workloadConfigs`<br>*via helpers:* `awsCredentials`, `rancher` | `rancher.clusterName` (existing cluster)<br>helpers can load cloud config (provider-conditional) — not confirmed as required<br>package defaults + Secrets Manager |

## 11. Findings and quick wins for making tests easier to run

1. **10 files (26 tests) need only a Rancher URL and admin token (P0), and 55 more files need an existing cluster (P1).** Those 65 files need no cloud credentials, so they are the best candidates for a simple setup (an existing Rancher plus at most one cluster). Documenting a "minimal config" for them would remove much of the setup burden.
2. **136 files (214 tests) provision real cloud infrastructure (P3).** Most share the same AWS-shaped defaults, with 143 distinct `<…>` placeholders across the defaults files. A single documented "AWS profile" file, or a generated template of the exact keys, would help more than the current per-package READMEs.
   (27 further files are P2 only because helpers *can* load cloud config; some of them may in practice need cloud credentials.)
3. **Placeholders are not blocking.** Only `<required>` fails fast; `<HB_*>` placeholders just warn, so a test can start and fail late with a confusing literal value. A summary of the unresolved placeholders at startup would shorten triage.
4. **Config is spread over 97 READMEs and two mechanisms** (README YAML plus defaults files plus Secrets Manager). There is no single list of keys per test. This document's section 4 and 10 are a first draft of one.
5. **Two different Terraform-style tools are required.** tfp-automation runs `terraform`, and `interoperability/qainfraautomation` runs `tofu` plus Ansible. Standardising on one would remove an install requirement. tfp-automation also needs a local checkout of itself (`terratest.pathToRepo`) because it reads scripts from the repo tree.
6. **Several suites mutate shared state** (section 9) and must be run alone. Surfacing this per suite would help quality teams schedule them.
7. **Build-tag expressions are complex** (e.g. `(validation || infra.any || cluster.any || extended) && !sanity && !stress`). A table of which tag selects which tests would avoid trial and error.

### Open questions

- Several auth suites (SCIM, OIDC) document a minimum Rancher version in their README. Those are not encoded in build tags and are not listed per file here.
- `validation/recurring/*` and `validation/pipeline/*` are pipeline-oriented. They require Jenkins/GitHub Actions inputs that are not expressed in the test code.
- Hosted-provider suites (AKS/EKS/GKE) need cloud-specific credentials whose key names live in the READMEs rather than in code.
