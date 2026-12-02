#!/usr/bin/env python3
"""Generate customer-facing copies of internal RFP answer files.

Usage:
    python3 -I make_customer_version.py [--rewrites RULES.json] FILE-internal.md [...]

For each input file named <name>-internal.md the script writes <name>.md:
  - next to the input file, or
  - if the input sits under a folder named "internal", at the same path
    outside that folder (internal/<batch>/x-internal.md -> <batch>/x.md).

What it removes or changes:
  - internal-only spans wrapped in <!-- internal --> ... <!-- /internal -->,
    on one line or across several lines (the markers are HTML comments, so
    a markdown preview of the internal file still shows the text between them)
  - the optional header blockquote that starts with "> **Internal version.**"
  - every "> **Note (uncertain points, internal only):**" blockquote
  - "- Local: ..." and "- Lab: ..." list items
  - markdown links, converted to plain text so they survive copy-paste:
        "- [Title](https://...): description"  ->  "- Title: https://... (description)"
        inline "[text](https://...)"           ->  "text (https://...)"
        in-file anchors "[2.2](#...)"           ->  "2.2"

--rewrites is a fallback for customer-only wording that can't be expressed
with internal markers. It applies after the conversion. The
file is a JSON list whose entries are either ["old text", "new text"] or
{"regex": "pattern", "replace": "replacement"}. Rules that match nothing in
any input file are reported, so stale rules are easy to spot.

After writing, the script checks each output for leftovers (local paths,
Notes, markdown links, unbalanced internal markers, em-dashes) and prints a
warning for each one found.
"""
import argparse
import json
import re
import sys
from pathlib import Path

LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
LEARN_ITEM = re.compile(r"^(\s*)- \[([^\]]+)\]\((https?://[^)\s]+)\)(?::\s*(.*))?$")
INTERNAL_SPAN = re.compile(r"[ \t]*<!--\s*internal\s*-->.*?<!--\s*/internal\s*-->", re.S)
INTERNAL_BLOCK_STARTS = ("> **Internal version.**", "> **Note (uncertain points")
LEFTOVER_CHECKS = {
    "local path": re.compile(r"(^|[\s`(])/(Users|home)/"),
    "internal Note": re.compile(r"internal only"),
    "markdown link": re.compile(r"\]\((https?://|#)"),
    "internal marker": re.compile(r"<!--\s*/?internal\s*-->"),
    "em-dash": re.compile("\u2014"),
}


def convert_links(line: str) -> str:
    m = LEARN_ITEM.match(line)
    if m and not LINK.search(m.group(4) or ""):
        indent, text, url, desc = m.groups()
        out = f"{indent}- {text}: {url}"
        return f"{out} ({desc.strip()})" if desc else out

    def repl(mm):
        text, target = mm.group(1), mm.group(2)
        return text if target.startswith("#") else f"{text} ({target})"

    return LINK.sub(repl, line)


def strip_internal_spans(src: str) -> str:
    src = INTERNAL_SPAN.sub("", src)
    # a line that held only an internal span is now blank or whitespace
    return "\n".join(line.rstrip() for line in src.split("\n"))


def transform(src: str) -> str:
    out, lines, i = [], strip_internal_spans(src).splitlines(), 0
    while i < len(lines):
        line = lines[i]
        if line.startswith(INTERNAL_BLOCK_STARTS):
            while i < len(lines) and lines[i].startswith(">"):
                i += 1
            if i < len(lines) and not lines[i].strip() and out and not out[-1].strip():
                i += 1  # swallow the blank line that followed the block
            continue
        if re.match(r"^\s*- (Local|Lab):", line):
            i += 1
            continue
        out.append(convert_links(line))
        i += 1
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out) + "\n")


def load_rules(path):
    if not path:
        return []
    rules = []
    for entry in json.loads(Path(path).read_text(encoding="utf-8")):
        if isinstance(entry, dict):
            rules.append(("regex", entry["regex"], re.compile(entry["regex"]), entry["replace"]))
        else:
            old, new = entry
            rules.append(("text", old, old, new))
    return rules


def apply_rules(text, rules, hits):
    for kind, key, pattern, new in rules:
        if kind == "text":
            n = text.count(pattern)
            text = text.replace(pattern, new)
        else:
            text, n = pattern.subn(new, text)
        hits[key] = hits.get(key, 0) + n
    return text


def output_path(p: Path) -> Path:
    parts = p.resolve().parts
    if "internal" in parts[:-1]:
        i = len(parts) - 1 - parts[::-1].index("internal")
        p = Path(*parts[:i], *parts[i + 1:])
    return p.with_name(p.name[: -len("-internal.md")] + ".md")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rewrites", help="JSON file with customer-only rewrite rules")
    ap.add_argument("files", nargs="+", help="internal answer files named *-internal.md")
    args = ap.parse_args(argv)

    rules, hits, problems = load_rules(args.rewrites), {}, 0
    for p in map(Path, args.files):
        if not p.name.endswith("-internal.md"):
            print(f"skip (not *-internal.md): {p}")
            continue
        text = apply_rules(transform(p.read_text(encoding="utf-8")), rules, hits)
        dst = output_path(p)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(text, encoding="utf-8")
        print(f"wrote {dst}")
        for name, rx in LEFTOVER_CHECKS.items():
            for n, line in enumerate(text.splitlines(), 1):
                if rx.search(line):
                    problems += 1
                    print(f"  WARNING {dst.name}:{n}: {name}: {line.strip()[:100]}")

    for kind, key, _, _ in rules:
        if not hits.get(key):
            print(f"WARNING: rewrite rule matched nothing: {key[:80]}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
