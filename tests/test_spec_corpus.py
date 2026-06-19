"""Robustness sweep over the official CommonMark spec corpus.

The 652 spec examples are a diverse, adversarial sample of real Markdown. We do not
assert a specific rendering for each (the spec defines HTML, not plain text); instead
we assert the guarantees that must hold for *every* input on *every* engine:

  * parsing never raises
  * the result is always a ``str``

This is the objective scoreboard that catches ReDoS, exceptions, and edge-case
explosions. Engine-specific correctness lives in the golden + property suites.
"""

import json
from pathlib import Path

import pytest

CORPUS = json.loads(
    (Path(__file__).parent / "corpus" / "commonmark_spec.json").read_text()
)

IDS = [f"example-{c['example']}" for c in CORPUS]
MARKDOWN = [c["markdown"] for c in CORPUS]


def test_corpus_loaded():
    assert len(CORPUS) > 600, "CommonMark spec corpus looks truncated"


@pytest.mark.parametrize("md", MARKDOWN, ids=IDS)
def test_never_crashes_and_returns_str(engine_parser, md):
    out = engine_parser.parse(md)
    assert isinstance(out, str)


# Realistic documents — the kind of content the library is actually used on.
# (Adversarial spec inputs that encode literal Markdown via escapes/entities are
# deliberately excluded; see test_idempotent_on_realistic_docs.)
REALISTIC_DOCS = [
    "# Title\n\nA **bold** word and a [link](http://x.com) and `code`.",
    "- one\n- two\n- three",
    "> quote\n>\n> more",
    "Paragraph with my_var_name and a/path/file_name.py here.",
    "1. first\n2. second\n\nText after.",
    "Heading\n=======\n\nBody text with *emphasis*.",
]


def test_idempotent_on_realistic_docs(engine_parser, engine):
    """parse(parse(x)) == parse(x): stripped output is a fixed point.

    Scoped to realistic content on purpose. Full-corpus idempotence is provably
    impossible for *any* Markdown stripper: inputs may encode literal
    Markdown-looking text via escapes/entities (e.g. ``\\*`` or ``&#35;``), so the
    plain-text output is itself valid Markdown that a second pass keeps stripping.
    The regex engine is not idempotent even here, so this is an ast-only guarantee.
    """
    if engine == "regex":
        pytest.skip("regex engine is not idempotent; ast-only goal")
    for doc in REALISTIC_DOCS:
        once = engine_parser.parse(doc)
        assert engine_parser.parse(once) == once, f"non-idempotent on: {doc!r}"
