#!/usr/bin/env python3
"""Builds test-analysis/*.json and *.md.  Usage: build_analysis.py <repo-root> <out-dir>
Requires /tmp/tests_raw.json from extract_tests.py (or re-run it)."""
import os, re, sys, json, collections, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from model import *

ROOT, OUT = sys.argv[1], sys.argv[2]
raw_path = os.path.join(OUT, "scripts", "tests_raw.json")
subprocess.check_call([sys.executable, os.path.join(OUT, "scripts", "extract_tests.py"), ROOT, raw_path])
tests = json.load(open(raw_path))
os.remove(raw_path)

STR_RANK = {"direct": 4, "strong": 3, "partial": 2, "indirect": 1}

# ---------- classify tests ----------
area_files = collections.defaultdict(list)
unclassified = []
for t in tests:
    t["area"] = None
    for aid, a in TEST_AREAS.items():
        if any(re.search(p, t["file"]) for p in a["paths"]):
            t["area"] = aid
            break
    if not t["area"]:
        unclassified.append(t["file"])
        continue
    f = t["file"]
    if f.startswith("rancher/tests/controllers"):
        t["style"] = "controller-envtest"      # in-process controllers against envtest apiserver
    elif f.startswith("rancher/tests/v2prov"):
        t["style"] = "v2prov-k3d"              # real planner + pod-backed machines
    elif f.startswith("rancher/tests/v2/integration") or f.startswith("rancher/tests/pkg"):
        t["style"] = "api-integration"         # runs vs a live Rancher + k3d, no cloud creds
    else:
        t["style"] = "live-validation"         # needs live Rancher + cloud/external services
    tag = t["build_tags"] or ""
    t["tag_tiers"] = sorted(set(re.findall(r"\b(validation|recurring|sanity|extended|stress|infra\.any|cluster\.any|pit\.\w+|capi|imported|airgap|proxy|ipv6|dualstack|registries|prime|os|template|mixed)\b", tag)))
    t["version_gates"] = sorted(set(re.findall(r"!(2\.\d+)", tag)))
    area_files[t["area"]].append(t)

# ---------- scan source ----------
SRC = os.path.join(ROOT, "rancher")
src_files = []
for dp, dn, fn in os.walk(SRC):
    rel_dir = os.path.relpath(dp, SRC)
    dn[:] = [d for d in dn if d not in (".git", "vendor", "node_modules", "tests", "testdata")]
    for f in fn:
        rel = os.path.normpath(os.path.join(rel_dir, f))
        if rel.startswith("pkg/generated") or "/generated/" in rel or f.startswith("zz_generated"):
            continue
        is_go = f.endswith(".go")
        if is_go and f.endswith("_test.go"):
            continue
        if not is_go and not re.match(r"^(chart|package|scripts|dev-scripts|updatecli|hack|docs|cleanup|gotools)/", rel) and "/" in rel:
            continue
        if not is_go and "/" not in rel and not re.match(r"(Dockerfile|Makefile|build\.yaml|channels\.yaml|docker-bake\.hcl)", f):
            continue
        src_files.append(rel)
src_files.sort()

def domain_of(rel):
    for rx, d in RULES:
        if re.search(rx, rel):
            return d
    return "platform"

# unit-test files per package (context only, not e2e)
unit_tests = collections.Counter()
for dp, dn, fn in os.walk(SRC):
    if os.path.relpath(dp, SRC).startswith("tests"):
        continue
    for f in fn:
        if f.endswith("_test.go"):
            unit_tests[os.path.relpath(dp, SRC)] += 1

def pkg_of(rel):
    d = os.path.dirname(rel)
    return d if d else "."

packages = collections.OrderedDict()
for rel in src_files:
    p = pkg_of(rel)
    if p.startswith(("chart", "package", "scripts", "dev-scripts", "updatecli", "hack", "docs", "cleanup", "gotools")):
        key = p.split("/")[0] + "/"            # non-Go support dirs: one entry per top-level dir
    else:
        key = p
    e = packages.setdefault(key, dict(package=key, files=[], domains=collections.Counter(), loc=0))
    e["files"].append(rel)
    e["domains"][domain_of(rel)] += 1
    if rel.endswith(".go"):
        try:
            e["loc"] += sum(1 for _ in open(os.path.join(SRC, rel), errors="ignore"))
        except OSError:
            pass

