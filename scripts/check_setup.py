#!/usr/bin/env python3
"""Preflight setup check for velmo (Python, deps, ffmpeg, optional flow-auto)."""
from __future__ import annotations

import shutil
import subprocess
import sys


def check_import(module: str, label: str) -> bool:
    try:
        mod = __import__(module)
        ver = getattr(mod, "__version__", "installed")
        print(f"  [ok] {label} ({ver})")
        return True
    except ImportError:
        print(f"  [MISSING] {label}  ->  pip install -r requirements.txt")
        return False


def check_cmd(cmd: str, label: str, hint: str, optional: bool = False) -> bool:
    path = shutil.which(cmd)
    if not path:
        tag = "[optional]" if optional else "[MISSING]"
        print(f"  {tag} {label}  ->  {hint}")
        return optional
    try:
        out = subprocess.check_output([path, "-version" if cmd == "ffmpeg" else "--version"], text=True, stderr=subprocess.STDOUT)
        first = out.splitlines()[0].strip() if out else path
        print(f"  [ok] {label}: {first}")
    except Exception:
        print(f"  [ok] {label}: {path}")
    return True


def main() -> int:
    print("velmo setup check")
    ok = True
    print(f"  [ok] Python {sys.version.split()[0]}")
    ok &= check_import("skia", "skia-python")
    ok &= check_import("numpy", "numpy")
    ok &= check_import("PIL", "pillow")
    ok &= check_cmd("ffmpeg", "ffmpeg", "install ffmpeg and add to PATH")
    check_cmd(
        "flow-auto",
        "flow-connector-cli (optional, Google Flow automation)",
        "npm install -g flow-connector-cli (or generate clips manually in any tool)",
        optional=True,
    )
    if ok:
        print("Ready to run velmo!")
        return 0
    print("Install the MISSING items above, then run this check again.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
