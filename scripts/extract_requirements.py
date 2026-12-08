#!/usr/bin/env python3
"""Static extraction of the inputs/config each backend e2e test (tests/ repo) needs.
Usage: extract_requirements.py <repo-root> <out-json>
Heuristic, regex-based; no code is executed and no test/source file is modified."""
import os, re, sys, json, collections

ROOT = sys.argv[1]
T = os.path.join(ROOT, "tests")
SHEP = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, "shepherd")
TFP = sys.argv[4] if len(sys.argv) > 4 else os.path.join(ROOT, "tfp-automation")
MOD = "github.com/rancher/tests/"
EXTMODS = {"github.com/rancher/shepherd/": "shepherd/", "github.com/rancher/tfp-automation/": "tfp-automation/"}

# ---- constants of external modules (shepherd / tfp-automation are not vendored here) ----
EXT_CONSTS = {
    ("config", "ConfigEnvironmentKey"): "ENV:CATTLE_TEST_CONFIG",
    ("rancher", "ConfigurationFileKey"): "rancher",
    ("cloudcredentials", "AmazonEC2CredentialConfigurationFileKey"): "awsCredentials",
    ("ec2", "ConfigurationFileKey"): "awsEC2Configs",
    ("aks", "AKSClusterConfigConfigurationFileKey"): "aksClusterConfig",
    ("eks", "EKSClusterConfigConfigurationFileKey"): "eksClusterConfig",
    ("gke", "GKEClusterConfigConfigurationFileKey"): "gkeClusterConfig",
    ("tfpConfig", "TerraformConfigurationFileKey"): "terraform",
    ("config", "TerraformConfigurationFileKey"): "terraform",
    ("nodes", "ExternalNodeConfigConfigurationFileKey"): "externalNodeConfig",
    ("nodes", "SSHPathConfigurationKey"): "sshPath",
    ("logging", "LoggingKey"): "logging",
    ("oidcauth", "ConfigurationFileKey"): "oidc",
}
EXT_BY_NAME = {"ConfigEnvironmentKey": "ENV:CATTLE_TEST_CONFIG"}
CRED_KEYS = {  # shepherd cloudcredentials per provider
    "AWS": "awsCredentials", "Azure": "azureCredentials", "DigitalOcean": "digitalOceanCredentials", "Linode": "linodeCredentials",
    "Harvester": "harvesterCredentials", "Vsphere": "vmwarevsphereCredentials", "Google": "googleCredentials",
}
SERVICES = [  # keyword regex -> label (looked up in package non-test + test source, case-insens)
    (r"keycloak", "Keycloak server"), (r"openldap", "OpenLDAP server"), (r"activedirectory|active directory", "Active Directory server"),
    (r"harvester", "Harvester cluster"), (r"vsphere|vmware", "vSphere"), (r"longhorn", "Longhorn chart/images"),
    (r"stackstate", "StackState server"), (r"appco|application-collection|dp\.apps\.rancher", "SUSE AppCo registry creds"),
    (r"\bs3\b|minio", "S3 / S3-compatible bucket"), (r"qase", "Qase TestOps (reporting)"), (r"slack", "Slack webhook"),
    (r"gitrepo", "Git repo (Fleet GitRepo)"), (r"neuvector", "NeuVector chart/images"),
    (r"elemental", "Elemental operator"), (r"packer", "Packer (image build)"), (r"ansible", "Ansible"), (r"terraform", "Terraform"),
]
NOTABLE_IMPORTS = {
    "github.com/rancher/tfp-automation": "Terraform via tfp-automation (terratest runs the `terraform` binary)",
    "github.com/aws/aws-sdk-go": "AWS SDK (live AWS API access)",
    "github.com/Azure/azure-sdk": "Azure SDK", "cloud.google.com/go": "GCP SDK", "google.golang.org/api": "GCP SDK",
    "github.com/vmware/govmomi": "vSphere API", "golang.org/x/crypto/ssh": "SSH to nodes", "github.com/rancher/shepherd/extensions/ssh": "SSH to nodes",
    "github.com/rancher/shepherd/extensions/kubectl": "kubectl exec in cluster", "github.com/rancher/shepherd/extensions/harvester": "Harvester API",
    "github.com/rancher/shepherd/extensions/cloudcredentials": "cloud credentials",
    "github.com/go-ldap": "LDAP client", "github.com/crewjam/saml": "SAML client", "github.com/coreos/go-oidc": "OIDC client",
    "github.com/rancher/shepherd/extensions/provisioning": "downstream provisioning",
    "github.com/rancher/shepherd/clients/corral": "corral binary + corral packages",
    "github.com/rancher/shepherd/clients/ranchercli": "`rancher` CLI binary on PATH",
    "github.com/rancher/tests/actions/cli": "`rancher` CLI binary on PATH",
    "github.com/rancher/shepherd/clients/ec2": "AWS EC2 API (live AWS access)",
    "github.com/rancher/shepherd/clients/keycloak": "Keycloak server (admin API)",
    "github.com/rancher/shepherd/extensions/sshkeys": "SSH keys / SSH to nodes",
    "github.com/rancher/shepherd/pkg/nodes": "SSH to nodes",
    "github.com/rancher/shepherd/pkg/environmentflag": "environment flag (config key `environmentFlag`)",
}

