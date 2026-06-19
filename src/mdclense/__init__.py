"""mdclense — convert Markdown to clean plain text.

Public API:

    from mdclense import MarkdownParser

    MarkdownParser().parse(md)              # zero-dependency regex engine (default)
    MarkdownParser(engine="ast").parse(md)  # spec-correct; needs: pip install mdclense[robust]
"""

from mdclense.parser import MarkdownParser

__all__ = ["MarkdownParser", "__version__"]
__version__ = "0.1.1"
