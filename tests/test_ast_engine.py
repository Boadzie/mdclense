"""Behavior tests specific to the spec-correct ast engine."""

import pytest

pytest.importorskip("markdown_it")

from mdclense.parser import MarkdownParser  # noqa: E402


@pytest.fixture
def ast():
    return MarkdownParser(engine="ast")


def test_horizontal_rule_dropped(ast):
    assert ast.parse("before\n\n---\n\nafter") == "before\n\nafter"


def test_table_keeps_cell_text(ast):
    md = "| a | b |\n|---|---|\n| 1 | 2 |"
    assert ast.parse(md) == "a b\n1 2"


def test_table_then_paragraph_preserved(ast):
    # GFM absorbs the trailing line into the table; cell text must survive.
    out = ast.parse("| a | b |\n|---|---|\n| 1 | 2 |\nReal paragraph.")
    assert "Real paragraph." in out


def test_image_alt_text(ast):
    assert ast.parse("![a diagram](x.png)") == "a diagram"


def test_inline_html_stripped(ast):
    assert ast.parse("text <span>inside</span> more") == "text inside more"


def test_ordered_list(ast):
    assert ast.parse("1. one\n2. two\n3. three") == "one\ntwo\nthree"


def test_nested_blockquote(ast):
    out = ast.parse("> outer\n>\n> > inner")
    assert "outer" in out and "inner" in out
    assert ">" not in out


def test_hardbreak(ast):
    assert ast.parse("line one  \nline two") == "line one\nline two"


def test_setext_heading(ast):
    assert ast.parse("Title\n=====\n\nbody") == "Title\n\nbody"