# ---------- index source ----------
pkgs = {}  # key -> pkg; key = dir rel to tests/ for the tests module, "shepherd/<dir>" and "tfp-automation/<dir>" for the cloned modules
for root, prefix in ((T, ""), (SHEP, "shepherd/"), (TFP, "tfp-automation/")):
    if not os.path.isdir(root):
        print("WARN: missing", root)
        continue
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in (".git", "testdata", "node_modules", "vendor")]
        rel = os.path.relpath(dp, root)
        key = prefix + rel if rel != "." else (prefix.rstrip("/") or ".")
        gofiles = [f for f in fn if f.endswith(".go")]
        if not gofiles:
            continue
        pk = pkgs.setdefault(key, dict(dir=key, files={}, consts={}))
        for f in gofiles:
            src = open(os.path.join(dp, f), errors="ignore").read()
            pk["files"][f] = src
            for m in re.finditer(r'^\s*(?:const\s+)?([A-Za-z_]\w*)\s*(?:string)?\s*=\s*"([^"\n]*)"', src, re.M):
                pk["consts"].setdefault(m.group(1), m.group(2))

IMP_BLOCK = re.compile(r"import \((.*?)\n\)", re.S)
IMP_LINE = re.compile(r'^\s*(?:([\w.]+)\s+)?"([^"]+)"', re.M)


def imports(src):
    m = IMP_BLOCK.search(src)
    out = []
    body = m.group(1) if m else "\n".join(re.findall(r'^import\s+(?:\w+\s+)?"[^"]+"', src, re.M))
    for a, p in IMP_LINE.findall(body):
        alias = a or re.sub(r"^v\d+$", "", p.rsplit("/", 1)[-1]) or p.rsplit("/", 2)[-2]
        if not a and re.fullmatch(r"v\d+", p.rsplit("/", 1)[-1]):
            alias = p.rsplit("/", 2)[-2]
        out.append((alias, p))
    return out


def local_dir(path):
    if path.startswith(MOD):
        d = path[len(MOD):]
        return d if d in pkgs else None
    for m, pre in EXTMODS.items():
        if path.startswith(m):
            d = pre + path[len(m):]
            return d if d in pkgs else None
    return None


def resolve(expr, src_imps, pkgdir):
    expr = expr.strip().rstrip(",")
    if expr.startswith('"') and expr.endswith('"'):
        return expr.strip('"')
    if "." in expr:
        alias, name = expr.split(".", 1)
        for a, p in src_imps:
            if a == alias:
                d = local_dir(p)
                if d and name in pkgs[d]["consts"]:
                    v = pkgs[d]["consts"][name]
                    return "ENV:" + v if name == "ConfigEnvironmentKey" else v
        if name in EXT_BY_NAME:
            return EXT_BY_NAME[name]
        return None
    return pkgs[pkgdir]["consts"].get(expr)


