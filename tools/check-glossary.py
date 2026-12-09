#!/usr/bin/env python3
"""Check the form of GLOSSARY.md: entry shape, duplicate terms, _Avoid_ clashes.

Rule: AGENTS.md § Site rules, "Terms" (user said 2026-11-20): GLOSSARY.md is
the one source of terms, and each entry's _Avoid_ line lists the words a page
must not use for that term. An entry is exactly three lines, then one blank line:
    **term**:
    one definition line
    _Avoid_: word, word (qualifier), ...
A trailing parenthesis on an _Avoid_ item, such as "(alone)" or "(for BPE
alone)", is a qualifier; it is stripped before items are compared. Items are
split on commas, as ~/dev/learning/krafton-jungle/scripts/check-glossary-avoid.py
splits them.

Kinds:
  malformed      a term line without exactly one definition line and one
                 _Avoid_ line after it, or an _Avoid_ line with no items
  stray          a line after an entry that is neither blank, a heading, nor
                 part of an entry (prose right under a heading, before its
                 first entry, is a section note and is allowed)
  duplicate-term a term spelled twice (case-insensitive)
  avoid-is-term  an _Avoid_ item that is the spelling of an entry's term
  shared-avoid   one _Avoid_ item under two entries: a reader cannot tell
                 which term replaces it. Not a hit when both items carry
                 qualifiers and the qualifiers differ ("깨진 글자 (alone)" and
                 "깨진 글자 (for this)"); a hit when either item is bare or
                 both carry the same qualifier (user decided 2026-12-09)

usage: tools/check-glossary.py [GLOSSARY.md] | --selftest
Prints one line per hit: path:line:col: kind "context".
Exit 0: no hit. 1: a hit. 2: usage or read error.
"""
import re
import sys
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent.parent / "GLOSSARY.md"
TERM = re.compile(r"^\*\*(.+)\*\*:$")
AVOID = "_Avoid_:"
QUALIFIER = re.compile(r"\s*\([^()]*\)\s*$")


def avoid_items(line: str) -> list:
    """Return (col, item, key, qualifier) per _Avoid_ item.

    key is the item without its qualifier, lowercase; qualifier is the
    parenthesis text, lowercase, or "" for a bare item.
    """
    out = []
    col = len(AVOID)
    for raw in line[len(AVOID):].split(","):
        item = raw.strip()
        if item:
            m = QUALIFIER.search(item)
            key = (item[:m.start()] if m else item).strip().lower()
            qualifier = " ".join(m.group().split()).lower() if m else ""
            out.append((col + raw.index(item) + 1, item, key, qualifier))
        col += len(raw) + 1
    return out


def hits(text: str) -> list:
    """Return (line, col, kind, context) for each hit, in text order."""
    lines = text.splitlines()
    found = []
    terms = {}   # lowercase term -> (line, term)
    avoids = []  # (line, col, item, key, qualifier, term)
    in_note = True  # prose after a heading, before its first entry, is a section note
    i = 0
    while i < len(lines):
        line = lines[i]
        n = i + 1
        m = TERM.match(line)
        if m:
            term = m.group(1).strip()
            in_note = False
            key = term.lower()
            if key in terms:
                found.append((n, 3, "duplicate-term",
                              f"{term} (first at line {terms[key][0]})"))
            else:
                terms[key] = (n, term)
            definition = lines[i + 1] if i + 1 < len(lines) else ""
            if definition.startswith(AVOID):
                found.append((n, 1, "malformed", f"{term}: no definition line"))
                avoid_at = 1
            elif not definition.strip() or TERM.match(definition) or definition.startswith("#"):
                found.append((n, 1, "malformed", f"{term}: no definition line"))
                i += 1
                continue
            else:
                avoid_at = 2
            avoid = lines[i + avoid_at] if i + avoid_at < len(lines) else ""
            if not avoid.startswith(AVOID):
                found.append((n, 1, "malformed", f"{term}: no _Avoid_ line after the definition"))
                i += avoid_at
                continue
            items = avoid_items(avoid)
            if not items:
                found.append((n + avoid_at, 1, "malformed", f"{term}: _Avoid_ line has no items"))
            for col, item, akey, qualifier in items:
                avoids.append((n + avoid_at, col, item, akey, qualifier, term))
            i += avoid_at + 1
            continue
        if line.startswith("#"):
            in_note = True
        elif line.strip() and not in_note:
            kind = "malformed" if line.startswith(AVOID) else "stray"
            found.append((n, 1, kind, " ".join(line.split())[:60]))
        i += 1

    earlier = {}  # key -> [(line, item, qualifier, term)]
    for n, col, item, key, qualifier, term in avoids:
        if key in terms:
            found.append((n, col, "avoid-is-term", f"{item} under {term} is the term {terms[key][1]}"))
        for ln, first_item, first_qualifier, first_term in earlier.get(key, []):
            if first_term.lower() == term.lower():
                continue
            if qualifier and first_qualifier and qualifier != first_qualifier:
                continue
            found.append((n, col, "shared-avoid",
                          f"{item} under {term}; {first_item} under {first_term} (line {ln})"))
            break
        earlier.setdefault(key, []).append((n, item, qualifier, term))
    return sorted(found)


def selftest() -> int:
    clean = "# t\n\n## Language\n\n### A\n\n**client**:\nThe program.\n_Avoid_: 손님, 클라 (alone)\n"
    cases = [
        (clean, []),
        (clean + "\n**server**:\n_Avoid_: 서버\n", ["malformed"]),
        (clean + "\n**server**:\nThe other end.\n\n", ["malformed"]),
        (clean + "\n**server**:\nThe other end.\nmore text\n_Avoid_: 서버\n",
         ["malformed", "stray", "malformed"]),
        (clean + "\n**server**:\nThe other end.\n_Avoid_:\n", ["malformed"]),
        (clean + "\nA loose sentence.\n", ["stray"]),
        (clean + "\n**Client**:\nAgain.\n_Avoid_: 고객\n", ["duplicate-term"]),
        (clean + "\n**server**:\nThe other end.\n_Avoid_: 서버, client (in prose)\n", ["avoid-is-term"]),
        (clean + "\n**server**:\nThe other end.\n_Avoid_: 서버, 클라\n", ["shared-avoid"]),
        (clean + "\n**server**:\nThe other end.\n_Avoid_: 서버, 클라 (for a server)\n", []),
        (clean + "\n**server**:\nThe other end.\n_Avoid_: 서버, 클라 (alone)\n", ["shared-avoid"]),
        ("Intro prose.\n\n" + clean.replace("### A\n", "### A\n\nA section note.\n"), []),
    ]
    failed = [(text, want, got) for text, want in cases
              if (got := sorted(h[2] for h in hits(text))) != sorted(want)]
    for text, want, got in failed:
        print(f"selftest FAILED: {text!r} want {want} got {got}")
    if not failed:
        print(f"selftest passed: {len(cases)} cases")
    return 1 if failed else 0


def main(args: list) -> int:
    if args == ["--selftest"]:
        return selftest()
    if len(args) > 1 or any(a.startswith("-") for a in args):
        print("usage: tools/check-glossary.py [GLOSSARY.md] | --selftest", file=sys.stderr)
        return 2
    path = Path(args[0]) if args else DEFAULT
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        print(f"{path}: cannot read: {e}", file=sys.stderr)
        return 2
    found = hits(text)
    for line, col, kind, context in found:
        print(f'{path}:{line}:{col}: {kind} "{context}"')
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
