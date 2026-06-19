"""Golden-file regression tests.

Each ``<name>.md`` input has a reviewed expected output per engine, stored as
``<name>.<engine>.txt``. The engines differ (regex is a best-effort stripper, ast
is spec-correct), so goldens are kept per engine. A missing golden for an engine is
skipped — that is how new engines get added without retrofitting every fixture at once.
"""

from pathlib import Path

import pytest
from conftest import make_parser

GOLDEN_DIR = Path(__file__).parent / "corpus" / "golden"
INPUTS = sorted(GOLDEN_DIR.glob("*.md"))


@pytest.mark.parametrize("md_path", INPUTS, ids=[p.stem for p in INPUTS])
def test_golden(engine, md_path):
    expected_path = md_path.with_suffix(f".{engine}.txt")
    if not expected_path.exists():
        pytest.skip(f"no {engine} golden for {md_path.name}")
    actual = make_parser(engine).parse(md_path.read_text())
    assert actual == expected_path.read_text()
