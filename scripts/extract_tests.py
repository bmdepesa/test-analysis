#!/usr/bin/env python3
"""Extract metadata from every Go e2e test file (tests/ and rancher/tests/)."""
import os, re, json, sys
ROOT = sys.argv[1]
OUT = sys.argv[2]
ROOTS = [("tests", "validation/interoperability"), ("rancher/tests", "integration/v2prov")]
func_re = re.compile(r'^func\s+(?:\((\w+)\s+\*?(\w+)\)\s+)?(Test\w+)\s*\(', re.M)
run_re = re.compile(r'suite\.Run\(\s*\w+\s*,\s*(?:new\()?&?(\w+)')
imp_re = re.compile(r'^\s*(?:\w+\s+)?"([^"]+)"', re.M)
res = []
for base, kind in ROOTS:
    for dp, dn, fn in os.walk(os.path.join(ROOT, base)):
        dn[:] = [d for d in dn if d not in ('testdata', '.git', 'node_modules')]
        for f in fn:
            if not f.endswith('_test.go'):
                continue
            p = os.path.join(dp, f)
            src = open(p, errors='ignore').read()
            rel = os.path.relpath(p, ROOT)
            tags = re.findall(r'^//go:build (.*)$', src, re.M)
            funcs = [m.group(3) for m in func_re.finditer(src)]
            suites = sorted(set(m.group(2) for m in func_re.finditer(src) if m.group(2)))
            imps = imp_re.findall(src.split(')')[0] if 'import (' in src else '')
            m = re.search(r'import \((.*?)\n\)', src, re.S)
            imps = imp_re.findall(m.group(1)) if m else []
            rimps = sorted(set(i for i in imps if 'rancher' in i or 'shepherd' in i))
            res.append(dict(file=rel, tree=base, kind=kind, build_tags=tags[0] if tags else None,
                            tests=funcs, suites=suites, imports=rimps,
                            lines=src.count('\n')))
json.dump(res, open(OUT, 'w'), indent=1)
print(len(res), 'files', sum(len(r['tests']) for r in res), 'test funcs')
