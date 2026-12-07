#!/usr/bin/env python3
"""Fail on text files that start with a UTF-8 BOM or mix line endings.

A BOM at the top of a .toc hides the first "## " line from the client, and
mixed endings make diffs noisy and confuse some editors. One ending per file
is fine, whichever it is.

Standard library only. Exit code 1 if any file fails.

usage: text_lint.py [root]
"""

import os
import sys

EXTENSIONS = {
    ".lua", ".toc", ".xml", ".md", ".txt", ".yml", ".yaml", ".json",
    ".py", ".sh", ".luacheckrc", ".pkgmeta", ".editorconfig", ".gitattributes",
}
NAMES = {".pkgmeta", ".luacheckrc", ".editorconfig", ".gitattributes", ".gitignore"}
SKIP_DIRS = {".git", ".release", "node_modules"}


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    in_actions = os.environ.get("GITHUB_ACTIONS") == "true"
    workspace = os.environ.get("GITHUB_WORKSPACE")
    prefix = ""
    if workspace:
        p = os.path.relpath(root, workspace).replace(os.sep, "/")
        if not p.startswith("..") and p != ".":
            prefix = p + "/"

    failed = checked = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if name not in NAMES and os.path.splitext(name)[1].lower() not in EXTENSIONS:
                continue
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            with open(path, "rb") as f:
                data = f.read()
            checked += 1
            problems = []
            if data.startswith(b"\xef\xbb\xbf"):
                problems.append("starts with a UTF-8 BOM")
            crlf = data.count(b"\r\n")
            lf = data.count(b"\n") - crlf
            cr = data.count(b"\r") - crlf
            kinds = [k for k, n in (("CRLF", crlf), ("LF", lf), ("CR", cr)) if n]
            if len(kinds) > 1:
                counts = ", ".join(f"{n} {k}" for k, n in (("CRLF", crlf), ("LF", lf), ("CR", cr)) if n)
                problems.append(f"mixes line endings ({counts})")
            for problem in problems:
                failed += 1
                print(f"error: {rel}: {problem}")
                if in_actions:
                    print(f"::error file={prefix}{rel}::{problem}")

    print(f"{checked} text file(s) checked: {failed} problem(s)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