def attrs_of(src, pkgdir):
    """attributes found in one file's source"""
    imps = imports(src)
    a = collections.defaultdict(set)
    for m in re.finditer(r"(?:LoadConfig|LoadObjectFromMap)\(\s*([\w.\"]+)", src):
        v = resolve(m.group(1), imps, pkgdir)
        if v:
            a["keys"].add(v)          # unresolved (variable) keys inside generic loaders are ignored
    for m in re.finditer(r"LoadCloudCredential\(\s*providers\.(\w+)", src):
        a["keys"].add(CRED_KEYS.get(m.group(1), f"?cred:{m.group(1)}"))
    for m in re.finditer(r'(?:Getenv|LookupEnv)\(\s*([\w."]+)', src):
        v = resolve(m.group(1), imps, pkgdir)
        a["env"].add(v.replace("ENV:", "") if v and v.startswith("ENV:") else (v or f"?{m.group(1)}"))
    if "ConfigEnvironmentKey" in src:
        a["env"].add("CATTLE_TEST_CONFIG")
    for m in re.finditer(r'(?:exec\.Command(?:Context)?\((?:ctx,\s*)?|\brun\(\s*)"([\w./-]+)"', src):
        a["tools"].add(m.group(1))
    for p, label in NOTABLE_IMPORTS.items():
        if any(i[1].startswith(p) for i in imps):
            a["libs"].add(label)
    if re.search(r"[Rr]ancherConfig\.ClusterName", src):
        a["flags"].add("existing-cluster")
    if re.search(r"shepherd/clients/rancher\"|session\.NewSession\(", src):
        a["flags"].add("rancher-client")
    if re.search(r"extensions/kubeapi/features|UpdateFeature|features\.Update|SetFeature", src):
        a["flags"].add("toggles-feature-flags")
    if re.search(r"extensions/kubeapi/settings|UpdateSetting|SetSetting|settings\.Update", src):
        a["flags"].add("modifies-settings")
    if re.search(r"[Rr]estart[A-Za-z]*\(|rollout|RolloutRestart|WaitForRancherRestart|WaitForRollout", src):
        a["flags"].add("restarts-rancher-or-workload")
    if not pkgdir.startswith(("shepherd/", "tfp-automation/")) and re.search(r"AdminPassword", src):
        a["keys"].add("rancher.adminPassword")
    if "LoadPackageDefaults" in src:
        a["flags"].add("package-defaults")
    if "LoadSecretsManagerDefaults" in src:
        a["flags"].add("aws-secrets-manager")
    if "VerifyCattleConfig" in src:
        a["flags"].add("verify-config")
    low = src.lower()
    for rx, label in SERVICES:
        if len(re.findall(rx, low)) >= 3:      # threshold avoids one-off mentions (e.g. provider lists)
            a["svc"].add(label)
    a["localimps"] = {d for _, p in imps for d in [local_dir(p)] if d}
    return a


pkg_attr = {}  # per directory, union over non-test files
pkg_test_attr = {}
for d, pk in pkgs.items():
    A = collections.defaultdict(set)
    for f, src in pk["files"].items():
        if f.endswith("_test.go"):
            continue
        for k, v in attrs_of(src, d).items():
            A[k] |= v
    pkg_attr[d] = A


def closure(d, seen=None):
    seen = seen if seen is not None else set()
    if d in seen or d not in pkg_attr:
        return seen
    seen.add(d)
    for x in pkg_attr[d]["localimps"]:
        closure(x, seen)
    return seen


