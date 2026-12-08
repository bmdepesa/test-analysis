#!/usr/bin/env python3
"""Render test-analysis/test-run-requirements.md (+ .json) from requirements_raw.json.
Usage: build_requirements_md.py <repo-root> <raw.json> <out-dir>"""
import os, re, sys, json, collections, itertools

ROOT, RAW, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
j = json.load(open(RAW))
files, readmes, snippets, defaults = j["files"], j["readmes"], j["snippets"], j["defaults"]

# ---------------- knowledge tables ----------------
KEY_DOC = {
 "rancher": ("Connection to the Rancher server under test (shepherd client).", "host, adminToken (both required); insecure, cleanup, clusterName, adminPassword, caFile (optional)"),
 "clusterConfig": ("Downstream cluster definition used by provisioning/RBAC/workload helpers.", "provider, nodeProvider, kubernetesVersion, cni, machinePools[], advanced settings"),
 "provisioningInput": ("Legacy provisioning test matrix (providers, CNIs, k8s versions, node roles).", "rke2KubernetesVersion, k3sKubernetesVersion, cni, providers, nodeProviders, machinePools"),
 "logging": ("Test logger level.", "level"),
 "terraform": ("Terraform settings (tfp-automation) for custom/airgap/proxy/IPv6 clusters, auth-provider setup and Rancher HA.", "provider, module, cni, resourcePrefix, privateKeyPath, awsCredentials, awsConfig, standalone/*, ..."),
 "awsCredentials": ("AWS cloud credential for node-driver clusters.", "accessKey, secretKey, defaultRegion"),
 "azureCredentials": ("Azure cloud credential.", "clientId, clientSecret, subscriptionId, environment"),
 "googleCredentials": ("GCP cloud credential.", "authEncodedJson"),
 "digitalOceanCredentials": ("DigitalOcean cloud credential.", "accessToken"),
 "linodeCredentials": ("Linode cloud credential.", "token"),
 "harvesterCredentials": ("Harvester cloud credential.", "clusterId, clusterType, kubeconfigContent"),
 "vmwarevsphereCredentials": ("vSphere cloud credential.", "username, password, vcenter, vcenterPort"),
 "awsMachineConfigs": ("EC2 machine pool templates for node-driver clusters.", "region, awsMachineConfig[] (ami, instanceType, vpcId, subnetId, sshUser, ...)"),
 "azureMachineConfigs": ("Azure machine pool templates.", "azureMachineConfig[]"),
 "doMachineConfigs": ("DigitalOcean machine pool templates.", "doMachineConfig[]"),
 "linodeMachineConfigs": ("Linode machine pool templates.", "linodeMachineConfig[]"),
 "harvesterMachineConfigs": ("Harvester machine pool templates.", "harvesterMachineConfig[]"),
 "vmwarevsphereMachineConfigs": ("vSphere machine pool templates.", "vmwarevsphereMachineConfig[]"),
 "awsEC2Configs": ("EC2 instances created directly by tests (custom clusters, registries, bastion hosts).", "awsAccessKeyID, awsSecretAccessKey, awsEC2Config[] (awsAMI, awsSSHKeyName, awsSecurityGroups, awsUser, ...)"),
 "externalNodes": ("Pre-provisioned/external nodes for custom clusters (shepherd `pkg/nodes`).", "nodes[] with IPs and SSH details"),
 "terratest": ("Terraform test run settings (tfp-automation): node pools, provisioning, snapshots, `pathToRepo`.", "pathToRepo, kubernetesVersion, nodepools, ..."),
 "tfexec": ("Terraform exec client settings (shepherd).", ""),
 "k3d": ("k3d local cluster settings (shepherd).", ""),
 "harvester": ("Harvester client settings (shepherd).", ""),
 "flags": ("Environment flags that gate tests (shepherd `pkg/environmentflag`).", ""),
 "corralPackages": ("Corral package images and options.", ""),
 "corralConfigs": ("Corral configuration variables.", ""),
 "openLDAP": ("OpenLDAP server settings (shepherd `clients/rancher/auth/openldap`).", ""),
 "activeDirectory": ("Active Directory server settings (shepherd).", ""),
 "alibabaCredentials": ("Alibaba cloud credential.", ""),
 "sshPath": ("Location of SSH keys used to reach nodes.", "sshPath"),
 "scalingInput": ("Node scaling parameters.", "nodePools, machinePools, hosted cluster scaling options"),
 "upgradeInput": ("Kubernetes upgrade targets.", "clusters[] (name, versionToUpgrade, isLatestVersion)"),
 "snapshotInput": ("Etcd snapshot test parameters.", "upgradeKubernetesVersion, snapshotRestore, controlPlaneUnavailableValue, ..."),
 "rbacInput": ("Test users/roles for RBAC suites.", "role-to-user mapping"),
 "registryInput": ("Private/global registry settings for registries tests.", "registry URLs and credentials"),
 "workloadConfigs": ("Workload test defaults (images, ports).", "workload image / port settings"),
 "openLdapAuthInput": ("OpenLDAP server + test users for auth-provider suites (key from actions/auth).", "hostname, serviceAccount, users[], groups[], ..."),
 "activeDirectoryAuthInput": ("Active Directory server + test users (key from actions/auth).", "hostname, serviceAccount, users[], ..."),
 "scimInput": ("SCIM suite options.", "buildType (prime|community)"),
 "oidc": ("Rancher OIDC provider suite client settings.", "clientName, redirectURI, adminUsername, adminPassword"),
 "metaProxyInput": ("Meta proxy suite inputs.", "allow-list targets, headers"),
 "stackstateConfigs": ("StackState (observability) server access.", "url, apiKey/token, clusterNames"),
 "backupRestoreInput": ("Rancher backup/restore chart inputs (S3/storage).", "bucket, region, credentials"),
 "monitoringTest": ("Monitoring chart test options.", "chart version, alertmanager settings"),
 "neuvectorTest": ("NeuVector hardened test options.", "uiPluginChartsURL, version"),
 "prime": ("Prime-only test options.", "registry/charts settings"),
 "templateChart": ("Chart-based cluster template test options.", "chart name, repo"),
 "capipnp": ("CAPI provider (capipnp) test options.", "provider/settings"),
 "tenantRanchers": ("Hosted-tenant Rancher instances.", "host/token per tenant"),
 "qaInfraAutomation": ("QA infra automation (tofu/ansible) settings.", "repo path, modules"),
 "gitRepo": ("Fleet GitRepo spec used by fleet suites.", "repo, branch, paths"),
 "longhorn": ("Longhorn chart test settings.", "project, storageClass"),
 "aksClusterConfig": ("AKS hosted cluster config.", "..."),
 "eksClusterConfig": ("EKS hosted cluster config.", "..."),
 "gkeClusterConfig": ("GKE hosted cluster config.", "..."),
 "ha": ("Rancher HA install settings (pipeline).", "..."),
 "clusters": ("Pipeline clusters list.", "..."),
 "releaseUpgrade": ("Release upgrade pipeline settings.", "..."),
 "testCases": ("Qase test case mapping.", "..."),
}
BASELINE = {"rancher", "logging"}
CLOUD_KEYS = {"terraform", "terratest", "awsEC2Configs", "externalNodes", "capipnp", "aksClusterConfig", "eksClusterConfig", "gkeClusterConfig"}
def is_cloud_key(k): return k in CLOUD_KEYS or k.endswith("Credentials") or k.endswith("MachineConfigs")
PROFILE = {0: "P0 Rancher only", 1: "P1 + existing cluster", 2: "P2 + extra config/service", 3: "P3 + cloud infrastructure"}

