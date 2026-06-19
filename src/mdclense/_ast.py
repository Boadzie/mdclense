"""Spec-correct Markdown-to-plain-text engine built on a CommonMark AST.

This is the ``engine="ast"`` backend. Unlike the regex engine, it parses Markdown
to a syntax tree first (via markdown-it-py) and renders plain text by walking typed
nodes. Because the parser already knows what is structure and what is content, whole
classes of regex bugs disappear — most importantly, intraword underscores
(``my_var_name``, ``__init__``) are never mistaken for emphasis.

The optional ``markdown-it-py`` dependency is imported lazily so that zero-dependency
users of the regex engine never pay for it. Install it with::

    pip install mdclense[robust]
"""

from __future__ import annotations

import re

CODE_PLACEHOLDER = "[CODE BLOCK]"

# GFM task-list checkbox left as literal text by the core parser (no plugin).
_TASK_CHECKBOX = re.compile(r"^\[[ xX]\]\s+")

# Inline nodes whose markup we discard while keeping the text they wrap.
_INLINE_WRAPPERS = {"em", "strong", "s", "link", "image"}


def _require_markdown_it():
    try:
        from markdown_it import MarkdownIt
        from markdown_it.tree import SyntaxTreeNode
    except ImportError as exc:  # pragma: no cover - exercised via message in tests
        raise ImportError(
            "engine='ast' requires the optional 'robust' extra. "
            "Install it with: pip install mdclense[robust]"
        ) from exc
    return MarkdownIt, SyntaxTreeNode


class AstEngine:
    """Renders a markdown-it token tree to plain text."""

    def __init__(self) -> None:
        MarkdownIt, self._SyntaxTreeNode = _require_markdown_it()
        # gfm-like gives tables + strikethrough; linkify needs an extra package,
        # so we disable it to keep the dependency footprint to one package.
        self._md = MarkdownIt("gfm-like").disable("linkify")

    def to_text(self, markdown_text: str) -> str:
        tokens = self._md.parse(markdown_text)
        tree = self._SyntaxTreeNode(tokens)
        return "\n\n".join(
            block for block in (self._block(c) for c in tree.children) if block != ""
        )

    # -- block level ---------------------------------------------------------

    def _block(self, node) -> str:
        t = node.type

        if t in ("paragraph", "heading"):
            return self._inline(node.children[0]) if node.children else ""
        if t in ("fence", "code_block"):
            return CODE_PLACEHOLDER
        if t == "hr":
            return ""
        if t == "table":
            # Drop the tabular layout but keep cell text (one row per line). This
            # is more content-preserving than the regex engine, which discards
            # whole table rows.
            rows = []
            for section in node.children:  # thead, tbody
                for tr in section.children:
                    cells = [self._block(cell) for cell in tr.children]
                    row = " ".join(c for c in cells if c != "")
                    if row != "":
                        rows.append(row)
            return "\n".join(rows)
        if t == "blockquote":
            return "\n\n".join(
                b for b in (self._block(c) for c in node.children) if b != ""
            )
        if t in ("bullet_list", "ordered_list"):
            return "\n".join(
                item for item in (self._block(c) for c in node.children) if item != ""
            )
        if t == "list_item":
            inner = "\n".join(
                b for b in (self._block(c) for c in node.children) if b != ""
            )
            return _TASK_CHECKBOX.sub("", inner)
        if t == "inline":
            return self._inline(node)

        # Unknown/forward-compatible block: recurse, else fall back to raw content.
        if node.children:
            return "\n\n".join(
                b for b in (self._block(c) for c in node.children) if b != ""
            )
        return node.content or ""

    # -- inline level --------------------------------------------------------

    def _inline(self, node) -> str:
        return "".join(self._inline_part(c) for c in node.children)

    def _inline_part(self, node) -> str:
        t = node.type

        if t in ("text", "code_inline"):
            return node.content
        if t in ("softbreak", "hardbreak"):
            return "\n"
        if t == "html_inline":
            return ""
        if t in _INLINE_WRAPPERS:
            # Keep wrapped text (link text / image alt / emphasized text), drop markup.
            return "".join(self._inline_part(c) for c in node.children)

        if node.children:
            return "".join(self._inline_part(c) for c in node.children)
        return node.content or ""
