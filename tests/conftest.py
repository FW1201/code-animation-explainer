import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, 'skills', 'code-animation-explainer')
SCRIPTS = os.path.join(SKILL, 'scripts')
STYLES = os.path.join(SKILL, 'assets', 'styles')
EXAMPLE = os.path.join(ROOT, 'examples', 'handdrawn-skill-demo')
FIXTURES = os.path.join(ROOT, 'tests', 'fixtures')

sys.path.insert(0, SCRIPTS)


def run_script(name, *args, timeout=300, runner=None):
    cmd = (runner or [sys.executable]) + [os.path.join(SCRIPTS, name), *map(str, args)]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=ROOT)


@pytest.fixture
def run():
    return run_script