TAG_IDS = None
def eval_tags(expr, on):
    """evaluate go:build expr with set `on` true; returns bool"""
    toks = re.findall(r"\(|\)|\|\||&&|!|[A-Za-z0-9_.]+", expr)
    pos = 0
    def parse_or():
        nonlocal pos
        v = parse_and()
        while pos < len(toks) and toks[pos] == "||":
            pos += 1; r = parse_and(); v = v or r
        return v
    def parse_and():
        nonlocal pos
        v = parse_not()
        while pos < len(toks) and toks[pos] == "&&":
            pos += 1; r = parse_not(); v = v and r
        return v
    def parse_not():
        nonlocal pos
        if toks[pos] == "!":
            pos += 1; return not parse_not()
        if toks[pos] == "(":
            pos += 1; v = parse_or(); pos += 1; return v
        t = toks[pos]; pos += 1; return t in on
    return parse_or()

def minimal_tags(expr):
    if not expr: return "(none — runs with plain `go test`)"
    ids = sorted(set(re.findall(r"[A-Za-z][A-Za-z0-9_.]*", expr)), key=lambda x: (x != "validation", x))
    if eval_tags(expr, set()): return "(none)"
    for n in (1, 2):
        for combo in itertools.combinations(ids, n):
            if eval_tags(expr, set(combo)):
                return ",".join(combo)
    return "see expr"

# ---------------- per-file synthesis ----------------
def U(*lists):
    out = []
    for l in lists:
        for x in l or []:
            if x not in out: out.append(x)
    return out

summary = []
for f in files:
    own, same, hp = f["own"], f["samepkg"], f["helpers"]
    keys_d = U(own.get("keys"), same.get("keys"))
    keys_h = [k for k in hp.get("keys", []) if k not in keys_d]
    env = U(own.get("env"), same.get("env"), hp.get("env"))
    env = [e for e in env if e != "CATTLE_TEST_CONFIG" and not e.startswith("?") and not e.startswith("QASE_")]   # QASE_* = optional reporting
    tools = U(own.get("tools"), same.get("tools"), hp.get("tools"))
    libs = U(own.get("libs"), same.get("libs"))
    libs_h = [x for x in hp.get("libs", []) if x not in libs]
    svc = U(own.get("svc"), same.get("svc"))
    svc = [x for x in svc if x not in ("Qase TestOps (reporting)", "Slack webhook")]  # reporting is optional & noisy
    flags = U(own.get("flags"), same.get("flags"), hp.get("flags"))
    need_cluster = "existing-cluster" in flags
    cluster_src = "code" if need_cluster else ""
    a = f["dir"]
    while a not in ("", ".") and "__meta__" not in readmes.get(a, {}): a = os.path.dirname(a) or "."
    pre = readmes.get(a, {}).get("__meta__", {}).get("prereqs", []) if a in readmes else []
    if not need_cluster and any(re.search(r"existing cluster|downstream cluster", p_, re.I) and not re.search(r"without (any )?downstream", p_, re.I) for p_ in pre):
        need_cluster, cluster_src = True, "README"
    GENERIC = {"rancher", "logging", "clusterConfig", "provisioningInput", "workloadConfigs"}
    # README required lines
    rd = []
    for t in f["tests"]:
        if t.get("readme"): rd = U(rd, t["readme"]["required"])
    rd_txt = " ".join(rd).lower()
    cloud_strong = any(is_cloud_key(k) for k in keys_d) or any("Credentials" in r or r.startswith("awsCredentials") for r in f["defaults_required"]) \
        or bool(re.search(r"cloud credential|machine config|terraform|tfp", rd_txt)) or any("Terraform" in x or "EC2" in x or "corral" in x for x in libs)
    cloud_weak = (not cloud_strong) and any(is_cloud_key(k) for k in keys_h)
    cloud = cloud_strong
    extra = [k for k in keys_d + keys_h if k not in GENERIC and not is_cloud_key(k) and k not in ("rancher.adminPassword",)] + (["rancher.adminPassword"] if "rancher.adminPassword" in keys_d else [])
    prof = 0
    if need_cluster: prof = 1
    if extra or svc or env or tools: prof = max(prof, 2)
    if cloud: prof = 3
    elif cloud_weak: prof = max(prof, 2)
    # clusterConfig alone means "creates cluster config" (cloud if provisioning) - treat as P2 unless cloud
    if "clusterConfig" in keys_d and prof < 2: prof = 2
    state = []
    if "toggles-feature-flags" in flags: state.append("toggles feature flags")
    if "modifies-settings" in flags: state.append("modifies Rancher settings")
    if "restarts-rancher-or-workload" in own.get("flags", []) + same.get("flags", []): state.append("may restart Rancher/workloads")
    f["synth"] = dict(profile=prof, keys_direct=keys_d, keys_helper=keys_h, env=env, tools=tools, libs=libs, libs_helper=libs_h, services=svc,
                      need_cluster=need_cluster, cluster_src=cluster_src, cloud=cloud, cloud_weak=cloud_weak, state=state, readme_required=rd, minimal_tags=minimal_tags(f["tags"]),
                      defaults_aware="package-defaults" in flags, secrets_manager="aws-secrets-manager" in flags, verify="verify-config" in flags)

