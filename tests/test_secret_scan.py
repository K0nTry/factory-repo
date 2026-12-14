import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "secret_scan.py"

# Built by concatenation so this fixture does not trip the scanner itself.
GH_TOKEN = "ghp_" + "Ab1" * 12
PASSWORD_VALUE = "hunter2-" + "notreal9x"


def run_scan(path):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(path)],
        capture_output=True, text=True,
    )


def test_detects_github_token(tmp_path):
    target = tmp_path / "leak.txt"
    target.write_text("tok" + "en = " + GH_TOKEN + "\n", encoding="utf-8")
    result = run_scan(target)
    output = result.stdout + result.stderr
    assert result.returncode != 0
    assert "github_token" in output
    assert GH_TOKEN not in output


def test_detects_password_assignment(tmp_path):
    target = tmp_path / "creds.txt"
    target.write_text("pass" + f'word = "{PASSWORD_VALUE}"\n', encoding="utf-8")
    result = run_scan(target)
    output = result.stdout + result.stderr
    assert result.returncode != 0
    assert "generic_assignment" in output
    assert PASSWORD_VALUE not in output


def test_clean_file_passes(tmp_path):
    target = tmp_path / "clean.txt"
    target.write_text("hello\nworld\n", encoding="utf-8")
    result = run_scan(target)
    assert result.returncode == 0
    assert "scanned 1" in result.stdout


def test_placeholder_and_allow_marker_pass(tmp_path):
    target = tmp_path / "placeholders.txt"
    target.write_text(
        'password = "example"\n'
        f'password = "{PASSWORD_VALUE}"  # secret-scan: allow\n',
        encoding="utf-8",
    )
    result = run_scan(target)
    assert result.returncode == 0
