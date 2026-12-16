import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
from predispatch import load_policy

ROOT = Path(__file__).resolve().parent.parent


def test_repo_policy_values():
    policy = load_policy(ROOT / 'cost_policy.yaml')
    assert policy['paid_requires_approval'] is True
    assert policy['max_concurrent_paid'] == 1
    assert policy['max_attempts'] == 2
    assert policy['usage_guard_block_stops_paid'] is True
    assert policy['usage_guard_unknown_stops_paid'] is True


def test_defaults_fill_missing_keys(tmp_path):
    path = tmp_path / 'policy.yaml'
    path.write_text('max_concurrent_paid: 3\n', encoding='utf-8')
    policy = load_policy(path)
    assert policy['max_concurrent_paid'] == 3
    assert policy['paid_requires_approval'] is True
    assert policy['max_attempts'] == 2
