"""Property-based tests (Hypothesis).

These assert invariants that must hold for *any* input, which is what
"robust" actually means: no crashes, no silent content loss, stable output.
"""

import pytest
from conftest import ENGINES, make_parser
from hypothesis import given, settings
from hypothesis import strategies as st

# Words made only of letters/digits — never markdown syntax, so every engine
# must preserve them verbatim.
PLAIN_WORD = st.text(
    alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd")),
    min_size=1,
    max_size=12,
)

# Arbitrary text including markdown metacharacters, to fuzz for crashes.
WILD_TEXT = st.text(
    alphabet=st.characters(
        whitelist_categories=("Lu", "Ll", "Nd", "Zs", "Po", "Sm", "Pd", "Ps", "Pe"),
        whitelist_characters="#*_`~[]()>|-+!\\\n",
    ),
    max_size=200,
)


@pytest.mark.parametrize("engine", ENGINES)
@settings(max_examples=300)
@given(text=WILD_TEXT)
def test_never_raises(engine, text):
    """parse() must never raise and must always return a str."""
    out = make_parser(engine).parse(text)
    assert isinstance(out, str)


@pytest.mark.parametrize("engine", ENGINES)
@settings(max_examples=200)
@given(words=st.lists(PLAIN_WORD, min_size=1, max_size=8))
def test_plain_words_preserved(engine, words):
    """Plain alphanumeric words are content, never syntax — they must survive."""
    src = " ".join(words)
    out = make_parser(engine).parse(src)
    for w in words:
        assert w in out, f"word {w!r} lost from {src!r} -> {out!r}"


@pytest.mark.parametrize("engine", ENGINES)
@settings(max_examples=200)
@given(words=st.lists(PLAIN_WORD, min_size=1, max_size=8))
def test_no_control_chars_introduced(engine, words):
    """parse() must not inject NULs or stray carriage returns."""
    out = make_parser(engine).parse(" ".join(words))
    assert "\x00" not in out
    assert "\r" not in out