# ---------- direct evidence from imports ----------
direct = collections.defaultdict(set)   # src package -> test files
for t in tests:
    for imp in t["imports"]:
        m = re.match(r"github.com/rancher/rancher/(pkg/.+|cmd/.+|internal/.+)$", imp)
        if not m:
            continue
        path = m.group(1)
        # strip version suffix like v1 for apis -> keep as is, find the longest package key
        cands = [k for k in packages if path == k or path.startswith(k + "/")]
        if cands:
            direct[max(cands, key=len)].add(t["file"])

# ---------- unclear matching ----------
UNCLEAR_SRC = {
 "U02": r"^pkg/controllers/management/auth$",
 "U03": r"^pkg/api/norman",
 "U04": r"^pkg/controllers/managementagent|^pkg/controllers/managementuser/(nodesyncer|healthsyncer|secret|windows)",
 "U05": r"windows",
 "U06": r"managementuser/networkpolicy",
 "U07": r"^pkg/auth/audit|^pkg/controllers/auditlog",
 "U08": r"^pkg/telemetry|^pkg/scc",
 "U09": r"^pkg/kontainer-engine|^pkg/kontainerdriver|^pkg/controllers/managementlegacy|^pkg/controllers/management/clusterprovisioner",
 "U10": r"alibaba|customization/(vsphere|oci)",
 "U11": r"^pkg/cluster$",
 "U12": r"clusterregistrationtoken|management/systemagent|management/agentupgrade",
 "U15": r"^pkg/ui$|^chart/|^package/|^scripts/",
 "U16": r"^pkg/image/appco|^pkg/scc",
 "U17": r"^pkg/ext/stores/(passwordchangerequest|selfuser|groupmembershiprefreshrequest)",
 "U13": r"^pkg/capr$|^pkg/controllers/operations",
}

def best(entries):
    return max((STR_RANK[e["strength"]] for e in entries), default=0)

pkg_out = []
for key, e in packages.items():
    dom = e["domains"].most_common(1)[0][0]
    cov = []
    seen = {}
    ov = next((o for rx, o in OVERRIDES if re.search(rx, key + "/") or re.search(rx, key) or (key == "." and re.search(rx, e["files"][0]))), None)
    links = []
    if ov is not None:
        links = ov
    else:
        for dd, _ in e["domains"].most_common():
            links.extend(LINKS.get(dd, []))
    for area, strength, why in links:
        if True:
            if area in seen:
                if STR_RANK[strength] > STR_RANK[seen[area]["strength"]]:
                    seen[area].update(strength=strength, rationale=why)
                continue
            seen[area] = dict(area=area, strength=strength, rationale=why, basis="feature/API-level inference")
            cov.append(seen[area])
    if key in direct:
        files = sorted(direct[key])
        areas = sorted({next(t["area"] for t in tests if t["file"] == f) for f in files})
        for a in areas:
            fs = [f for f in files if next(t["area"] for t in tests if t["file"] == f) == a]
            if a in seen:
                seen[a].update(strength="direct", basis="go import of this package", direct_test_files=fs)
            else:
                c = dict(area=a, strength="direct", rationale="Test file imports this package.", basis="go import of this package", direct_test_files=fs)
                cov.append(c); seen[a] = c
    cov.sort(key=lambda c: -STR_RANK[c["strength"]])
    if not cov:
        status = "uncovered"
    else:
        b = best(cov)
        status = {4: "direct", 3: "strong", 2: "partial", 1: "indirect-only"}[b]
    unclear = [u for u, rx in UNCLEAR_SRC.items() if re.search(rx, key)]
    if status in ("uncovered", "indirect-only") and dom in ("platform",):
        pass
    fileinfos = []
    for f in e["files"]:
        fd = domain_of(f)
        fileinfos.append(dict(file=f, domain=fd))
    pkg_out.append(dict(package=key, primary_domain=dom, domains=dict(e["domains"]), go_loc=e["loc"], source_files=len(e["files"]),
                        existing_unit_test_files=unit_tests.get(key, 0), coverage_status=status, covered_by=cov,
                        unclear_refs=unclear, files=fileinfos))

