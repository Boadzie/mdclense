"""Tests for engine selection and the public API surface."""

import pytest

from mdclense.parser import MarkdownParser


def test_default_engine_is_regex():
    assert MarkdownParser().engine == "regex"


def test_explicit_regex_engine():
    assert MarkdownParser(engine="regex").engine == "regex"


def test_unknown_engine_raises_value_error():
    with pytest.raises(ValueError, match="unknown engine"):
        MarkdownParser(engine="bogus")


def test_ast_engine_constructs_when_available():
    pytest.importorskip("markdown_it")
    parser = MarkdownParser(engine="ast")
    assert parser.engine == "ast"
    assert parser.parse("# Hi **there**") == "Hi there"


def test_both_engines_share_interface():
    pytest.importorskip("markdown_it")
    for engine in ("regex", "ast"):
        out = MarkdownParser(engine=engine).parse("plain text")
        assert out == "plain text"
