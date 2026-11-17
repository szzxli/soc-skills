#!/usr/bin/env python3
"""smoke.py — one-command smoke test for soc-skills.

Proves the repo's Python runs on synthetic samples, with no network,
no pip installs, and no API keys. Run it directly or via install.sh:

    python3 smoke.py
    bash install.sh

Each check prints PASS / FAIL / SKIP. Exit code is 0 only if no check
failed (SKIP means an optional dependency is missing; the reason is
printed and the check does not count as a pass).

Scope — read this before quoting the result: this smoke test proves
the code runs on the synthetic samples below. It does NOT measure
production detection accuracy. No precision/recall claim is made here;
the detectors' own validation notes live in their lab cards.
"""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable

# Synthetic samples. TEST-NET addresses only (203.0.113.0/24,
# 198.51.100.0/24); nothing here is real traffic.
AGENT_TOOL_LOG = """\
203.0.113.66 - - [20/Oct/2026:03:14:07 +0000] "POST /v1/tools/run HTTP/1.1" 200 812 "-" "python-requests/2.32" auth=none body="os.system(id)"
198.51.100.23 - - [20/Oct/2026:03:15:00 +0000] "POST /v1/tools/run HTTP/1.1" 200 512 "-" "curl/8.0" auth=bearer body="{}"
"""

M365_JSONL = """\
{"timestamp": "2026-10-15T03:13:02Z", "operation": "Add member to role", "initiatedByType": "app", "initiatedBy": "Vendor App - Teams", "actorId": "24205314-2b89-4e07-a2a4-579e898a5640", "actorIp": "203.0.113.66", "targetType": "servicePrincipal", "target": "Vendor App - Teams", "targetAppId": "24205314-2b89-4e07-a2a4-579e898a5640", "role": "Global Administrator", "result": "success"}
{"timestamp": "2026-10-15T04:00:00Z", "operation": "Add member to role", "initiatedByType": "user", "initiatedBy": "b.user@contoso.com", "actorId": "b.user@contoso.com", "actorIp": "10.0.6.21", "targetType": "user", "target": "c.user@contoso.com", "role": "Helpdesk Administrator", "result": "success"}
"""

EXCLUDED_FROM_EXECUTION = [
    ("intel/fetch_weekly.py",
     "not executed: fetches CISA KEV + NVD over the network on run"),
    ("tests/check_links.py",
     "not executed: requests every learning link over the network"),
    ("tests/e2e_flows.py",
     "not executed: needs Playwright + headless Chrome"),
]


def run(args, cwd=None, timeout=120):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True,
                          timeout=timeout)


def py_files():
    out = []
    for sub in ("labs", "grader", "intel", "tests"):
        out.extend(sorted((ROOT / sub).rglob("*.py")))
    return [p for p in out if "__pycache__" not in p.parts]


def check_python():
    ok = sys.version_info >= (3, 8)
    return ("PASS" if ok else "FAIL",
            f"python {sys.version.split()[0]}")


def check_compile():
    files = py_files()
    bad = []
    for path in files:
        try:
            compile(path.read_text(encoding="utf-8"), str(path), "exec")
        except SyntaxError as exc:
            bad.append(f"{path.relative_to(ROOT)}: {exc}")
    detail = f"{len(files)} files, {len(bad)} errors"
    if bad:
        detail += f" ({'; '.join(bad)})"
    return ("PASS" if not bad else "FAIL", detail)


def check_detector_selftest():
    r = run([PY, str(ROOT / "labs" / "cve-2026-21589-detect.py")])
    ok = r.returncode == 0 and "TP=4 FP=0 TN=6 FN=0" in r.stdout
    return ("PASS" if ok else "FAIL",
            f"exit {r.returncode}, heuristic TP=4 FP=0 TN=6 FN=0")


def check_detector_agent_tool():
    with tempfile.TemporaryDirectory() as tmp:
        log = Path(tmp) / "access.log"
        log.write_text(AGENT_TOOL_LOG, encoding="utf-8")
        r = run([PY, str(ROOT / "labs" / "agent-tool-unauth-rce-detect.py"),
                 str(log)])
    ok = (r.returncode == 0 and "[INCIDENT]" in r.stdout
          and "203.0.113.66" in r.stdout
          and "198.51.100.23" not in r.stdout)
    return ("PASS" if ok else "FAIL",
            f"exit {r.returncode}, malicious line -> INCIDENT, "
            "benign authenticated line silent")