by_prof = collections.Counter(f["synth"]["profile"] for f in files)
nfunc = sum(len(f["tests"]) for f in files)
funcs_by_prof = collections.Counter()
for f in files: funcs_by_prof[f["synth"]["profile"]] += len(f["tests"])

# ---------------- markdown ----------------
def code(x): return f"`{x}`"
def cell(lst, n=8):
    if not lst: return "—"
    s = ", ".join(code(x) for x in lst[:n])
    return s + (f" …+{len(lst)-n}" if len(lst) > n else "")

md = []
A = md.append
A("# Inputs and configuration required to run the backend e2e tests")
A("")
A("Scope: the Go end-to-end tests in `tests/` (287 test files, 1,508 test functions). `rancher/tests/` is not covered here.")
A("")
A("**How this was produced.** The listing comes from static analysis of the test code, the helper packages in `tests/actions` and `tests/interoperability`, the **shepherd** and **tfp-automation** repositories, the 97 READMEs and the 42 `defaults/*.yaml` files. Nothing was run, and no test or source file was changed. "
  "Treat it as a map to verify, not a guarantee. The main limits are:")
A("")
A("- Helper packages are followed **one level deep**. Deeper helpers (for example provider-specific machine configs) are covered by the README and defaults-file requirements, not by code tracing.")
A("- **shepherd** (`shepherd/`) and **tfp-automation** (`tfp-automation/`) at their local clones are now part of the analysis: their config constants, structs, environment variables and binaries are resolved from source. Behaviour that depends on their runtime state (for example registry lookups) is described but not executed.")
A("- Provider-conditional config (for example `awsMachineConfigs` only when `clusterConfig.provider: aws`) is shown as required if any code path loads it.")
A("- Service names come from keyword matches in the test package, so false positives are possible.")
A("")
A("## Contents")
A("")
for t in ["1. How tests receive their inputs", "2. Baseline needed by every test", "3. Run profiles (how hard is each test to run?)", "4. Configuration key reference",
          "5. Environment variables", "6. External tools and services", "7. Build tags", "8. Package defaults and placeholders", "9. Tests that change server state",
          "10. Per-package requirements", "11. Findings and quick wins for making tests easier to run"]:
    A(f"- [{t}](#{re.sub(r'[^a-z0-9 -]', '', t.lower()).replace(' ', '-')})")
A("")

# 1
A("## 1. How tests receive their inputs")
A("")
A("1. **One YAML config file**, whose path is given by the environment variable `CATTLE_TEST_CONFIG`. Shepherd loads it, and top-level keys such as `rancher`, `clusterConfig` and `awsCredentials` are read by the tests and helpers (see [section 4](#4-configuration-key-reference)).")
A("2. **Go build tags** select which tests compile (`-tags=validation` for most). See [section 7](#7-build-tags).")
A("3. **Package defaults.** 48 test files call `defaults.LoadPackageDefaults`. It merges the package's `defaults/<provider>.yaml`, then the parent's, under the user's file, with the user's values winning. The provider defaults to `aws`.")
A("   - `<required>` values must be supplied by the user. `VerifyCattleConfig` fails the test when one is left.")
A("   - `<HB_*>` and `<AWS_*>` values are placeholders the CI pipeline substitutes. Left in place they only produce warnings, but tests then run with a literal `<HB_...>` string.")
A("4. **AWS Secrets Manager.** 43 test files call `LoadSecretsManagerDefaults`. It fills `<placeholder>` values from AWS Secrets Manager when AWS credentials are configured (default credential chain first, then `awsCredentials` from the config), and it silently skips this if `awsCredentials.defaultRegion` is not set.")
A("5. **Environment variables** for a few suites (registries, AppCo, Rancher HA, upgrade pipeline). See [section 5](#5-environment-variables).")
A("6. **Test self-setup.** Most suites create their own users, projects and clusters through the Rancher API using the admin token and clean up with the session (unless `rancher.cleanup: false`).")
A("")
A("Example invocation (from the READMEs):")
A("")
A("```bash")
A("export CATTLE_TEST_CONFIG=/path/to/cattle-config.yaml")
A("gotestsum --format standard-verbose --packages=github.com/rancher/tests/validation/<pkg> \\")
A("  --junitfile results.xml -- -tags=validation -run '^Test<Suite>$' -timeout=1h -v")
A("```")
A("")