# ---------- parse tests ----------
FUNC = re.compile(r"^func\s+(?:\((\w+)\s+\*?(\w+)\)\s+)?(Test\w+)\s*\(", re.M)
files = []
for d, pk in sorted(pkgs.items()):
    if not d.startswith(("validation", "actions", "interoperability")):
        continue
    for f, src in sorted(pk["files"].items()):
        if not f.endswith("_test.go"):
            continue
        tags = re.findall(r"^//go:build (.*)$", src, re.M)
        tests = []
        for m in FUNC.finditer(src):
            tests.append(dict(name=m.group(3), suite=m.group(2)))
        own = attrs_of(src, d)
        samepkg = collections.defaultdict(set)  # non-test files in the same dir (compiled together)
        for k, v in pkg_attr[d].items():
            samepkg[k] |= v
        helpers = collections.defaultdict(set)
        helper_from = collections.defaultdict(set)
        deps = set(own["localimps"]) | set(pkg_attr[d]["localimps"])   # depth-1 only (deeper closure over-attributes)
        deps.discard(d)
        for dep in sorted(deps):
            for k in ("keys", "env", "tools", "libs", "svc", "flags"):
                for v in pkg_attr[dep][k]:
                    helpers[k].add(v)
                    helper_from[(k, v)].add(dep)
        files.append(dict(file=os.path.relpath(os.path.join(T, d, f), ROOT), dir=d, imports=sorted(own["localimps"]), tags=tags[0] if tags else None, tests=tests,
                          own={k: sorted(v) for k, v in own.items() if k != "localimps"},
                          samepkg={k: sorted(v) for k, v in samepkg.items() if k != "localimps"},
                          helpers={k: sorted(v) for k, v in helpers.items()},
                          helper_from={f"{k}:{v}": sorted(s) for (k, v), s in helper_from.items()}))