def check_detector_m365():
    with tempfile.TemporaryDirectory() as tmp:
        log = Path(tmp) / "audit.jsonl"
        log.write_text(M365_JSONL, encoding="utf-8")
        r = run([PY, str(ROOT / "labs"
                 / "m365-app-identity-persistence-detect.py"), str(log)])
    ok = (r.returncode == 0 and "[INCIDENT]" in r.stdout
          and "b.user@contoso.com" not in r.stdout)
    return ("PASS" if ok else "FAIL",
            f"exit {r.returncode}, app granting itself Global "
            "Administrator -> INCIDENT, benign user role grant silent")


def check_grader():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "evidence.json"
        r = run([PY, str(ROOT / "grader" / "grade.py"), str(ROOT),
                 "--output", str(out)])
        if r.returncode != 0:
            return "FAIL", f"exit {r.returncode}: {r.stderr.strip()[:200]}"
        pack = json.loads(out.read_text(encoding="utf-8"))
    ok = bool(pack.get("project")) and bool(pack.get("readme")) \
        and len(pack.get("files", [])) > 0
    return ("PASS" if ok else "FAIL",
            "exit 0, evidence pack: project={}, {} files, readme {} "
            "chars".format(pack.get("project"),
                           len(pack.get("files", [])),
                           len(pack.get("readme", ""))))


def check_grader_selfcheck():
    r = run([PY, str(ROOT / "grader" / "evaluator-independence"
             / "analyze.py"), "--selfcheck"], cwd=str(ROOT))
    ok = r.returncode == 0 and "selfcheck OK" in r.stdout
    last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    return ("PASS" if ok else "FAIL",
            last if ok else f"exit {r.returncode}")


def check_site():
    if shutil.which("node") is None:
        return "SKIP", "node not found — install Node.js to run it"
    r = run([PY, str(ROOT / "tests" / "check_site.py")], cwd=str(ROOT))
    ok = r.returncode == 0 and "0 failure(s)" in r.stdout
    if ok:
        return "PASS", f"exit {r.returncode}, 0 failures"
    tail = (r.stdout + r.stderr).strip()[-300:]
    return "FAIL", f"exit {r.returncode}: {tail}"


CHECKS = [
    ("python >= 3.8", check_python),
    ("all python files compile", check_compile),
    ("detector self-test (cve-2026-21589)", check_detector_selftest),
    ("detector end-to-end (agent-tool-unauth-rce)",
     check_detector_agent_tool),
    ("detector end-to-end (m365-app-identity-persistence)",
     check_detector_m365),
    ("grader harness runs (grader/grade.py)", check_grader),
    ("grader validation data (analyze.py --selfcheck)",
     check_grader_selfcheck),
    ("static site check (tests/check_site.py)", check_site),
]


def main():
    print("soc-skills smoke test — no network, no keys, synthetic samples")
    print(f"repo: {ROOT}")
    results = []
    for name, fn in CHECKS:
        try:
            status, detail = fn()
        except Exception as exc:  # noqa: BLE001 - report, don't crash
            status, detail = "FAIL", f"exception: {exc}"
        results.append((name, status, detail))
        print(f"{status} {name} — {detail}")
    failed = [r for r in results if r[1] == "FAIL"]
    skipped = [r for r in results if r[1] == "SKIP"]
    passed = [r for r in results if r[1] == "PASS"]
    print()
    print("Excluded from execution (by design, not by failure):")
    for path, reason in EXCLUDED_FROM_EXECUTION:
        print(f"  - {path}: {reason}")
    print()
    print("Scope: this smoke test proves the code runs on synthetic "
          "samples. It does NOT measure production detection accuracy.")
    print(f"SMOKE: {'PASS' if not failed else 'FAIL'} "
          f"({len(passed)} passed, {len(skipped)} skipped, "
          f"{len(failed)} failed, {len(results)} checks)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