# 2
A("## 2. Baseline needed by every test")
A("")
A("Every suite creates a shepherd client (`rancher.NewClient`) and a session, so all of them need a reachable Rancher server and an admin credential:")
A("")
A("```yaml")
A("rancher:")
A('  host: "rancher.example.com"        # required')
A('  adminToken: "token-xxxxx:yyyy"     # required (admin API token)')
A("  insecure: true                     # default true: skip TLS verification")
A("  cleanup: true                      # default true: delete created resources at the end")
A('  clusterName: "downstream-name"     # default "": required by tests that use an existing cluster (P1)')
A('  adminPassword: "..."               # default "": needed by tests that log in as the admin user')
A('  caFile: ""                         # default "": CA bundle file for a private CA')
A('  caCerts: ""                        # default "": inline CA certificates')
A('  shellImage: ""                     # default "": override shell image (tests that use it)')
A("  rancherCLI: false                  # default false: set true to enable the legacy `rancher` CLI suite")
A("```")
A("")
A("Fields and defaults above are taken from `shepherd/clients/rancher/config.go` (`Config`). Shepherd loads the file with `config.LoadConfig`, applies `default:` tags and logs (does not fail) if the file or a key is missing, so a missing `rancher` block shows up later as a connection error.")
A("")
A("Also needed everywhere: Go toolchain (module requires Go 1.27), network access from the test runner to the Rancher host, and `gotestsum` if you use the documented commands.")
A("")

# 3
A("## 3. Run profiles (how hard is each test to run?)")
A("")
A("Each test file is placed in the *most demanding* profile that applies. The rules are heuristic; per-file evidence is in section 10.")
A("")
A("| Profile | Meaning | Test files | Test functions |")
A("|---|---|---|---|")
rules = {0: "Only `rancher.host` and `rancher.adminToken`. The suite creates what it needs on the Rancher server (users, projects, roles, settings).",
         1: "Also needs a **downstream or local cluster that already exists** (`rancher.clusterName`).",
         2: "Also needs extra config blocks, env vars, binaries or an **external service** (LDAP/AD/Keycloak, S3, registries, StackState, Harvester, Fleet git repo, ...).",
         3: "Also needs **cloud credentials / machine configs / Terraform / EC2 instances**: the test provisions real infrastructure."}
for p in range(4):
    A(f"| **{PROFILE[p]}** | {rules[p]} | {by_prof.get(p,0)} | {funcs_by_prof.get(p,0)} |")
A("")
A("Classification rules, in order:")
A("")
A("- **P3** if the file or its own package loads a cloud key (`*Credentials`, `*MachineConfigs`, `terraform`, `awsEC2Configs`, `capipnp`, `*ClusterConfig`), if the package's defaults file requires cloud credentials, if its README lists Cloud Credential, Machine Config or Terraform, or if it uses tfp-automation, the EC2 API or corral.")
A("- A file whose **only** cloud evidence is a direct helper package that can load cloud config (for example `actions/provisioning`, which loads every provider's machine config depending on `clusterConfig.provider`) stays at **P2** and is flagged \"helpers can load cloud config\" in section 10. Whether it really needs cloud access depends on the test body; verify before relying on it.")
A("- **P2** if it loads config keys beyond the generic set (`rancher`, `logging`, `clusterConfig`, `provisioningInput`, `workloadConfigs`) in its own package or direct helpers, reads env vars, runs external binaries, or matches a service keyword. A file that only uses `clusterConfig` is also P2.")
A("- **P1** if it reads `RancherConfig.ClusterName`, or its README prerequisites say an existing/downstream cluster is required.")
A("- Otherwise **P0**.")
A("")
A("Package-level view:")
A("")
A("| Package group | Files | P0 | P1 | P2 | P3 |")
A("|---|---|---|---|---|---|")
grp = collections.defaultdict(lambda: collections.Counter())
for f in files:
    parts = f["dir"].split("/")
    g = "/".join(parts[:3]) if parts[0] == "validation" and parts[1] in ("auth", "rbac", "provisioning", "recurring", "fleet", "charts") else "/".join(parts[:2])
    grp[g][f["synth"]["profile"]] += 1
for g in sorted(grp):
    c = grp[g]
    A(f"| `{g}` | {sum(c.values())} | {c[0] or ''} | {c[1] or ''} | {c[2] or ''} | {c[3] or ''} |")
A("")

# 4
schemas = j.get("schemas", {})
A("## 4. Configuration key reference")
A("")
A("Top-level keys in the `CATTLE_TEST_CONFIG` file. Field lists come from the Go config structs in this repo, **shepherd** and **tfp-automation** (the latter two now read from their local clones). "
  "Full field tables, including nested fields, are in the companion file [`test-run-requirements-config-schema.md`](test-run-requirements-config-schema.md). "
  "*Used by* counts test files that load the key in their own package or in a directly imported package (one level).")
A("")
kuse = collections.Counter(); khelp = collections.Counter()
for f in files:
    for k in f["synth"]["keys_direct"]: kuse[k] += 1
    for k in f["synth"]["keys_helper"]: khelp[k] += 1