# ---------- reverse mapping area -> source ----------
area_src = collections.defaultdict(lambda: collections.defaultdict(list))
for p in pkg_out:
    for c in p["covered_by"]:
        area_src[c["area"]][c["strength"]].append(p["package"])

# ---------- write JSON ----------
def tfile(t):
    return dict(file=t["file"], style=t["style"], build_tags=t["build_tags"], tag_tiers=t["tag_tiers"], version_gates=t["version_gates"],
                suites=t["suites"], test_count=len(t["tests"]), tests=t["tests"])

tests_json = dict(
    generated_for="end-to-end test classification",
    summary=dict(total_test_files=len(tests), total_test_functions=sum(len(t["tests"]) for t in tests), unclassified=unclassified,
                 by_style=dict(collections.Counter(t["style"] for t in tests if "style" in t)),
                 helper_only_dirs=["tests/actions (helper libs; only charts & uiplugins contain tests)", "tests/interoperability (helper libs, no tests)", "tests/scripts (pipeline tooling)"]),
    test_styles={
        "controller-envtest": "In-process controllers against envtest kube-apiserver; imports rancher/pkg directly (rancher/tests/controllers).",
        "api-integration": "Runs against a live Rancher + k3d, no cloud creds (rancher/tests/v2/integration).",
        "v2prov-k3d": "Real CAPR planner with pod-backed machines/nodes (rancher/tests/v2prov).",
        "live-validation": "Requires a live Rancher plus cloud/external services & a cattle config (tests/validation).",
    },
    areas=[dict(id=a, name=d["name"], description=d["desc"], path_patterns=d["paths"],
                file_count=len(area_files[a]), test_function_count=sum(len(t["tests"]) for t in area_files[a]),
                styles=sorted({t["style"] for t in area_files[a]}),
                covers_source_packages={k: sorted(v) for k, v in area_src[a].items()},
                files=[tfile(t) for t in sorted(area_files[a], key=lambda x: x["file"])]) for a, d in TEST_AREAS.items()],
)
json.dump(tests_json, open(os.path.join(OUT, "tests-classification.json"), "w"), indent=1)

dom_counts = collections.defaultdict(lambda: dict(packages=0, files=0, loc=0, covered=collections.Counter()))
for p in pkg_out:
    d = dom_counts[p["primary_domain"]]
    d["packages"] += 1; d["files"] += p["source_files"]; d["loc"] += p["go_loc"]; d["covered"][p["coverage_status"]] += 1
src_json = dict(
    summary=dict(total_packages=len(pkg_out), total_source_files=len(src_files),
                 coverage_status_counts=dict(collections.Counter(p["coverage_status"] for p in pkg_out)),
                 excluded="*_test.go, zz_generated*, pkg/generated, rancher/tests (these are the tests), vendor"),
    strength_legend={"direct": "test imports the package", "strong": "feature exercised end-to-end via API", "partial": "side effect / subset only", "indirect-only": "needed but never asserted", "uncovered": "no test found"},
    domains=[dict(id=k, name=v[0], description=v[1], packages=dom_counts[k]["packages"], source_files=dom_counts[k]["files"], go_loc=dom_counts[k]["loc"],
                  coverage_status_counts=dict(dom_counts[k]["covered"]),
                  linked_test_areas=[dict(area=a, strength=s, rationale=w) for a, s, w in LINKS.get(k, [])],
                  rules=[rx for rx, d in RULES if d == k]) for k, v in SOURCE_DOMAINS.items()],
    packages=[dict(package=p["package"], primary_domain=p["primary_domain"], domains=p["domains"], go_loc=p["go_loc"], source_files=p["source_files"],
                   existing_unit_test_files=p["existing_unit_test_files"], files=p["files"]) for p in pkg_out],
)
json.dump(src_json, open(os.path.join(OUT, "source-classification.json"), "w"), indent=1)

unclear_json = [dict(id=u[0], title=u[1], detail=u[2], source_paths=u[3], candidate_test_areas=u[4],
                     affected_packages=[p["package"] for p in pkg_out if u[0] in p["unclear_refs"]]) for u in UNCLEAR]
