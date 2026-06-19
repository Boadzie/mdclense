"""Regression tests for content-corruption bugs found in the regex engine.

The intraword-underscore cases are the headline bugs: the regex engine treats a
``_`` inside a word as emphasis and deletes it, corrupting identifiers, paths, and
prose. The ``ast`` engine fixes them because it parses structure first. The regex
engine is expected to fail (``xfail``), the ast engine must pass.
"""

import pytest

# --- Intraword underscores must NOT be treated as emphasis (CommonMark rule) ---
# These have underscores *between* word characters, so they are never emphasis.

INTRAWORD_UNDERSCORE_CASES = [
    ("set my_var_name here", "set my_var_name here"),   # snake_case identifier
    ("a_b_c_d", "a_b_c_d"),                             # underscores between word chars
    ("path/to/some_file_name.py", "path/to/some_file_name.py"),
]


@pytest.mark.parametrize("src,expected", INTRAWORD_UNDERSCORE_CASES)
def test_intraword_underscores_preserved(engine_parser, engine, src, expected):
    if engine == "regex":
        pytest.xfail("regex engine eats intraword underscores; use engine='ast'")
    assert engine_parser.parse(src) == expected


# --- Documented CommonMark behavior, identical on both engines ---
# Underscores flush against the token boundary (e.g. a dunder) ARE emphasis per
# the spec, exactly as GitHub renders them. Both engines therefore strip them.

def test_dunder_is_emphasis_per_spec(engine_parser):
    assert engine_parser.parse("the __init__ method") == "the init method"


# --- Cases both engines must get right; lock them against regression ---

CORRECT_BOTH = [
    ("compute a * b * c", "compute a * b * c"),   # spaced asterisks are not emphasis
    ("un*believe*able", "unbelieveable"),         # intraword * IS emphasis (CommonMark)
    (r"5 \* 3 = 15", "5 * 3 = 15"),               # escaped asterisk
    ("Use `arr[0]` to index", "Use arr[0] to index"),  # brackets inside inline code
]


@pytest.mark.parametrize("src,expected", CORRECT_BOTH)
def test_correct_on_all_engines(engine_parser, src, expected):
    assert engine_parser.parse(src) == expected