allkeys = sorted(set(kuse) | set(khelp) | set(schemas), key=lambda k: (-(kuse[k] + khelp[k]), k))
allkeys = [k for k in allkeys if not k.startswith("?") and k != "rancher.adminPassword"]
A("| Key | Purpose | Go type | Top-level fields | Used by (own pkg / via imports) |")
A("|---|---|---|---|---|")
for k in allkeys:
    doc = KEY_DOC.get(k, ("", ""))
    sc = schemas.get(k, [])
    types = "<br>".join(f"`{x['struct']}`" for x in sc[:2]) or "—"
    top = []
    for x in sc[:1]:
        top = [fl["path"] for fl in x["fields"] if "." not in fl["path"]]
    fields = ", ".join(f"`{t}`" for t in top[:10]) + (f" …+{len(top)-10}" if len(top) > 10 else "") if top else (doc[1] or "—")
    A(f"| `{k}` | {doc[0] or '—'} | {types} | {fields} | {kuse[k]} / {khelp[k]} |")
A("")
A("`rancher.adminPassword` is read by the 6+ files that log in as the admin user; it is a field of the `rancher` block.")
A("")

# 5
A("## 5. Environment variables")
A("")
envs = collections.defaultdict(set)
for f in files:
    for e in f["synth"]["env"]: envs[e].add(f["file"])
A("| Variable | Needed by | Purpose / behaviour when unset |")
A("|---|---|---|")
A("| `CATTLE_TEST_CONFIG` | all suites | Path to the YAML config file. If unset, shepherd logs `No config file path provided` and loads an empty config. |")
A("| `QASE_AUTOMATION_TOKEN`, `QASE_SCHEMA_PREFIX`, `QASE_TEST_RUN_ID`, `QASE_PROJECT_ID`, `QASE_TEST_RUN_COMPLETE` | most provisioning/certificates/snapshot suites (via `actions/qase`) | **Optional.** Qase TestOps reporting. `UpdateSchemaParameters` logs a warning and skips when `QASE_SCHEMA_PREFIX` is empty. Not counted in the run profiles. |")
PURP = {"REGISTRY": "private registry host", "REGISTRY_USER": "registry user", "REGISTRY_PASSWORD": "registry password", "APPCO_USERNAME": "SUSE AppCo registry user",
        "APPCO_ACCESS_TOKEN": "SUSE AppCo access token", "KUBECONFIG": "kubeconfig path", "PEM_FILE": "SSH private key file", "PUBLIC_IP": "node public IP", "PRIVATE_IP": "node private IP",
        "RKE_VERSION": "RKE version"}
SHEP_ENV = {
 "RANCHER2_PROVIDER_VERSION": ("tfp-automation", "Pins the rancher2 Terraform provider version. **Optional.** If unset, the version is taken from `terraform.providerVersion(s)` in the config, then resolved automatically from the Terraform registry (or a local mirror) based on the Rancher server version, so the runner needs network access to `registry.terraform.io` unless a mirror is configured (`TF_CLI_CONFIG_FILE` / `~/.terraformrc`)."),
 "CLOUD_PROVIDER_VERSION": ("tfp-automation", "Version constraint written into the cloud provider block of generated Terraform (aws/azure/harvester/vsphere/...). Not validated; an empty value is passed through unchanged."),
 "LOCALS_PROVIDER_VERSION": ("tfp-automation", "Version constraint for the Terraform `local` provider in generated modules."),
 "KUBERNETES_PROVIDER_VERSION": ("tfp-automation", "Version constraint for the Terraform `kubernetes` provider."),
 "TF_CLI_CONFIG_FILE": ("tfp-automation", "Optional Terraform CLI config (provider mirror) used when resolving the rancher2 provider."),
 "RANCHER_CLIENT_DEBUG": ("shepherd", "`true` enables verbose Rancher API client logging. Optional."),
 "DISABLE_PROTOBUF": ("shepherd", "`true` disables protobuf encoding in the wrangler client. Optional."),
 "CATTLE_SYNC_ONLY_CHANGED_OBJECTS": ("shepherd", "Controls whether controllers re-sync only changed objects. Optional."),
 "JOB_NAME": ("tfp-automation reporting", "CI job name used in reports. Optional."), "BUILD_NUMBER": ("tfp-automation reporting", "CI build number. Optional."),
 "HISTORICAL_RETENTION_DAYS": ("tfp-automation reporting", "Report retention. Optional."), "GOPATH": ("tfp-automation / actions", "Used to locate repo paths (e.g. scripts, SSH keys)."),
}
for e in sorted(envs):
    if e in SHEP_ENV: continue
    A(f"| `{e}` | {', '.join(code(os.path.relpath(x, 'tests')) for x in sorted(envs[e])[:3])}{' …' if len(envs[e])>3 else ''} | {PURP.get(e,'')} |")
for e, (who, txt) in SHEP_ENV.items():
    use = sum(1 for f in files if e in f["synth"]["env"])
    A(f"| `{e}` | via {who}{f' ({use} test files import it)' if use else ''} | {txt} |")
A("")
A("Variables used only by CI pipeline code (for example `GITHUB_*`, `SLACK_WEBHOOK`, `HA_HOST`, `HA_TOKEN`, `RANCHER_VERSION`) are not needed by the validation suites themselves.")
A("")

# 6
A("## 6. External tools and services")
A("")
tools = collections.defaultdict(set); svcs = collections.defaultdict(set); libs = collections.defaultdict(set)
for f in files:
    for t in f["synth"]["tools"]: tools[t].add(f["file"])
    for t in f["synth"]["services"]: svcs[t].add(f["file"])
    for t in f["synth"]["libs"]: libs[t].add(f["file"])
