# `mdclense`

> A lightweight, efficient Python library for converting Markdown to plain text. `mdclense` strips away all Markdown formatting while preserving the original content, making it perfect for text analysis, content extraction, and data processing pipelines.

Ideal for **AI/LLM pipelines** — cleaning text for RAG ingestion, embeddings, and
prepping or normalizing model input/output — where you want fast, deterministic,
content-preserving stripping rather than routing every document through a model.

## Features

- Two engines: a **zero-dependency** regex engine and an opt-in **spec-correct** AST engine
- Preserves content while removing formatting
- Handles complex nested structures
- Clean whitespace management
- JSON-like structure support
- Deterministic and offline — no network, no API keys

## Choosing an engine

| | `engine="regex"` (default) | `engine="ast"` |
|---|---|---|
| Dependencies | None (standard library) | `markdown-it-py` |
| Correctness | Best-effort | CommonMark-correct |
| Intraword underscores (`my_var_name`) | ⚠️ can be mangled | ✅ preserved |
| Idempotent on real docs | No | Yes |
| Install | `pip install mdclense` | `pip install mdclense[robust]` |

```python
from mdclense import MarkdownParser

MarkdownParser().parse(md)               # zero-dependency, default
MarkdownParser(engine="ast").parse(md)   # spec-correct (needs the [robust] extra)
```

Use the **regex** engine for quick, dependency-free stripping of typical prose. Use
the **ast** engine when correctness matters — code-heavy text, identifiers with
underscores, or anything you need to be reliable at scale.

## Supported Markdown Elements

- Headers (ATX and Setext style)
- Emphasis (bold, italic, bold-italic)
- Links and images
- Lists (ordered, unordered, and task lists)
- Code blocks and inline code
- Blockquotes
- Tables
- Horizontal rules
- HTML tags
- Strikethrough
- Footnotes
- Escaped characters

## Installation

```bash
pip install mdclense            # zero-dependency regex engine
pip install mdclense[robust]    # adds the spec-correct AST engine
```

## Quick Start

```python
from mdclense import MarkdownParser


# Create a parser instance
parser = MarkdownParser()

# Convert markdown to plain text
markdown_text = """
# Hello World

This is a **bold** and *italic* text with a [link](http://example.com).

- List item 1
- List item 2
"""

plain_text = parser.parse(markdown_text)
print(plain_text)
```

Output:

```
Hello World

This is a bold and italic text with a link.

List item 1
List item 2
```

## Advanced Usage

### Handling JSON-like Structures

```python
# Parse markdown content from JSON-like structure
json_text = '"answer": "This is **bold** text with a [link](url)"'
plain_text = parser.parse(json_text)
print(plain_text)  # Output: This is bold text with a link
```

### Working with Code Blocks

````python
markdown_text = '''
Here's some code:

```python
def hello():
    print("world")
````

'''

plain_text = parser.parse(markdown_text)
print(plain_text) # Code blocks are replaced with [CODE BLOCK] placeholder

````

## API Reference

### MarkdownParser Class

```python
class MarkdownParser:
    def __init__(self, engine: str = "regex"):
        """engine: "regex" (zero-dependency, default) or "ast" (needs [robust])."""

    def parse(self, markdown_text: str) -> str:
        """
        Convert markdown text to plain text by removing all markdown formatting.

        Args:
            markdown_text (str): The markdown text to be converted

        Returns:
            str: Plain text without markdown formatting
        """
````

### Guarantees

- **Both engines:** `parse()` never raises and always returns a `str`; plain
  alphanumeric words are never deleted. Verified against the full CommonMark spec
  corpus and property-based tests.
- **`engine="ast"`:** CommonMark-correct, and idempotent on realistic documents
  (`parse(parse(x)) == parse(x)`). Note that `__init__`-style tokens are treated as
  emphasis per the CommonMark spec (exactly as GitHub renders them).

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## Testing

The suite runs every test against each available engine and includes the official
CommonMark spec corpus (652 cases), property-based tests (Hypothesis), and
golden-file regression tests.

```bash
# Install development dependencies (includes both engines)
pip install -e ".[test]"

# Run the full suite
pytest

# With coverage
pytest --cov=mdclense --cov-report=term-missing
```

CI runs the suite on Python 3.11–3.13 in two configurations — zero-dependency
(regex only) and full (both engines) — plus `ruff` and `mypy`.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Inspired by the need for a simple, dependency-free Markdown to plain text converter
- Thanks to all contributors who have helped shape this project
