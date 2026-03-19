#!/usr/bin/env python3
"""
Convert markdown to HTML suitable for WordPress.

Stdlib only — no external dependencies. Handles the common cases:
headings, paragraphs, bold, italic, links, images, code blocks,
blockquotes, and lists. For better output, use pandoc instead.

Usage: python md-to-html.py < input.md > output.html
       python md-to-html.py input.md
"""

import re
import sys


def strip_frontmatter(md: str) -> str:
    """Remove YAML frontmatter from markdown."""
    if md.startswith("---"):
        end = md.find("---", 3)
        if end != -1:
            return md[end + 3:].lstrip("\n")
    return md


def convert(md: str) -> str:
    """Convert markdown string to WordPress-compatible HTML."""
    md = strip_frontmatter(md)
    lines = md.split("\n")
    html_parts = []
    i = 0

    while i < len(lines):
        line = lines[i]

        # Fenced code blocks
        if line.strip().startswith("```"):
            lang = line.strip()[3:].strip()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            code = _escape_html("\n".join(code_lines))
            lang_attr = f' class="language-{lang}"' if lang else ""
            html_parts.append(
                f"<!-- wp:code -->\n<pre><code{lang_attr}>{code}</code></pre>\n<!-- /wp:code -->"
            )
            i += 1
            continue

        # Headings
        heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)
        if heading_match:
            level = len(heading_match.group(1))
            text = _inline(heading_match.group(2))
            html_parts.append(
                f"<!-- wp:heading {{\"level\":{level}}} -->\n"
                f"<h{level}>{text}</h{level}>\n"
                f"<!-- /wp:heading -->"
            )
            i += 1
            continue

        # Blockquotes
        if line.strip().startswith("> "):
            quote_lines = []
            while i < len(lines) and lines[i].strip().startswith("> "):
                quote_lines.append(lines[i].strip()[2:])
                i += 1
            text = _inline(" ".join(quote_lines))
            html_parts.append(
                f"<!-- wp:quote -->\n<blockquote><p>{text}</p></blockquote>\n<!-- /wp:quote -->"
            )
            continue

        # Unordered lists
        if re.match(r"^[\s]*[-*+]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^[\s]*[-*+]\s+", lines[i]):
                items.append(_inline(re.sub(r"^[\s]*[-*+]\s+", "", lines[i])))
                i += 1
            li = "\n".join(f"<li>{item}</li>" for item in items)
            html_parts.append(
                f"<!-- wp:list -->\n<ul>\n{li}\n</ul>\n<!-- /wp:list -->"
            )
            continue

        # Ordered lists
        if re.match(r"^[\s]*\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^[\s]*\d+\.\s+", lines[i]):
                items.append(_inline(re.sub(r"^[\s]*\d+\.\s+", "", lines[i])))
                i += 1
            li = "\n".join(f"<li>{item}</li>" for item in items)
            html_parts.append(
                f'<!-- wp:list {{"ordered":true}} -->\n<ol>\n{li}\n</ol>\n<!-- /wp:list -->'
            )
            continue

        # Horizontal rules
        if re.match(r"^[-*_]{3,}\s*$", line):
            html_parts.append("<!-- wp:separator -->\n<hr />\n<!-- /wp:separator -->")
            i += 1
            continue

        # Images on their own line
        img_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", line.strip())
        if img_match:
            alt = _escape_html(img_match.group(1))
            src = img_match.group(2)
            html_parts.append(
                f'<!-- wp:image -->\n<figure><img src="{src}" alt="{alt}" /></figure>\n<!-- /wp:image -->'
            )
            i += 1
            continue

        # Blank lines
        if not line.strip():
            i += 1
            continue

        # Paragraphs (collect consecutive non-blank, non-special lines)
        para_lines = []
        while i < len(lines) and lines[i].strip() and not _is_block_start(lines[i]):
            para_lines.append(lines[i])
            i += 1
        if para_lines:
            text = _inline(" ".join(para_lines))
            html_parts.append(
                f"<!-- wp:paragraph -->\n<p>{text}</p>\n<!-- /wp:paragraph -->"
            )
            continue

        i += 1

    return "\n\n".join(html_parts)


def _is_block_start(line: str) -> bool:
    """Check if a line starts a block element."""
    if line.strip().startswith("```"):
        return True
    if re.match(r"^#{1,6}\s+", line):
        return True
    if line.strip().startswith("> "):
        return True
    if re.match(r"^[\s]*[-*+]\s+", line):
        return True
    if re.match(r"^[\s]*\d+\.\s+", line):
        return True
    if re.match(r"^[-*_]{3,}\s*$", line):
        return True
    if re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", line.strip()):
        return True
    return False


def _escape_html(text: str) -> str:
    """Escape HTML special characters."""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _inline(text: str) -> str:
    """Convert inline markdown (bold, italic, links, images, code)."""
    # Inline code (must come before other inline processing)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    # Images
    text = re.sub(
        r"!\[([^\]]*)\]\(([^)]+)\)",
        r'<img src="\2" alt="\1" />',
        text,
    )
    # Links
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    # Bold (** or __)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"__(.+?)__", r"<strong>\1</strong>", text)
    # Italic (* or _)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    text = re.sub(r"(?<!\w)_(.+?)_(?!\w)", r"<em>\1</em>", text)
    return text


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            md = f.read()
    else:
        md = sys.stdin.read()

    print(convert(md))