A("### Binaries that must be on `PATH` (verified in test, shepherd and tfp-automation code)")
A("")
A("| Binary | Invoked by | Needed for | Test files that reach it |")
A("|---|---|---|---|")
tf_n = len([1 for f in files if any("Terraform via tfp" in x for x in f["synth"]["libs"])])
def nimp(sub): return len([1 for f in files if any(sub in x for x in f.get("imports", []))])
TOOLS = [
 ("terraform", "tfp-automation (via gruntwork terratest `terraform.InitAndApply…`; the repo never references `tofu`)", "Tests that build Terraform modules: custom/airgap/proxy/IPv6 clusters, auth-provider and RBAC setup via Terraform, Rancher HA", f"{tf_n} (via tfp-automation import)"),
 ("tofu", "`tests/interoperability/qainfraautomation` (`tofu init/apply/show`)", "QA infra automation (AWS/Harvester/Linode provisioning; Rancher HA install, NeuVector hardened)", f"{nimp('interoperability/qainfraautomation')} (direct import)"),
 ("ansible-playbook, ssh-add", "`tests/interoperability/qainfraautomation`", "Same as above", f"{nimp('interoperability/qainfraautomation')} (direct import)"),
 ("helm_v3", "shepherd `clients/helm` (binary name is hard-coded as `helm_v3`, not `helm`)", "Helm operations in `actions/kubeapi/helm` and shepherd chart helpers", f"{nimp('actions/kubeapi/helm')} import `actions/kubeapi/helm` directly"),
 ("k3d", "shepherd `clients/k3d`", "Local k3d cluster creation (only suites using the k3d client)", "—"),
 ("corral, git, make", "shepherd `clients/corral`", "Corral standalone suite (clones and builds `corral-packages`)", len(tools.get("corral", []))),
 ("rancher (CLI)", "shepherd `clients/ranchercli`, `actions/cli`", "CLI suites; the binary must already be installed, tests neither download nor pin it", len(tools.get("rancher", []))),
 ("kubectl", "`tests/actions`, tfp-automation (GKE ingress helper, `google-cloud-sdk/bin` on PATH)", "Suites running kubectl locally", len(tools.get("kubectl", []))),
 ("sh, base64", "`tests/actions` helpers", "Shell-outs in node/registry helpers", len(tools.get("sh", []))),
 ("packer", "`validation/recurring/imageupdater` (a tool, not a test)", "Image building for the recurring image updater", "0 tests"),
]
for t in TOOLS: A(f"| `{t[0]}` | {t[1]} | {t[2]} | {t[3]} |")
A("")
A("Also needed by tfp-automation runs: a **local checkout of the tfp-automation repo** (`terratest.pathToRepo`), because scripts such as `framework/set/resources/registries/rke2/init-server.sh` and `pipeline/scripts/build_qase_reporter.sh` are read from it, and, for `clusterConfig.pathToRepo`, a local checkout of the tests repo. The `tofu`-based qainfra module code is embedded at build time (no checkout needed).")
A("")
A("### Libraries that imply a live external system")
A("")
A("| What the code uses (in the test file or its own package) | Files |")
A("|---|---|")
for t in sorted(libs, key=lambda x: -len(libs[x])): A(f"| {t} | {len(libs[t])} |")
A("")
A("### External services (keyword-matched, direct only; false positives possible)")
A("")
A("| Service | Files | Examples |")
A("|---|---|---|")
for t in sorted(svcs, key=lambda x: -len(svcs[x])):
    A(f"| {t} | {len(svcs[t])} | {', '.join(code(os.path.relpath(x, 'tests/validation')) for x in sorted(svcs[t])[:2])} |")
A("")
A("### What tfp-automation needs beyond the config")
A("")
A("- Network access to `registry.terraform.io` (or a provider mirror) to download the `rancher2` and cloud providers.")
A("- SSH key files at `terraform.privateKeyPath` (and `windowsPrivateKeyPath` for Windows nodes) readable by the runner.")
A("- Cloud credentials under `terraform.<provider>Credentials` and infrastructure identifiers under `terraform.<provider>Config` (VPC, subnet, security groups, AMI, Route53 zone, ...); see the schema file for the exact field names. Note that the Terraform block uses different field names than the top-level `awsCredentials` block (`awsAccessKey`/`awsSecretKey` vs `accessKey`/`secretKey`).")
A("")

# 7
A("## 7. Build tags")
A("")
tagc = collections.Counter(f["tags"] or "(none)" for f in files)
A("Every test file has a `//go:build` constraint. The smallest `-tags` value that compiles each file is shown. The tag expression also excludes Rancher versions via `!2.x` gates, so the same file is skipped when you pass the matching version tag.")
A("")
A("| Tag expression | Minimal `-tags` | Files |")
A("|---|---|---|")
for t, n in tagc.most_common():
    A(f"| `{t}` | `{minimal_tags(None if t=='(none)' else t)}` | {n} |")
A("")
vg = collections.Counter(g for f in files for g in re.findall(r"!(2\.\d+)", f["tags"] or ""))
A("Version gates in use (a file is excluded when that tag is passed): " + ", ".join(f"`{k}` ({v} files)" for k, v in sorted(vg.items(), key=lambda kv: [int(x) for x in kv[0].split('.')])) + ".")
A("")

