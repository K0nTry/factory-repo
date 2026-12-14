#!/usr/bin/env python3
"""Factory setup: checks this folder and prepares adapter/config.yaml.

Run from anywhere:  python scripts/setup.py
No package installs, nothing outside this folder is touched, no secrets.
"""
import importlib.util
import inspect
import shutil
import sys
import tempfile
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED = [
    "core/roles.md",
    "core/rules.md",
    "templates/SPEC.md",
    "templates/PLAN.md",
    "templates/STATE.md",
    "templates/ticket.md",
    "templates/return.md",
    "scripts/ticket_lint.py",
    "scripts/gate.py",
    "scripts/heartbeat.py",
    "tests/test_core.py",
    "adapter/config.example.yaml",
]


def check_python(problems):
    v = sys.version_info
    print(f"Python: {v.major}.{v.minor}.{v.micro} ({sys.executable})")
    if v < (3, 9):
        problems.append(f"Η Python είναι πολύ παλιά ({v.major}.{v.minor}). Βάλε Python 3.9 ή νεότερη από python.org και ξανατρέξε αυτό το script.")


def prepare_config(problems):
    example = ROOT / "adapter" / "config.example.yaml"
    config = ROOT / "adapter" / "config.yaml"
    if config.exists():
        print("adapter/config.yaml: υπάρχει ήδη — δεν άλλαξε τίποτα.")
    elif example.exists():
        shutil.copyfile(example, config)
        print("adapter/config.yaml: δημιουργήθηκε από το παράδειγμα. Άνοιξέ το και βάλε μέσα τα δικά σου στοιχεία (μοντέλα, συνδέσεις).")
    else:
        problems.append("Λείπει το adapter/config.example.yaml — ο φάκελος δεν είναι πλήρης. Ξανακατέβασέ τον.")


def check_files(problems):
    missing = [p for p in REQUIRED if not (ROOT / p).exists()]
    for p in missing:
        problems.append(f"Λείπει αρχείο: {p} — ο φάκελος δεν είναι πλήρης. Ξανακατέβασέ τον.")
    if not missing:
        print(f"Αρχεία πυρήνα: όλα παρόντα ({len(REQUIRED)} ελέγχθηκαν).")


def call_test(fn):
    """Run one core test, supplying the small pytest-style fixtures it may ask for."""
    params = inspect.signature(fn).parameters
    if "tmp_path" in params:
        with tempfile.TemporaryDirectory() as td:
            fn(Path(td))
    else:
        fn()


def run_core_tests(problems):
    test_file = ROOT / "tests" / "test_core.py"
    if not test_file.exists():
        problems.append("Λείπουν τα τεστ πυρήνα (tests/test_core.py).")
        return
    spec = importlib.util.spec_from_file_location("factory_test_core", test_file)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:
        problems.append("Τα τεστ δεν μπόρεσαν να φορτώσουν:\n" + traceback.format_exc(limit=3))
        return
    tests = sorted(n for n in dir(module) if n.startswith("test_") and callable(getattr(module, n)))
    passed = 0
    for name in tests:
        try:
            call_test(getattr(module, name))
            passed += 1
            print(f"  Τεστ {name}: OK")
        except Exception as e:
            problems.append(f"Το τεστ {name} απέτυχε: {e}")
            print(f"  Τεστ {name}: ΑΠΕΤΥΧΕ ({e})")
    print(f"Τεστ πυρήνα: {passed}/{len(tests)} πέρασαν.")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    print("=== Factory setup ===")
    problems = []
    check_python(problems)
    prepare_config(problems)
    check_files(problems)
    run_core_tests(problems)
    print()
    if problems:
        print("ΑΠΟΤΕΛΕΣΜΑ: ΔΕΝ ΕΙΝΑΙ ΕΤΟΙΜΟ — δες παρακάτω:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("ΑΠΟΤΕΛΕΣΜΑ: PASS — όλα έτοιμα.")
    print("Επόμενο βήμα: άνοιξε το adapter/config.yaml και συμπλήρωσέ το με τα δικά σου στοιχεία.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