# ---------- README parsing ----------
readme_req = {}  # dir -> {testfunc: {title, required[], run_cmds[]}}
for dp, dn, fn in os.walk(T):
    dn[:] = [d for d in dn if d not in (".git", "node_modules")]
    if "README.md" not in fn:
        continue
    rel = os.path.relpath(dp, T)
    txt = open(os.path.join(dp, "README.md"), errors="ignore").read()
    secs = re.split(r"^###\s+", txt, flags=re.M)[1:]
    m = {}
    for s in secs:
        title = s.split("\n", 1)[0].strip()
        rq = re.search(r"#### Required Configurations?:?\s*\n(.*?)(?=\n####|\n###|\Z)", s, re.S)
        req = []
        if rq:
            for line in rq.group(1).splitlines():
                mm = re.match(r"\s*(?:\d+\.|-|\*)\s*(.+)", line)
                if mm:
                    req.append(re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", mm.group(1)).strip())
        runs = re.findall(r"-run\s+\^?([A-Za-z0-9_|()]+)\$?", s)
        for r in runs:
            for name in r.strip("()").split("|"):
                m.setdefault(name, dict(title=title, required=req, readme=os.path.relpath(os.path.join(dp, "README.md"), ROOT)))
    pre = re.search(r"^#{1,3}\s*(?:Pre-?requisites?|Requirements?|Prerequisites)[^\n]*\n(.*?)(?=^#{1,3}\s|\Z)", txt, re.S | re.M | re.I)
    prelines = []
    if pre:
        for line in pre.group(1).splitlines():
            mm = re.match(r"\s*(?:\d+\.|-|\*)\s*(.+)", line)
            if mm:
                prelines.append(re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", mm.group(1)).strip()[:300])
    ym = re.findall(r"```ya?ml\n(.*?)```", txt, re.S)
    ykeys = sorted({k for b in ym for k in re.findall(r"^([A-Za-z]\w*):", b, re.M)})
    m["__meta__"] = dict(prereqs=prelines[:8], yaml_keys=ykeys, readme=os.path.relpath(os.path.join(dp, "README.md"), ROOT))
    readme_req[rel] = m

# attach README info
for f in files:
    for t in f["tests"]:
        d = f["dir"]
        hit = None
        while True:
            m = readme_req.get(d, {})
            hit = m.get(t["name"]) if t["name"] != "__meta__" else None
            hit = hit or (m.get(t["suite"]) if t["suite"] else None)
            if hit or d in ("", "."):
                break
            d = os.path.dirname(d) or "."
        t["readme"] = hit

# ---------- README YAML snippets for key reference ----------
snippets = collections.defaultdict(list)
for dp, dn, fn in os.walk(T):
    dn[:] = [d for d in dn if d not in (".git", "node_modules")]
    for x in fn:
        if x.lower().endswith(".md"):
            txt = open(os.path.join(dp, x), errors="ignore").read()
            for blk in re.findall(r"```ya?ml\n(.*?)```", txt, re.S):
                m = re.match(r"([A-Za-z][\w]*):", blk)
                if m:
                    snippets[m.group(1)].append((os.path.relpath(os.path.join(dp, x), ROOT), blk))

# ---------- defaults files ----------
def yaml_paths(txt):
    """minimal yaml walker: returns {dotted.path: value} for scalar leaves (handles nested maps & lists)"""
    out, stack = {}, []
    for raw in txt.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        ind = len(raw) - len(raw.lstrip())
        line = raw.strip()
        islist = line.startswith("- ")
        if islist:
            line = line[2:]
            ind += 2
        while stack and stack[-1][0] >= ind:
            stack.pop()
        m = re.match(r"([\w.\-]+):\s*(.*)$", line)
        if not m:
            if islist and stack:
                out[".".join(k for _, k in stack) + "[]"] = line.strip()
            continue
        key, val = m.group(1), m.group(2).split(" #")[0].strip()
        if val == "":
            stack.append((ind, key + ("[]" if False else "")))
        else:
            out[".".join([k for _, k in stack] + [key])] = val.strip('"')
            if islist:
                pass
    return out


defaults = []
defaults_by_dir = {}
for dp, dn, fn in os.walk(T):
    if os.path.basename(dp) == "defaults":
        for x in sorted(fn):
            if x.endswith(".yaml"):
                txt = open(os.path.join(dp, x)).read()
                paths = yaml_paths(txt)
                req = sorted(k for k, v in paths.items() if "<required>" in v)
                ph = sorted({(k, h) for k, v in paths.items() for h in re.findall(r"<([A-Za-z0-9_]+)>", v) if h != "required"})
                defaults_by_dir[os.path.relpath(os.path.join(dp, x), T)] = dict(required_paths=req, placeholders=sorted({h for _, h in ph}))
                defaults.append(dict(file=os.path.relpath(os.path.join(dp, x), ROOT), required_paths=req,
                                     required=sorted(set(re.findall(r"^\s*([\w]+):\s*\"?<required>", txt, re.M))),
                                     placeholders=sorted(set(re.findall(r"<([A-Za-z0-9_]+)>", txt)) - {"required"}),
                                     top_keys=re.findall(r"^([A-Za-z]\w*):", txt, re.M)))

for f in files:
    d = f["dir"]
    cands = []
    for base in (d, os.path.dirname(d)):
        dd = os.path.join(base, "defaults")
        cands += [k for k in defaults_by_dir if os.path.dirname(k) == dd]
    f["defaults_files"] = sorted(cands)
    f["defaults_required"] = sorted({r for k in cands if k.endswith("aws.yaml") or len(cands) == 1 for r in defaults_by_dir[k]["required_paths"]})
    f["defaults_placeholders"] = sorted({r for k in cands if k.endswith("aws.yaml") or len(cands) == 1 for r in defaults_by_dir[k]["placeholders"]})

# ---------- struct schemas for config keys ----------
def parse_structs(src):
    out = {}
    for m in re.finditer(r"^type\s+(\w+)\s+struct\s*\{", src, re.M):
        i, depth = m.end(), 1
        while i < len(src) and depth:
            depth += {"{": 1, "}": -1}.get(src[i], 0)
            i += 1
        body = src[m.end():i - 1]
        fields = []
        for line in body.splitlines():
            line = line.split("//")[0].rstrip()
            fm = re.match(r"\s*(\w+)\s+([\*\[\]\w.{}]+(?:\[[\w.\*]+\][\w.\*]*)?)\s*(?:`([^`]*)`)?\s*$", line)
            if not fm:
                continue
            tag = fm.group(3) or ""
            nm = re.search(r'(?:yaml|json):"([^",]+)', tag)
            fields.append(dict(go=fm.group(1), type=fm.group(2), name=nm.group(1) if nm else fm.group(1),
                               omitempty="omitempty" in tag, default=(re.search(r'default:"([^"]*)"', tag) or [None, None])[1]))
        out[m.group(1)] = fields
    return out

structs = {}
for d, pk in pkgs.items():
    for f, src in pk["files"].items():
        if f.endswith("_test.go"):
            continue
        for n, fl in parse_structs(src).items():
            structs[(d, n)] = fl

CALL = re.compile(r"(?:LoadConfig|LoadObjectFromMap)\(\s*([\w.\"]+)\s*,([^;\n]*)\)")
def find_type(src, var):
    ident = re.split(r"[.&*]", var.strip().lstrip("&*"))[-1]
    if not ident or not re.fullmatch(r"\w+", ident):
        return None
    for rx in (r"var\s+%s\s+\*?([\w.]+)", r"\b%s\s*:?=\s*new\(([\w.]+)\)", r"\b%s\s*:?=\s*&?([\w.]+)\{", r"\b%s\s+\*?([\w.]+)\s*(?:$|`|,|\))"):
        m = re.search(rx % re.escape(ident), src, re.M)
        if m and m.group(1) not in ("string", "map", "int", "bool", "interface"):
            return m.group(1)
    return None

key_types = collections.defaultdict(set)   # key -> {(pkgdir, StructName)}
for d, pk in pkgs.items():
    for f, src in pk["files"].items():
        imps = imports(src)
        for m in CALL.finditer(src):
            key = resolve(m.group(1), imps, d)
            if not key or key.startswith("ENV:"):
                continue
            args = [a.strip() for a in m.group(2).split(",")]
            t = find_type(src, args[-1]) if args else None
            if not t:
                continue
            if "." in t:
                alias, name = t.split(".", 1)
                tgt = next((local_dir(p) for a, p in imps if a == alias), None)
            else:
                alias, name, tgt = None, t, d
            if tgt and (tgt, name) in structs:
                key_types[key].add((tgt, name))

def expand(tgt, name, depth, seen=()):
    """flatten struct into [(path, type, optional, default)] up to depth"""
    rows = []
    for fl in structs.get((tgt, name), []):
        t = fl["type"].lstrip("*").replace("[]", "")
        row = dict(path=fl["name"], type=fl["type"], optional=fl["omitempty"] or fl["default"] is not None, default=fl["default"])
        rows.append(row)
        if depth > 0 and (tgt, t) not in seen and (tgt, t) in structs:
            for sub in expand(tgt, t, depth - 1, seen + ((tgt, name),)):
                rows.append(dict(sub, path=fl["name"] + "." + sub["path"]))
        elif depth > 0 and "." in t:
            alias, nm = t.split(".", 1)
            # resolve alias via any file in this package
            for f2, src2 in pkgs[tgt]["files"].items():
                tg2 = next((local_dir(p) for a, p in imports(src2) if a == alias), None)
                if tg2:
                    if (tg2, nm) in structs and (tg2, nm) not in seen:
                        for sub in expand(tg2, nm, depth - 1, seen + ((tgt, name),)):
                            rows.append(dict(sub, path=fl["name"] + "." + sub["path"]))
                    break
    return rows

schemas = {}
for key, ts in key_types.items():
    if key.startswith("?"):
        continue
    definers = {d for d, pk in pkgs.items() if any(v == key and re.search(r"Key$", n) for n, v in pk["consts"].items())}
    ordered = sorted(ts, key=lambda t: (t[0] not in definers, t))
    schemas[key] = [dict(struct=f"{tgt}.{name}", fields=expand(tgt, name, 2)) for tgt, name in ordered]

json.dump(dict(schemas=schemas, files=files, readmes={k: v for k, v in readme_req.items()}, snippets={k: [(a, b[:600]) for a, b in v[:3]] for k, v in snippets.items()}, defaults=defaults,
               pkg_attr={d: {k: sorted(v) for k, v in a.items() if k != "localimps"} for d, a in pkg_attr.items() if d.startswith(("actions", "interoperability", "shepherd/", "tfp-automation/"))}),
          open(sys.argv[2], "w"), indent=1)
print(len(files), "test files;", sum(len(f["tests"]) for f in files), "test funcs;", len(defaults), "defaults files;", len(readme_req), "readmes")