# 8
A("## 8. Package defaults and placeholders")
A("")
A("Defaults live in `defaults/<provider>.yaml` beside the tests and in the parent directory. Values marked `<required>` must be supplied by the user. Placeholders such as `<HB_AWS_VPC_ID>` are filled by CI or by AWS Secrets Manager.")
A("")
A("| Defaults file | `<required>` values | Distinct `<…>` placeholders |")
A("|---|---|---|")
for d in sorted(defaults, key=lambda x: x["file"]):
    A(f"| `{d['file']}` | {cell(d['required_paths'], 6)} | {len(d['placeholders'])} |")
A("")
allph = collections.Counter()
for d in defaults:
    for p in d["placeholders"]: allph[p] += 1
A(f"Most common placeholders (across {len(defaults)} files, {len(allph)} distinct): " + ", ".join(f"`{p}`" for p, _ in allph.most_common(25)) + ".")
A("")

# 9
A("## 9. Tests that change server state")
A("")
A("These suites change shared Rancher state and so cannot be safely run in parallel with others or against a shared environment. They are detected from imports/calls to feature/setting helpers or restart/rollout logic. Not exhaustive.")
A("")
A("| File | Effect |")
A("|---|---|")
for f in files:
    if f["synth"]["state"]:
        A(f"| `{os.path.relpath(f['file'], 'tests/validation')}` | {', '.join(f['synth']['state'])} |")
A("")
A("README notes on state changes: the OIDC suite toggles the `oidc-provider` feature flag and restarts Rancher (restored on cleanup); the SCIM audit suite turns on audit logging at level 2, which restarts Rancher. Their READMEs say the original state is restored on teardown.")
A("")

# 10
A("## 10. Per-package requirements")
A("")
A("For each test package: documentation, then one row per test file. Columns:")
A("")
A("- **Tests**: functions (suite methods are run through their `Test…Suite` entry point).")
A("- **Profile**: from section 3.")
A("- **Config keys**: keys loaded in the file or its package. *Via helpers*: keys loaded by directly imported helper packages (possibly provider-conditional).")
A("- **Other**: env vars, binaries, libraries, services, state changes, README-required configuration.")
A("")
dirs = collections.OrderedDict()
for f in sorted(files, key=lambda x: x["file"]): dirs.setdefault(f["dir"], []).append(f)
for d, fs in dirs.items():
    A(f"### `{d}`")
    A("")
    meta = readmes.get(d, {}).get("__meta__")
    if meta:
        A(f"README: [`{meta['readme']}`](../{meta['readme']})" + (f" · config blocks documented: {cell(meta['yaml_keys'], 12)}" if meta["yaml_keys"] else ""))
        if meta["prereqs"]:
            A("")
            A("Documented prerequisites:")
            for p in meta["prereqs"]: A(f"- {p}")
    else:
        # nearest ancestor README
        a = d
        while a not in ("", ".") and a not in readmes: a = os.path.dirname(a) or "."
        if a in readmes and "__meta__" in readmes[a]:
            A(f"No README in this directory; parent README: [`{readmes[a]['__meta__']['readme']}`](../{readmes[a]['__meta__']['readme']})")
        else:
            A("No README found.")
    f0 = fs[0]
    if f0["defaults_required"]:
        A("")
        A(f"Defaults (`{', '.join(os.path.basename(x) for x in f0['defaults_files'])}`) require: {cell(f0['defaults_required'], 12)}; {len(f0['defaults_placeholders'])} CI placeholders.")
    A("")
    A("| Test file | Tests | Tags (min) | Profile | Config keys | Other |")
    A("|---|---|---|---|---|---|")
    for f in fs:
        s = f["synth"]
        names = [t["name"] for t in f["tests"]]
        tcell = f"{len(names)}: " + ", ".join(code(n) for n in names[:3]) + (f" …+{len(names)-3}" if len(names) > 3 else "")
        kc = cell(s["keys_direct"], 6)
        if s["keys_helper"]:
            kc += f"<br>*via helpers:* {cell(s['keys_helper'], 6)}"
        other = []
        if s["need_cluster"]: other.append("`rancher.clusterName` (existing cluster" + (", per README" if s["cluster_src"] == "README" else "") + ")")
        if s["env"]: other.append("env: " + cell(s["env"], 5))
        if s["tools"]: other.append("bin: " + cell(s["tools"], 4))
        if s["libs"]: other.append("uses: " + "; ".join(s["libs"][:3]))
        if s["services"]: other.append("svc: " + "; ".join(s["services"][:4]))
        if s["cloud_weak"]: other.append("helpers can load cloud config (provider-conditional) — not confirmed as required")
        if s["state"]: other.append("state: " + ", ".join(s["state"]))
        if s["defaults_aware"]: other.append("package defaults" + (" + Secrets Manager" if s["secrets_manager"] else ""))
        if s["readme_required"]: other.append("README: " + "; ".join(s["readme_required"][:5]))
        A(f"| `{os.path.basename(f['file'])}` | {tcell} | `{s['minimal_tags']}` | {PROFILE[s['profile']].split(' ')[0]} | {kc} | {'<br>'.join(other) or '—'} |")
    A("")