map_json = dict(
    methodology=["Tests are classified by path into areas (tests-classification.json).",
                 "Source files are classified into domains by ordered path rules (source-classification.json).",
                 "Each domain is linked to test areas with a strength and rationale (feature/API-level inference).",
                 "Direct import evidence from rancher/tests/** to rancher/pkg/** upgrades a link to 'direct'.",
                 "Packages with no link are 'uncovered'; ambiguous areas are listed under 'unclear'."],
    source_to_tests=[dict(package=p["package"], primary_domain=p["primary_domain"], coverage_status=p["coverage_status"],
                          covered_by=[dict(area=c["area"], strength=c["strength"], basis=c["basis"], rationale=c["rationale"],
                                           test_dirs=sorted({os.path.dirname(t["file"]) for t in area_files[c["area"]]}),
                                           **({"direct_test_files": c["direct_test_files"]} if "direct_test_files" in c else {})) for c in p["covered_by"]],
                          unclear_refs=p["unclear_refs"], source_files=[f["file"] for f in p["files"]]) for p in pkg_out],
    tests_to_source={a: {k: sorted(v) for k, v in area_src[a].items()} for a in TEST_AREAS},
    unclear=unclear_json,
    uncovered_packages=[p["package"] for p in pkg_out if p["coverage_status"] == "uncovered"],
    indirect_only_packages=[p["package"] for p in pkg_out if p["coverage_status"] == "indirect-only"],
)
json.dump(map_json, open(os.path.join(OUT, "source-test-mapping.json"), "w"), indent=1)

# ---------- markdown ----------
def md_table(rows, hdr):
    s = "| " + " | ".join(hdr) + " |\n|" + "|".join("---" for _ in hdr) + "|\n"
    for r in rows:
        s += "| " + " | ".join(str(x).replace("|", "\\|") for x in r) + " |\n"
    return s

# tests md
m = ["# Test classification\n",
     f"{len(tests)} Go test files / {sum(len(t['tests']) for t in tests)} test functions across `tests/` (validation) and `rancher/tests/` (integration, controllers, v2prov). "
     "Full per-file detail (suites, test names, build tags) is in `tests-classification.json`.\n",
     "## Test styles\n", md_table([(k, v, sum(1 for t in tests if t.get('style') == k)) for k, v in tests_json["test_styles"].items()], ["Style", "Meaning", "Files"]),
     "\n`tests/actions`, `tests/interoperability` and `tests/scripts` are helper libraries/tooling (only `actions/charts` and `actions/uiplugins` hold tests) and are not classified as test areas.\n",
     "\n## Areas\n", md_table([(f"`{a['id']}`", a["name"], a["file_count"], a["test_function_count"], ", ".join(a["styles"])) for a in tests_json["areas"]], ["Area", "Name", "Files", "Test funcs", "Style(s)"])]
for a in tests_json["areas"]:
    m.append(f"\n### `{a['id']}` — {a['name']}\n\n{a['description']}\n")
    dirs = collections.defaultdict(list)
    for f in a["files"]:
        dirs[os.path.dirname(f["file"])].append(f)
    m.append(md_table([(f"`{d}`", len(fs), sum(x["test_count"] for x in fs), ", ".join(sorted({s for x in fs for s in x["suites"]}))[:140] or "(function tests)") for d, fs in sorted(dirs.items())], ["Directory", "Files", "Tests", "Suites"]))
    gated = sorted({g for f in a["files"] for g in f["version_gates"]})
    tiers = collections.Counter(t for f in a["files"] for t in f["tag_tiers"])
    if tiers:
        m.append(f"\nBuild-tag tiers: {', '.join(f'`{k}`×{v}' for k, v in tiers.most_common())}" + (f"; version-gated (excluded on: {', '.join(gated)})" if gated else "") + "\n")
open(os.path.join(OUT, "tests-classification.md"), "w").write("\n".join(m))

