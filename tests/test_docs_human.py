from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

DOCS = (
    "README.md",
    "ONBOARD.md",
    "docs/install.md",
    "TRUST.md",
    "docs/plugin-contract.md",
    "docs/release-checklist.md",
    "docs/demo-script.md",
    "docs/run-ledger.md",
)

BANNED_WORDING = ("owner-run", "Only the owner runs")


@pytest.mark.parametrize("rel", DOCS)
@pytest.mark.parametrize("wording", BANNED_WORDING)
def test_no_owner_run_wording(rel, wording):
    text = (ROOT / rel).read_text(encoding="utf-8")
    assert wording.lower() not in text.lower()


def test_readme_top_has_no_free_or_paid():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    top = text.split("## Technical details", 1)[0]
    assert "free" not in top.lower()
    assert "paid" not in top.lower()


def test_readme_quick_start_keeps_confirm_goal():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    quick = text.split("## Quick start", 1)[1].split("\n## ", 1)[0]
    assert "confirm-goal" in quick
