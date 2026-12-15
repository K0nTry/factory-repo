"""Policy docs tests: PRIVACY.md, SUPPORT.md, and no network imports."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANNED_NETWORK = ('socket', 'urllib', 'requests', 'http.client', 'httpx',
                  'aiohttp', 'ftplib', 'smtplib')


def test_privacy_and_support_final():
    for name in ('PRIVACY.md', 'SUPPORT.md'):
        path = ROOT / name
        assert path.exists(), name
        text = path.read_text(encoding='utf-8')
        assert 'DRAFT' not in text, name
        assert 'Licence: decision pending (see TRUST.md Licence section).' in text, name


def test_privacy_zero_telemetry():
    text = (ROOT / 'PRIVACY.md').read_text(encoding='utf-8')
    low = text.lower()
    assert 'zero' in low and 'telemetry' in low
    assert 'no analytics' in low
    assert 'no network' in low
    assert 'runs/<job>/evidence/terms.csv' in text
    assert 'runs/<job>/' in text


def test_support_github_latest_and_no_time_promise():
    text = (ROOT / 'SUPPORT.md').read_text(encoding='utf-8')
    low = text.lower()
    assert 'github issues only' in low
    assert 'latest version' in low
    assert 'best-effort' in low
    assert 'evidence card' in low
    assert 'secrets' in low and 'tokens' in low
    for pattern in ('within 24 hours', 'within 48 hours', 'within one day',
                    'within 1 business day', 'guaranteed reply',
                    'guaranteed response', 'we will respond by', 'sla'):
        assert pattern not in low, pattern


def test_scripts_no_network_imports():
    scripts = sorted((ROOT / 'scripts').glob('*.py'))
    assert scripts, 'no scripts found'
    for banned in BANNED_NETWORK:
        pattern = re.compile(rf'^\s*(import|from)\s+{re.escape(banned)}\b',
                             re.M)
        for script in scripts:
            text = script.read_text(encoding='utf-8-sig')
            assert not pattern.search(text), f'{banned} in {script.name}'