# source md
m = ["# Source classification (`rancher/`)\n",
     f"{len(src_files)} source files in {len(pkg_out)} packages/dirs (excluding unit tests, generated code and the `tests/` trees). "
     "Domains are assigned by ordered path rules (`scripts/model.py` → `RULES`); per-file domain is in `source-classification.json`. "
     "Existing in-package unit tests are shown for context only; they are not e2e coverage.\n",
     md_table([(f"`{d['id']}`", d["name"], d["packages"], d["source_files"], d["go_loc"],
                ", ".join(f"{k}:{v}" for k, v in sorted(d["coverage_status_counts"].items()))) for d in src_json["domains"]],
              ["Domain", "Name", "Pkgs", "Files", "Go LOC", "Coverage status (pkgs)"])]
for d in src_json["domains"]:
    m.append(f"\n### `{d['id']}` — {d['name']}\n\n{d['description']}\n")
    ps = [p for p in pkg_out if p["primary_domain"] == d["id"]]
    m.append(md_table([(f"`{p['package']}`", p["source_files"], p["go_loc"], p["existing_unit_test_files"]) for p in ps[:60]], ["Package", "Files", "LOC", "Unit-test files"]))
    if len(ps) > 60:
        m.append(f"\n…and {len(ps)-60} more packages (see JSON).\n")
open(os.path.join(OUT, "source-classification.md"), "w").write("\n".join(m))

# mapping md
m = ["# Source → test mapping\n",
     "## How to read this\n", "\n".join(f"- {x}" for x in map_json["methodology"]),
     "\nStrength: **direct** = test imports package · **strong** = feature exercised end-to-end · **partial** = side effect/subset · **indirect** = prerequisite only.\n",
     "\n## Domain → test areas\n"]
for d in src_json["domains"]:
    m.append(f"\n### `{d['id']}` — {d['name']}\n")
    if not d["linked_test_areas"]:
        m.append("**No e2e tests found.**\n")
    else:
        m.append(md_table([(f"`{l['area']}`", l["strength"], l["rationale"]) for l in d["linked_test_areas"]], ["Test area", "Strength", "Rationale"]))
    m.append(f"\nPackages: {d['packages']} · coverage: " + ", ".join(f"{k}={v}" for k, v in sorted(d["coverage_status_counts"].items())) + "\n")

m.append("\n## Packages with direct (import-level) evidence\n")
rows = [(f"`{p['package']}`", ", ".join(sorted({os.path.dirname(f) for c in p['covered_by'] for f in c.get('direct_test_files', [])}))) for p in pkg_out if any("direct_test_files" in c for c in p["covered_by"])]
m.append(md_table(rows, ["Source package", "Importing test dirs"]))

m.append("\n## Test area → source packages\n")
for a, v in map_json["tests_to_source"].items():
    m.append(f"\n**`{a}`** — " + "; ".join(f"{k}: {len(pk)} pkgs" for k, pk in v.items()) + "\n")
    for k in ("direct", "strong"):
        if v.get(k):
            m.append(f"- {k}: " + ", ".join(f"`{x}`" for x in v[k][:25]) + (" …" if len(v[k]) > 25 else "") + "\n")

m.append("\n## Uncovered packages (no e2e test found)\n")
unc = collections.defaultdict(list)
for p in pkg_out:
    if p["coverage_status"] == "uncovered":
        unc[p["primary_domain"]].append(p["package"])
for dom, ps in sorted(unc.items()):
    m.append(f"\n**`{dom}`** ({len(ps)}): " + ", ".join(f"`{x}`" for x in ps[:40]) + (f" … +{len(ps)-40} more" if len(ps) > 40 else "") + "\n")

m.append("\n## Unclear / ambiguous mappings\n\nAreas where the source→test link is weak, ambiguous or unverifiable from the repo alone.\n")
for u in unclear_json:
    m.append(f"\n### {u['id']} — {u['title']}\n\n{u['detail']}\n\n- Source: `{u['source_paths']}`\n- Candidate test areas: {u['candidate_test_areas']}\n" +
             (f"- Affected packages ({len(u['affected_packages'])}): " + ", ".join(f"`{x}`" for x in u['affected_packages'][:15]) + (" …" if len(u['affected_packages']) > 15 else "") + "\n" if u['affected_packages'] else ""))
open(os.path.join(OUT, "source-test-mapping.md"), "w").write("\n".join(m))
print("unclassified tests:", unclassified)
print("packages", len(pkg_out), collections.Counter(p["coverage_status"] for p in pkg_out))