# 11
A("## 11. Findings and quick wins for making tests easier to run")
A("")
n_helper_only = sum(1 for f in files if f["synth"]["profile"] == 0)
n_nodef = sum(1 for f in files if f["synth"]["profile"] >= 2 and not f["defaults_files"])
weak = sum(1 for f in files if f["synth"]["cloud_weak"])
A(f"1. **{by_prof.get(0,0)} files ({funcs_by_prof.get(0,0)} tests) need only a Rancher URL and admin token (P0), and {by_prof.get(1,0)} more files need an existing cluster (P1).** Those {by_prof.get(0,0)+by_prof.get(1,0)} files need no cloud credentials, so they are the best candidates for a simple setup (an existing Rancher plus at most one cluster). Documenting a \"minimal config\" for them would remove much of the setup burden.")
A(f"2. **{by_prof.get(3,0)} files ({funcs_by_prof.get(3,0)} tests) provision real cloud infrastructure (P3).** Most share the same AWS-shaped defaults, with {len(allph)} distinct `<…>` placeholders across the defaults files. A single documented \"AWS profile\" file, or a generated template of the exact keys, would help more than the current per-package READMEs.")
A(f"   ({weak} further files are P2 only because helpers *can* load cloud config; some of them may in practice need cloud credentials.)")
A("3. **Placeholders are not blocking.** Only `<required>` fails fast; `<HB_*>` placeholders just warn, so a test can start and fail late with a confusing literal value. A summary of the unresolved placeholders at startup would shorten triage.")
A("4. **Config is spread over 97 READMEs and two mechanisms** (README YAML plus defaults files plus Secrets Manager). There is no single list of keys per test. This document's section 4 and 10 are a first draft of one.")
A("5. **Two different Terraform-style tools are required.** tfp-automation runs `terraform`, and `interoperability/qainfraautomation` runs `tofu` plus Ansible. Standardising on one would remove an install requirement. tfp-automation also needs a local checkout of itself (`terratest.pathToRepo`) because it reads scripts from the repo tree.")
A("6. **Several suites mutate shared state** (section 9) and must be run alone. Surfacing this per suite would help quality teams schedule them.")
A("7. **Build-tag expressions are complex** (e.g. `(validation || infra.any || cluster.any || extended) && !sanity && !stress`). A table of which tag selects which tests would avoid trial and error.")
A("")
A("### Open questions")
A("")
A("- Several auth suites (SCIM, OIDC) document a minimum Rancher version in their README. Those are not encoded in build tags and are not listed per file here.")
A("- `validation/recurring/*` and `validation/pipeline/*` are pipeline-oriented. They require Jenkins/GitHub Actions inputs that are not expressed in the test code.")
A("- Hosted-provider suites (AKS/EKS/GKE) need cloud-specific credentials whose key names live in the READMEs rather than in code.")
A("")
open(os.path.join(OUT, "test-run-requirements.md"), "w").write("\n".join(md))

# JSON companion
json.dump([dict(file=f["file"], tests=[t["name"] for t in f["tests"]], build_tags=f["tags"], minimal_tags=f["synth"]["minimal_tags"], profile=PROFILE[f["synth"]["profile"]],
                config_keys_direct=f["synth"]["keys_direct"], config_keys_via_helpers=f["synth"]["keys_helper"], env=f["synth"]["env"], binaries=f["synth"]["tools"],
                libs=f["synth"]["libs"], services=f["synth"]["services"], needs_existing_cluster=f["synth"]["need_cluster"], cloud=f["synth"]["cloud"],
                state_changes=f["synth"]["state"], defaults_files=f["defaults_files"], defaults_required=f["defaults_required"], readme_required=f["synth"]["readme_required"])
           for f in files], open(os.path.join(OUT, "test-run-requirements.json"), "w"), indent=1)
print("profiles", dict(by_prof), "funcs", dict(funcs_by_prof))

# ---------------- config schema appendix ----------------
users = collections.defaultdict(set)
for f in files:
    for k in f["synth"]["keys_direct"] + f["synth"]["keys_helper"]:
        users[k].add(os.path.dirname(os.path.relpath(f["file"], "tests")))
req_by_key = collections.defaultdict(set)
for d in defaults:
    for r in d["required_paths"]:
        req_by_key[r.split(".")[0]].add(r)
S = ["# Config schema for `CATTLE_TEST_CONFIG`", "",
     "Generated from the Go config structs in `tests/`, `shepherd/` and `tfp-automation/`. Each section is one top-level key of the test config YAML. "
     "Nested structs are expanded to two levels. Companion to [`test-run-requirements.md`](test-run-requirements.md).", "",
     "How to read the columns:", "",
     "- **Default**: value from the struct's `default:` tag (applied by shepherd when the field is absent).",
     "- **omitempty**: field is optional in serialisation. This is a hint, not proof that the test works without it. Fields with no default and no omitempty are *probably* needed when the key is used.",
     "- **Required by defaults**: `<required>` placeholders in the `defaults/*.yaml` files, which `VerifyCattleConfig` enforces.", ""]
for k in sorted(schemas, key=lambda x: (-len(users.get(x, [])), x)):
    for sc in schemas[k]:
        S.append(f"## `{k}`")
        S.append("")
        S.append(f"Go type: `{sc['struct']}` · loaded by test packages: {len(users.get(k, []))}" + (f" (e.g. {', '.join('`'+x+'`' for x in sorted(users[k])[:4])})" if users.get(k) else ""))
        if req_by_key.get(k):
            S.append("")
            S.append("Required by defaults files: " + ", ".join(f"`{x}`" for x in sorted(req_by_key[k])[:12]) + (" …" if len(req_by_key[k]) > 12 else ""))
        S.append("")
        S.append("| Field | Type | Default | omitempty |")
        S.append("|---|---|---|---|")
        for fl in sc["fields"]:
            S.append(f"| `{fl['path']}` | `{fl['type']}` | {('`'+fl['default']+'`') if fl['default'] not in (None, '') else ('`\"\"`' if fl['default'] == '' else '')} | {'yes' if fl['optional'] and fl['default'] is None else ''} |")
        S.append("")
open(os.path.join(OUT, "test-run-requirements-config-schema.md"), "w").write("\n".join(S))
