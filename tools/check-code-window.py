#!/usr/bin/env python3
"""Find a code window that does not follow DESIGN.md section 3a.

Rule: DESIGN.md "Code windows" (user decided 2026-12-04). A page with a code
window (class="win") must:
  1. link assets/code-window.css by absolute URL after site.css,
  2. use the exact markup of tools/code_window.py,
  3. add no .win or .hl rules in its own CSS (inline <style> or a relative link).
The site pre-push hook (~/.claude/scripts/page-check/git-pre-push.py) runs the
copy in the pushed tree on each note it checks, and refuses a push with a hit.

usage: tools/check-code-window.py <file or dir>... | --selftest
Prints one line per hit: path:line: message.
Exit 0: no hit. 1: a hit. 2: usage or read error.
"""
import re
import sys
import tempfile
from pathlib import Path

SITE_LINK = "benjohnbill.github.io/assets/site.css"
CODE_LINK = '<link rel="stylesheet" href="https://benjohnbill.github.io/assets/code-window.css">'
MARKUP = re.compile(
    r'<figure class="win"><figcaption class="bar"><span class="lights" aria-hidden="true">'
    r'<i></i><i></i><i></i></span><span class="source">[^<]+</span></figcaption>'
    r'<pre class="hl"><code>')
STYLE = re.compile(r"<style[^>]*>(.*?)</style>", re.S)
LINK = re.compile(r'<link\b[^>]*\brel="stylesheet"[^>]*>')
HREF = re.compile(r'\bhref="([^"]+)"')
COMMENT = re.compile(r"/\*.*?\*/", re.S)
WINDOW_RULE = re.compile(r"\.(?:win|hl)\b")


class ReadError(Exception):
    pass


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def css_hits(css: str, offset_line: int) -> list:
    """Return 1-based lines (in the outer file) of .win or .hl rules in css."""
    css = COMMENT.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), css)
    return [offset_line + css.count("\n", 0, m.start()) for m in WINDOW_RULE.finditer(css)]


def hits(path: Path, text: str) -> list:
    """Return (line, message) for each hit, in text order."""
    if 'class="win"' not in text:
        return []
    found = []
    site = text.find(SITE_LINK)
    code = text.find(CODE_LINK)
    if site < 0 or code < site:
        found.append((line_of(text, code if code >= 0 else 0) if code >= 0 else 1,
                      "code-window.css is not linked after site.css"))
    for m in re.finditer(r'class="win"', text):
        start = text.rfind("<", 0, m.start())
        if not MARKUP.match(text, start):
            found.append((line_of(text, m.start()), "code window not made by tools/code_window.py"))
    for m in STYLE.finditer(text):
        for n in css_hits(m.group(1), line_of(text, m.start(1))):
            found.append((n, f'page CSS styles .win or .hl (inline style:{n})'))
    for m in LINK.finditer(text):
        href = HREF.search(m.group(0))
        if not href or re.match(r"[a-z]+:|//|/", href.group(1)):
            continue
        css_path = path.parent / href.group(1)
        try:
            css = css_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            raise ReadError(f"{css_path}: cannot read: {e}") from e
        for n in css_hits(css, 1):
            found.append((line_of(text, m.start()), f"page CSS styles .win or .hl ({href.group(1)}:{n})"))
    return sorted(found)


def files(args: list) -> list:
    out = []
    for arg in args:
        p = Path(arg)
        out.extend(sorted(p.rglob("*.html")) if p.is_dir() else [p])
    return out


def selftest() -> int:
    sys.path.insert(0, str(Path(__file__).parent))
    from code_window import code_window

    head = f'<link rel="stylesheet" href="https://{SITE_LINK}">\n'
    window = code_window("x = 1", "python", "a.py")
    old = '<div class="win"><div class="bar"><i></i><i></i><i></i><span>a.c</span></div><pre class="hl">x</pre></div>'
    cases = [
        ("canonical", head + CODE_LINK + "\n" + window, None, []),
        ("no link", head + window, None, ["linked"]),
        ("old markup", head + CODE_LINK + "\n" + old, None, ["made by"]),
        ("inline css", head + CODE_LINK + "\n<style>.win { margin: 0 }</style>\n" + window, None, ["styles"]),
        ("linked css", head + CODE_LINK + '\n<link rel="stylesheet" href="note.css">\n' + window,
         ".win .k { color: red }", ["styles"]),
        ("no window", head + "<pre>x</pre>", None, []),
    ]
    failed = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, page, note_css, want in cases:
            d = Path(tmp) / name.replace(" ", "-")
            d.mkdir()
            if note_css is not None:
                (d / "note.css").write_text(note_css, encoding="utf-8")
            p = d / "page.html"
            p.write_text(page, encoding="utf-8")
            got = [next(k for k in ("linked", "made by", "styles") if k in msg) for _, msg in hits(p, page)]
            if got != want:
                failed.append((name, want, got))
    for name, want, got in failed:
        print(f"selftest FAILED: {name}: want {want} got {got}")
    if not failed:
        print(f"selftest passed: {len(cases)} cases")
    return 1 if failed else 0


def main(args: list) -> int:
    if args == ["--selftest"]:
        return selftest()
    if not args or any(a.startswith("-") for a in args):
        print("usage: tools/check-code-window.py <file or dir>... | --selftest", file=sys.stderr)
        return 2
    found = False
    for path in files(args):
        try:
            text = path.read_text(encoding="utf-8")
            page_hits = hits(path, text)
        except (OSError, UnicodeDecodeError) as e:
            print(f"{path}: cannot read: {e}", file=sys.stderr)
            return 2
        except ReadError as e:
            print(e, file=sys.stderr)
            return 2
        for line, message in page_hits:
            found = True
            print(f"{path}:{line}: {message}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
