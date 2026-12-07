#!/usr/bin/env python3
"""Lint the TOC files of a WoW addon.

Checks, from the addon root (the folder holding the .toc files):

- every file a TOC lists exists. Files listed by an XML file the TOC loads
  (<Script file=...>, <Include file=...>) count as listed and are checked too.
- every .lua file in the repo is listed by at least one TOC, unless .pkgmeta
  ignores it.
- every "## Interface:" and "## Interface-<Type>:" value is a comma-separated
  list of numbers.

Paths under a .pkgmeta "externals" target are fetched by the packager at build
time, so they are not expected to exist in the repo and are not checked.

Standard library only. Exit code 1 if any error was found.

usage: toc_lint.py [addon-root]
"""

import fnmatch
import os
import re
import sys
import xml.etree.ElementTree as ET

SKIP_DIRS = {".git", ".release", ".github", ".vscode", ".idea", "node_modules"}
VARIABLE = re.compile(r"\[[A-Za-z]+\]")
INLINE_DIRECTIVES = re.compile(r"(\s*\[(?:Allow|Exclude)Load[A-Za-z]*\s[^\]]*\])+\s*$")
INTERFACE = re.compile(r"^##\s*Interface(-[A-Za-z]+)?\s*:(.*)$", re.IGNORECASE)

in_actions = os.environ.get("GITHUB_ACTIONS") == "true"
errors = 0
warnings = 0


def report(level, path, line, message):
    global errors, warnings
    if level == "error":
        errors += 1
    else:
        warnings += 1
    where = path if line is None else f"{path}:{line}"
    print(f"{level}: {where}: {message}")
    if in_actions:
        loc = f"file={annotation_prefix}{path}" + ("" if line is None else f",line={line}")
        print(f"::{level} {loc}::{message}")


def rel(path):
    return os.path.relpath(path, root).replace(os.sep, "/")


