#!/usr/bin/env python3
"""Color code and frame it as a Carbon code window (DESIGN.md "Code windows").

Import: code_window(code, language, source, marks=()) -> HTML string.
CLI, for a hand-written page:
    python3 tools/code_window.py --language python --source src/layers.py [--mark 3 ...] < code.txt
"""
import argparse
import html
import re
import sys

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_by_name
from pygments.util import ClassNotFound

RAINBOW = 3  # bracket colors b0..b2 by depth, as in his editor
C_STORAGE = ("struct", "static", "const", "enum", "sizeof")


def code_window(code: str, language: str, source: str, marks=()) -> str:
    """source: the file path, or the language name when the code has no file. marks: 1-based lines to wrap in <mark>."""
    code = code.strip("\n")
    try:
        lexer = get_lexer_by_name(language.lower(), stripnl=False, ensurenl=False)
    except ClassNotFound:
        lexer = TextLexer(stripnl=False, ensurenl=False)
    spans = highlight(code, lexer, HtmlFormatter(nowrap=True)).removesuffix("\n")
    if lexer.name == "C":
        # orchid colors storage words like flow words
        for word in C_STORAGE:
            spans = spans.replace(f'<span class="k">{word}</span>', f'<span class="kd">{word}</span>')
    spans = re.sub(r'<span class="n">([A-Z][A-Z0-9_]+)</span>', r'<span class="no">\1</span>', spans)
    # a name before "(" is a function; a name after "->" or "." is a member
    spans = re.sub(
        r'<span class="nf?">(\w+)</span>(?=(?:<span class="w">\s*</span>)?<span class="p">\()',
        r'<span class="nf">\1</span>', spans)
    spans = re.sub(r'(-&gt;</span>|\.</span>)<span class="n">(\w+)</span>', r'\1<span class="py">\2</span>', spans)
    depth = 0

    def bracket(char):
        nonlocal depth
        if char in "([{":
            depth += 1
            return f'<span class="b{(depth - 1) % RAINBOW}">{char}</span>'
        depth -= 1
        return f'<span class="b{depth % RAINBOW}">{char}</span>'

    def punct(m):
        return "".join(bracket(ch) if ch in "()[]{}" else f'<span class="p">{ch}</span>' for ch in m.group(1))

    spans = re.sub(r'<span class="p">(.*?)</span>', punct, spans)
    if marks:
        lines = spans.split("\n")
        for n in marks:
            if not 1 <= n <= len(lines):
                raise ValueError(f"mark {n} is outside lines 1..{len(lines)}")
            lines[n - 1] = f"<mark>{lines[n - 1]}</mark>"
        spans = "\n".join(lines)
    return ('<figure class="win"><figcaption class="bar">'
            '<span class="lights" aria-hidden="true"><i></i><i></i><i></i></span>'
            f'<span class="source">{html.escape(source)}</span></figcaption>'
            f'<pre class="hl"><code>{spans}</code></pre></figure>')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--language", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--mark", type=int, action="append", default=[])
    args = parser.parse_args()
    print(code_window(sys.stdin.read(), args.language, args.source, args.mark))


if __name__ == "__main__":
    main()
