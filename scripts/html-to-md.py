#!/usr/bin/env python3
"""
Convert WordPress HTML to markdown.

Stdlib only — no external dependencies. Handles common WordPress block
markup and standard HTML. For better output, use pandoc instead.

Usage: python html-to-md.py < input.html > output.md
       python html-to-md.py input.html
"""

import re
import sys
from html.parser import HTMLParser


class WPHTMLToMarkdown(HTMLParser):
    def __init__(self):
        super().__init__()
        self.output = []
        self.current_tag = None
        self.tag_stack = []
        self.list_stack = []  # 'ul' or 'ol'
        self.ol_counter = 0
        self.in_code_block = False
        self.code_lang = ""
        self.skip_content = False

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        self.tag_stack.append(tag)
        self.current_tag = tag

        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            level = int(tag[1])
            self.output.append("\n" + "#" * level + " ")
        elif tag == "p":
            self.output.append("\n")
        elif tag == "strong" or tag == "b":
            self.output.append("**")
        elif tag == "em" or tag == "i":
            self.output.append("*")
        elif tag == "a":
            self.output.append("[")
        elif tag == "img":
            alt = attrs_dict.get("alt", "")
            src = attrs_dict.get("src", "")
            self.output.append(f"![{alt}]({src})")
        elif tag == "code":
            if self.tag_stack and "pre" in self.tag_stack:
                lang = ""
                cls = attrs_dict.get("class", "")
                lang_match = re.search(r"language-(\w+)", cls)
                if lang_match:
                    lang = lang_match.group(1)
                self.output.append(f"\n```{lang}\n")
                self.in_code_block = True
            else:
                self.output.append("`")
        elif tag == "pre":
            pass  # handled by code
        elif tag == "blockquote":
            self.output.append("\n> ")
        elif tag == "ul":
            self.list_stack.append("ul")
        elif tag == "ol":
            self.list_stack.append("ol")
            self.ol_counter = 0
        elif tag == "li":
            if self.list_stack and self.list_stack[-1] == "ol":
                self.ol_counter += 1
                self.output.append(f"\n{self.ol_counter}. ")
            else:
                self.output.append("\n- ")
        elif tag == "hr":
            self.output.append("\n---\n")
        elif tag == "br":
            self.output.append("\n")
        elif tag == "figure":
            pass  # content handled by img inside
        elif tag == "figcaption":
            self.skip_content = True

    def handle_endtag(self, tag):
        if self.tag_stack and self.tag_stack[-1] == tag:
            self.tag_stack.pop()

        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.output.append("\n")
        elif tag == "p":
            self.output.append("\n")
        elif tag == "strong" or tag == "b":
            self.output.append("**")
        elif tag == "em" or tag == "i":
            self.output.append("*")
        elif tag == "a":
            href = ""
            # Find the href from the start tag — we'll reconstruct it
            self.output.append(f"]({href})")
        elif tag == "code":
            if self.in_code_block:
                self.output.append("```\n")
                self.in_code_block = False
            else:
                self.output.append("`")
        elif tag == "blockquote":
            self.output.append("\n")
        elif tag == "ul" or tag == "ol":
            if self.list_stack:
                self.list_stack.pop()
            self.output.append("\n")
        elif tag == "figcaption":
            self.skip_content = False

    def handle_data(self, data):
        if self.skip_content:
            return
        # Strip WordPress block comments
        data = re.sub(r"<!--\s*/?wp:\w+.*?-->", "", data)
        if self.in_code_block:
            self.output.append(data)
        else:
            self.output.append(data.strip() if data.strip() else "")

    def handle_comment(self, data):
        pass  # ignore WordPress block comments

    def get_markdown(self) -> str:
        raw = "".join(self.output)
        # Clean up excessive newlines
        raw = re.sub(r"\n{3,}", "\n\n", raw)
        return raw.strip() + "\n"


def convert(html: str) -> str:
    """Convert HTML string to markdown."""
    # Strip WordPress block comments first
    html = re.sub(r"<!--\s*/?wp:\w+[^>]*-->", "", html)
    parser = WPHTMLToMarkdown()
    parser.feed(html)
    return parser.get_markdown()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            html = f.read()
    else:
        html = sys.stdin.read()

    print(convert(html))