def read_pkgmeta(root):
    """Return (ignore patterns, external targets) from .pkgmeta.

    A small reader for the two top-level keys this script needs, so it stays
    stdlib only. It reads block lists and maps, not flow style ([a, b]).
    """
    path = None
    for name in (".pkgmeta", "pkgmeta.yaml", "pkgmeta.yml"):
        if os.path.isfile(os.path.join(root, name)):
            path = os.path.join(root, name)
            break
    if path is None:
        return [], []
    ignore, externals = [], []
    section = None
    ext_indent = None
    with open(path, encoding="utf-8-sig") as f:
        for raw in f:
            line = raw.rstrip("\r\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            if not line[0].isspace():
                section = line.split(":", 1)[0].strip()
                continue
            item = line.strip()
            if section == "ignore" and item.startswith("- "):
                ignore.append(item[2:].strip().strip("'\"").rstrip("/"))
            elif section == "externals":
                # targets are the first level of keys under externals; their
                # url/tag/branch children sit deeper.
                indent = len(line) - len(line.lstrip())
                if ext_indent is None:
                    ext_indent = indent
                if indent == ext_indent and ":" in item:
                    externals.append(item.split(":", 1)[0].strip().strip("'\"").rstrip("/"))
    return ignore, externals


def matches(path, patterns):
    for pattern in patterns:
        if fnmatch.fnmatch(path, pattern) or path == pattern or path.startswith(pattern + "/"):
            return True
    return False


def find_case_insensitive(path):
    """Return the real path if one exists that differs only by case, else None."""
    current = root
    for part in rel(path).split("/"):
        if not os.path.isdir(current):
            return None
        hits = [n for n in os.listdir(current) if n.lower() == part.lower()]
        if not hits:
            return None
        current = os.path.join(current, hits[0])
    return current


def check_listed_file(source, line_no, base_dir, entry, listed, seen_xml):
    entry = entry.replace("\\", "/").strip()
    target = os.path.normpath(os.path.join(base_dir, entry))
    target_rel = rel(target)
    if matches(target_rel, externals):
        return
    if VARIABLE.search(entry):
        # [Family], [Game], [TextLocale]: the client fills these in, so accept
        # the line if any file fits the pattern.
        pattern = VARIABLE.sub("*", target_rel)
        found = False
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for name in filenames:
                candidate = rel(os.path.join(dirpath, name))
                if fnmatch.fnmatch(candidate, pattern):
                    listed.add(candidate)
                    found = True
        if not found:
            report("error", source, line_no, f"no file fits '{entry}'")
        return
    if os.path.isfile(target):
        # on Windows and macOS the filesystem ignores case; make sure the
        # listed name is exact anyway, so it works everywhere.
        real = find_case_insensitive(target)
        if real is not None and rel(real) != target_rel:
            report("warning", source, line_no, f"'{entry}' is '{rel(real)}' on disk: the case differs")
        listed.add(rel(real) if real else target_rel)
        if target.lower().endswith(".xml"):
            check_xml(target, listed, seen_xml)
        return
    real = find_case_insensitive(target)
    if real is not None:
        report("warning", source, line_no, f"'{entry}' is '{rel(real)}' on disk: the case differs")
        listed.add(rel(real))
        if real.lower().endswith(".xml"):
            check_xml(real, listed, seen_xml)
        return
    report("error", source, line_no, f"listed file '{entry}' does not exist")


def check_xml(path, listed, seen_xml):
    if path in seen_xml:
        return
    seen_xml.add(path)
    try:
        tree = ET.parse(path)
    except ET.ParseError as e:
        report("error", rel(path), e.position[0], f"XML does not parse: {e}")
        return
    base_dir = os.path.dirname(path)
    for el in tree.iter():
        tag = el.tag.rsplit("}", 1)[-1]
        if tag in ("Script", "Include") and el.get("file"):
            check_listed_file(rel(path), None, base_dir, el.get("file"), listed, seen_xml)


def check_toc(path, listed, seen_xml):
    base_dir = os.path.dirname(path)
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.read().lstrip("﻿").splitlines()
    has_interface = False
    for no, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            continue
        m = INTERFACE.match(line)
        if m:
            has_interface = has_interface or m.group(1) is None
            values = [v.strip() for v in m.group(2).split(",")]
            bad = [v for v in values if not v.isdigit()]
            if bad or not values:
                report("error", rel(path), no, f"Interface value '{m.group(2).strip()}' is not a list of numbers")
            continue
        if line.startswith("#"):
            continue
        entry = INLINE_DIRECTIVES.sub("", line)
        check_listed_file(rel(path), no, base_dir, entry, listed, seen_xml)
    if not has_interface:
        report("error", rel(path), None, "no '## Interface:' line")


def main():
    global root, ignore, externals, annotation_prefix
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    # annotations need paths from the workspace root, which can differ from
    # the addon root when the caller checks out into a subfolder.
    workspace = os.environ.get("GITHUB_WORKSPACE")
    annotation_prefix = ""
    if workspace:
        prefix = os.path.relpath(root, workspace).replace(os.sep, "/")
        if not prefix.startswith(".."):
            annotation_prefix = "" if prefix == "." else prefix + "/"
    ignore, externals = read_pkgmeta(root)

    tocs, luas = [], []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            r = rel(full)
            if matches(r, ignore) or matches(r, externals):
                continue
            if name.lower().endswith(".toc"):
                tocs.append(full)
            elif name.lower().endswith(".lua"):
                luas.append(r)

    if not tocs:
        report("error", ".", None, "no .toc file found")
        return 1

    listed, seen_xml = set(), set()
    for toc in tocs:
        check_toc(toc, listed, seen_xml)

    for lua in luas:
        if lua not in listed:
            report("error", lua, None, "not listed in any TOC (add it, or ignore it in .pkgmeta)")

    print(f"{len(tocs)} TOC file(s), {len(luas)} Lua file(s): {errors} error(s), {warnings} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
