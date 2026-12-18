"""Plugin manifest tests: exact keys, entrypoints exist, boundaries."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "factory.plugin.json"


def _load():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def test_manifest_parses_and_has_exact_keys():
    data = _load()
    assert set(data) == {
        "name", "version", "description",
        "entrypoints", "capabilities", "boundaries",
    }
    assert data["name"] == "Muse Factory"
    assert data["version"] == "0.1.0"
    assert isinstance(data["description"], str)
    assert "\n" not in data["description"]
    assert "prototype" in data["description"].lower()
    assert "not a production product" in data["description"].lower()


def test_every_entrypoint_path_exists():
    data = _load()
    assert set(data["entrypoints"]) == {
        "board", "gate", "ticket_lint", "return_check",
        "heartbeat", "setup", "init_project", "failure_card", "usage_picture",
        "lifecycle",
    }
    for command, path in data["entrypoints"].items():
        assert (ROOT / path).is_file(), f"{command}: missing {path}"


def test_capabilities_and_boundaries():
    data = _load()
    assert data["capabilities"] == [
        "job_board", "gates", "returns", "failure_cards", "fresh_init", "usage_picture", "lifecycle",
    ]
    assert data["boundaries"] == {
        "version_control": "no push/merge/rebase/reset by builders",
        "secrets": "none in tracked files",
        "scope": "one commit per task inside may-touch only",
    }
