"""Shared fixtures for the test suite.

The robustness suite runs against every available parser engine. ``regex`` is the
zero-dependency default and is always present; ``ast`` is added once the optional
markdown-it-py backend is both installed and wired into ``MarkdownParser`` (Phase 2).
"""

import pytest

from mdclense.parser import MarkdownParser


def _ast_available() -> bool:
    """True only if markdown-it-py is installed AND MarkdownParser supports engine='ast'."""
    try:
        import markdown_it  # noqa: F401
    except ImportError:
        return False
    try:
        MarkdownParser(engine="ast")
    except (TypeError, ValueError, ImportError):
        return False
    return True


ENGINES = ["regex"] + (["ast"] if _ast_available() else [])


def make_parser(engine: str) -> MarkdownParser:
    if engine == "regex":
        return MarkdownParser()
    if engine == "ast":
        return MarkdownParser(engine="ast")
    raise ValueError(f"unknown engine: {engine}")


@pytest.fixture(params=ENGINES)
def engine(request) -> str:
    """Parametrizes the test across every available engine."""
    return request.param


@pytest.fixture
def engine_parser(engine) -> MarkdownParser:
    return make_parser(engine)
