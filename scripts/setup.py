#!/usr/bin/env python3
"""Factory setup: checks this folder and prepares adapter/config.yaml.

Run from anywhere:  python scripts/setup.py
No package installs, nothing outside this folder is touched, no secrets.
"""
import hashlib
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
    "AGENTS.md",
    "CLAUDE.md",
    "core/flow.md",
    "templates/review.md",
    "scripts/return_check.py",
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


def check_git(problems):
    if shutil.which("git") is None:
        problems.append("Το git δεν βρέθηκε — εγκατέστησέ το από το git-scm.com, άνοιξε νέο τερματικό και ξανατρέξε το setup.")


def check_location(root, problems):
    if not (root / ".git").exists():
        problems.append("Ο φάκελος δεν είναι git clone — κατέβασέ το με git clone, όχι zip.")
    if any("onedrive" in part.lower() for part in Path(root).parts):
        problems.append("Ο φάκελος είναι μέσα σε OneDrive — μετακίνησέ τον έξω από το OneDrive και ξανατρέξε το setup.")


def _sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_skills(home, problems):
    home = Path(home)
    loop = home / ".claude" / "skills" / "fable-loop" / "SKILL.md"
    method = home / ".claude" / "skills" / "fable-method" / "SKILL.md"
    codex = home / ".codex" / "skills" / "fable-loop" / "SKILL.md"
    count = len(problems)
    for name, path in (("fable-loop (Claude)", loop),
                       ("fable-method (Claude)", method),
                       ("fable-loop (Codex)", codex)):
        if not path.is_file():
            problems.append(f"Λείπει το skill {name} από {path} — δες το βήμα 7 στο docs/install.md και ξανατρέξε το setup.")
    if loop.is_file() and codex.is_file() and _sha256(loop) != _sha256(codex):
        problems.append("Το SKILL.md του Codex δεν ταιριάζει με του Claude (SHA-256) — ξαναφτιάξε το junction του βήματος 7 στο docs/install.md και ξανατρέξε το setup.")
    if len(problems) == count:
        print("Skills: fable-loop βρέθηκε για Claude και Codex, fable-method βρέθηκε για Claude.")


def call_test(fn):
    """Run one test, supplying the small pytest-style fixtures it may ask for."""
    params = inspect.signature(fn).parameters
    if "tmp_path" in params:
        with tempfile.TemporaryDirectory() as td:
            fn(Path(td))
    else:
        fn()


def discover_test_files():
    return sorted((ROOT / "tests").glob("test_*.py"))


def run_test_file(test_file, problems):
    spec = importlib.util.spec_from_file_location(f"factory_{test_file.stem}", test_file)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:
        problems.append(f"Τα τεστ {test_file.name} δεν μπόρεσαν να φορτώσουν:\n" + traceback.format_exc(limit=3))
        return 0, 0
    tests = sorted(n for n in dir(module) if n.startswith("test_") and callable(getattr(module, n)))
    passed = 0
    for name in tests:
        try:
            call_test(getattr(module, name))
            passed += 1
            print(f"  {test_file.name}::{name}: OK")
        except Exception as e:
            problems.append(f"Το τεστ {test_file.name}::{name} απέτυχε: {e}")
            print(f"  {test_file.name}::{name}: ΑΠΕΤΥΧΕ ({e})")
    print(f"{test_file.name}: {passed}/{len(tests)} πέρασαν.")
    return passed, len(tests)


def run_tests(problems):
    files = discover_test_files()
    passed = total = 0
    for test_file in files:
        file_passed, file_total = run_test_file(test_file, problems)
        passed += file_passed
        total += file_total
    print(f"Τεστ: {passed}/{total} πέρασαν σε {len(files)} αρχεία.")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    print("=== Factory setup ===")
    print(f"Φάκελος Factory: {ROOT}")
    problems = []
    check_python(problems)
    prepare_config(problems)
    check_files(problems)
    check_git(problems)
    check_location(ROOT, problems)
    if "--core" in sys.argv[1:]:
        print("Skills: παραλείφθηκαν (--core).")
    else:
        check_skills(Path.home(), problems)
    run_tests(problems)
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
