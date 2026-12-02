#!/usr/bin/env python3
"""Find text that a published page must not hold: a form of address, or emoji.

Rules: AGENTS.md "Address" and DESIGN.md section 5 (user decided 2026-12-02).
The other section 5 bans need a reader; this script checks only these two.
The site pre-push hook (~/.claude/scripts/page-check/git-pre-push.py) runs the
copy in the pushed tree on each note it checks, and refuses a push with a hit.

usage: tools/check-text.py <file or dir>... | --selftest
Prints one line per hit: path:line:col: kind "context".
Exit 0: no hit. 1: a hit. 2: usage or read error.
Not seen: emoji written as an HTML entity (&#x1F600;).
"""
import re
import sys
from pathlib import Path

ADDRESS = ["오라버니"]

# Emoji_Presentation=Yes, from https://www.unicode.org/Public/18.0.0/ucd/emoji/emoji-data.txt
# These characters show as emoji without U+FE0F. Text symbols such as
# U+2713 check mark and U+2717 ballot X are not in the set: tables use them.
EMOJI_PRESENTATION = """
231A-231B 23E9-23EC 23F0 23F3 25FD-25FE 2614-2615 2648-2653 267F 2693 26A1
26AA-26AB 26BD-26BE 26C4-26C5 26CE 26D4 26EA 26F2-26F3 26F5 26FA 26FD 2705
270A-270B 2728 274C 274E 2753-2755 2757 2795-2797 27B0 27BF 2B1B-2B1C 2B50
2B55 1F004 1F0CF 1F18E 1F191-1F19A 1F1E6-1F1FF 1F201 1F21A 1F22F 1F232-1F236
1F238-1F23A 1F250-1F251 1F300-1F320 1F32D-1F335 1F337-1F37C 1F37E-1F393
1F3A0-1F3CA 1F3CF-1F3D3 1F3E0-1F3F0 1F3F4 1F3F8-1F43E 1F440 1F442-1F4FC
1F4FF-1F53D 1F54B-1F54E 1F550-1F567 1F57A 1F595-1F596 1F5A4 1F5FB-1F64F
1F680-1F6C5 1F6CC 1F6D0-1F6D2 1F6D5-1F6D9 1F6DC-1F6DF 1F6EB-1F6EC 1F6F4-1F6FC
1F7E0-1F7EB 1F7F0 1F90C-1F93A 1F93C-1F945 1F947-1F9FF 1FA70-1FA7C 1FA80-1FAC6
1FAC8 1FACC-1FADD 1FADF-1FAEB 1FAEF-1FAFA
"""


def char_class(spec: str) -> str:
    parts = []
    for token in spec.split():
        first, _, last = token.partition("-")
        part = re.escape(chr(int(first, 16)))
        if last:
            part += "-" + re.escape(chr(int(last, 16)))
        parts.append(part)
    return "[" + "".join(parts) + "]"


# A text character followed by U+FE0F (variation selector 16) also shows as emoji.
PATTERNS = [
    ("address", re.compile("|".join(map(re.escape, ADDRESS)))),
    ("emoji", re.compile(char_class(EMOJI_PRESENTATION) + "|[^\\s]\uFE0F")),
]


def hits(text: str) -> list:
    """Return (line, col, kind, context) for each hit, in text order."""
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        for kind, pattern in PATTERNS:
            for m in pattern.finditer(line):
                context = " ".join(line[max(0, m.start() - 20):m.end() + 20].split())
                found.append((n, m.start() + 1, kind, context))
    return sorted(found)


def files(args: list) -> list:
    out = []
    for arg in args:
        p = Path(arg)
        out.extend(sorted(p.rglob("*.html")) if p.is_dir() else [p])
    return out


def selftest() -> int:
    cases = [
        ("오라버니, 여기를 보세요", ["address"]),
        ("<img alt=\"오라버니께 드리는 그림\">", ["address"]),
        ("완료 \U0001F600", ["emoji"]),
        ("<td>\u2705 통과</td>", ["emoji"]),
        ("<td>\u2714\uFE0F</td>", ["emoji"]),
        ("<td>\u2713</td><td>\u2717</td><td>\u2715</td> \u2192 \u00b7", []),
        ("오라버 형제 노드 뼈대", []),
    ]
    failed = [(text, want, got) for text, want in cases
              if (got := [h[2] for h in hits(text)]) != want]
    for text, want, got in failed:
        print(f"selftest FAILED: {text!r} want {want} got {got}")
    if not failed:
        print(f"selftest passed: {len(cases)} cases")
    return 1 if failed else 0


def main(args: list) -> int:
    if args == ["--selftest"]:
        return selftest()
    if not args or any(a.startswith("-") for a in args):
        print("usage: tools/check-text.py <file or dir>... | --selftest", file=sys.stderr)
        return 2
    found = False
    for path in files(args):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            print(f"{path}: cannot read: {e}", file=sys.stderr)
            return 2
        for line, col, kind, context in hits(text):
            found = True
            print(f'{path}:{line}:{col}: {kind} "{context}"')
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
