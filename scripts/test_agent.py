#!/usr/bin/env python3
"""Dedicated testing agent for the Vehicle Inspection AI Audit project."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMANDS = [
    [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
    [sys.executable, "-m", "py_compile", "app.py", "analyzer.py", "database.py"],
]


def main() -> int:
    print("Testing Agent: starting validation suite")
    for command in COMMANDS:
        print(f"\n$ {' '.join(command)}")
        completed = subprocess.run(command, cwd=ROOT)
        if completed.returncode != 0:
            print("Testing Agent: failed")
            return completed.returncode
    print("\nTesting Agent: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
