#!/usr/bin/env bash
# soc-skills one-click install — no network, no pip, Python stdlib only.
#
# Usage:  bash install.sh
#         (or: chmod +x install.sh && ./install.sh)
#
# What it does:
#   1. Checks python3 exists and is >= 3.8.
#   2. Runs smoke.py (compiles every Python file, runs three detectors
#      end-to-end on synthetic samples, runs the grader harness and the
#      static site check). No network, no keys.
# Safe to re-run; it writes nothing into the repo.
set -e
cd "$(dirname "$0")"

echo "soc-skills install"
echo "  [1/2] checking python3 ..."
if ! command -v python3 >/dev/null 2>&1; then
  echo "FAIL: python3 not found. Install Python 3.8 or newer, then re-run."
  exit 1
fi
if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)'; then
  echo "FAIL: python3 is too old: $(python3 --version 2>&1). Need 3.8+."
  exit 1
fi
echo "  python3 $(python3 --version 2>&1 | cut -d' ' -f2) OK (>= 3.8)"
echo "  [2/2] running smoke test (no network, no keys) ..."
python3 smoke.py
