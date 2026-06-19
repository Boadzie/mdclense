"""Packaging / import-surface tests.

These guard the bug where the package init was misnamed ``__.init__.py`` and the
package only imported by accident via PEP-420 namespace fallback.
"""

import importlib


def test_package_imports():
    """The package itself must import (not just the parser submodule)."""
    pkg = importlib.import_module("mdclense")
    assert hasattr(pkg, "MarkdownParser")


def test_top_level_export():
    """MarkdownParser is exported from the package root."""
    from mdclense import MarkdownParser

    assert MarkdownParser().parse("# Hi") == "Hi"


def test_version_string():
    import mdclense

    assert isinstance(mdclense.__version__, str)
    assert mdclense.__version__.count(".") >= 1
