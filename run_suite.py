"""Run gevp-conformance 0.7 against your implementation. Standard library only;
contains no verifier code.

    python3 run_suite.py --cmd "<your program>" [--phase 1|2] [--out report.json]

Your program is called as: <your program> <requests.json> <registry stem>
and prints one JSON line per request:
    {"i": 0, "got": <Decision Record>, "evaluation": {"result": ..., "reasons": [...]}}
or  {"i": 0, "panic": "<message>"} if it rejects the input.

Phase 1 compares the outcome only (final state, status, excluded Records, evaluation
result) and prints case ids, never an expected value.
Phase 2 compares the whole Decision Record, decision_id included, and names the first
member that differs. Only a full pass in phase 2 is a pass of the suite.
Exit code: 0 all cases pass, 1 at least one fails, 2 setup error."""
import argparse
import hashlib
import json
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
G = ROOT / "tests" / "golden"
STEMS = {"valid_from": "registry_valid_from"}
OUTCOME = ("final_epistemic_state", "status", "excluded_evidence")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def cases():
    out = []

    def add(cid, which, v, context, expected):
        used = which != "none"
        out.append({"id": cid, "registry": STEMS.get(which, which) if used else "registry", "expected": expected,
                    "request": {"name": v["name"], "claimed_state": v["claimed_state"], "evidence": v["evidence"],
                                "context": context, "use_registry": used}})

    for v in load(G / "vectors.json"):
        add("core/" + v["name"], "registry" if v["use_registry"] else "none", v, v["context"], v["expected"])
    for name in ("mandate", "revision", "artifact", "bio_profile", "independence", "result", "support"):
        for v in load(G / f"{name}_vectors.json")["vectors"]:
            if name == "revision":
                for side in ("before", "after"):
                    add(f"{v['id']}/{side}", v[side]["registry"], v, v[side]["context"], v[side]["expected"])
            else:
                add(v["id"], v["registry"], v, v["context"], v["expected"])
    return out


def same(a, b):
    """Equality of JSON values: true is not 1, and 1 is 1.0."""
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(same, a, b))
    return a == b


def difference(got, exp, path=""):
    if isinstance(got, dict) and isinstance(exp, dict):
        for k in sorted(set(got) | set(exp)):
            if k not in got or k not in exp:
                return f"{path}{k}: {'missing' if k not in got else 'not expected'}"
            if not same(got[k], exp[k]):
                return difference(got[k], exp[k], f"{path}{k}.")
    return f"{path.rstrip('.')}: got {json.dumps(got)[:150]}, expected {json.dumps(exp)[:150]}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cmd", required=True, help="your program")
    ap.add_argument("--phase", type=int, choices=(1, 2), default=1)
    ap.add_argument("--out", help="write a report with every case")
    a = ap.parse_args()
    suite = load(ROOT / "conformance" / "suite-0.7.json")
    for name, digest in suite["files"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            print(f"{name} differs from suite-0.7.json: this would not be a result for suite 0.7")
            return 2
    todo, evaluations = cases(), load(ROOT / "conformance" / "evaluation-0.7.json")
    if [c["id"] for c in todo] != suite["cases"]:
        print("the case list differs from suite-0.7.json")
        return 2
    report = {}
    for stem in sorted({c["registry"] for c in todo}):
        part = [c for c in todo if c["registry"] == stem]
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "requests.json"
            f.write_text(json.dumps([c["request"] for c in part], ensure_ascii=False), encoding="utf-8")
            p = subprocess.run(shlex.split(a.cmd) + [str(f), stem], capture_output=True, text=True, encoding="utf-8")
        lines = {}
        for ln in p.stdout.splitlines():
            try:
                d = json.loads(ln)
                lines[d["i"]] = d
            except (ValueError, KeyError, TypeError):
                print(f"[{stem}] not a result line: {ln[:120]}")
        if p.returncode:
            print(f"[{stem}] your program ended with code {p.returncode}: {p.stderr.strip()[-300:]}")
        for i, c in enumerate(part):
            d, exp = lines.get(i), c["expected"]
            got = d.get("got") if d else None
            if d is None:
                detail = "no output line"
            elif not isinstance(got, dict):
                detail = "rejected by your program: " + str(d.get("panic"))[:150]
            elif not all(k in got and same(got[k], exp[k]) for k in OUTCOME):
                detail = "outcome differs"
            elif not same(d.get("evaluation"), evaluations[c["id"]]):
                detail = "evaluation result differs"
            else:
                detail = ""
            outcome = not detail
            full = outcome and same(got, exp)
            if a.phase == 2 and isinstance(got, dict) and not full and not detail.startswith("evaluation"):
                detail = difference(got, exp)
            report[c["id"]] = {"outcome": outcome, "record": full, "detail": detail}
    key = "outcome" if a.phase == 1 else "record"
    for cid in suite["cases"]:
        if not report[cid][key]:
            print(f"FAIL {cid}: {report[cid]['detail']}")
    n, ok = len(report), sum(r["outcome"] for r in report.values())
    full = sum(r["record"] for r in report.values())
    print(f"outcome equal: {ok} of {n}")
    if a.phase == 2:
        print(f"whole Decision Record equal: {full} of {n}")
        if full == n:
            print("passes gevp-conformance suite version 0.7")
    if a.out:
        Path(a.out).write_text(json.dumps({"suite": "gevp-conformance", "version": "0.7", "phase": a.phase,
                                           "command": a.cmd, "outcome_equal": ok, "record_equal": full, "total": n,
                                           "cases": report}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0 if sum(r[key] for r in report.values()) == n else 1


if __name__ == "__main__":
    sys.exit(main())
