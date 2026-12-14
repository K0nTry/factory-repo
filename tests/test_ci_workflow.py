import re
from pathlib import Path

CI_YML = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "ci.yml"


def test_ci_workflow():
    text = CI_YML.read_text(encoding="utf-8")
    assert "push" in text
    assert "pull_request" in text
    assert "main" in text
    assert "3.12.10" in text
    assert "pytest==9.1.1" in text
    assert "secret_scan.py" in text
    version_line = re.search(r"python-version:\s*(.+)", text).group(1).strip()
    assert "latest" not in version_line
