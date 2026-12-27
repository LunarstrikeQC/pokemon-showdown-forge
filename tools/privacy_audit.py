#!/usr/bin/env python3
"""Pre-sync / pre-release privacy audit (stdlib only, offline).

Scans the repository tree for things that must never ship in the public
Pokemon Showdown Forge: e-mail addresses, local home paths, private/Tailscale-range IPs,
token-shaped strings, a non-empty bundled username list, and drift between
``mobile/`` and its GitHub Pages copy ``docs/``.

Usage:
    python3 tools/privacy_audit.py [--root DIR] [--json]
                                   [--allow-local-list]

Exit code 0 = clean, 1 = findings. ``--allow-local-list`` downgrades a
non-empty local ``data/usernames.txt`` (normal for a user, fatal for a
release package) to a warning. This file excludes itself from the scan
because it contains the detection patterns.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "dist", "__pycache__"}
# Local runtime data is git-ignored; only the shipped placeholders are scanned.
DATA_ALLOW = {".gitkeep", "usernames.txt.example"}
ALLOWED_EMAILS = {"noreply@github.com"}
ALLOWED_EMAIL_DOMAINS = {"example.com", "example.org", "example.net"}

PATTERNS = {
    "email": re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    "home_path": re.compile(r"(?:/home/[a-z_][\w-]*|/Users/[A-Za-z][\w-]*"
                            r"|[A-Za-z]:\\Users\\[^\\\s]+)"),
    # RFC1918 + CGNAT 100.64.0.0/10 (Tailscale range).
    "private_ip": re.compile(
        r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}"
        r"|192\.168\.\d{1,3}\.\d{1,3}"
        r"|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}"
        r"|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3})\b"),
    "token": re.compile(
        r"(?:gh" r"p_[A-Za-z0-9]{20,}|github" r"_pat_[A-Za-z0-9_]{20,}"
        r"|sk" r"-[A-Za-z0-9]{20,}|AK" r"IA[0-9A-Z]{16}"
        r"|xox" r"[baprs]-[A-Za-z0-9-]{10,})"),
}


def iter_files(root):
    self_path = Path(__file__).resolve()
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        rel = path.relative_to(root)
        if SKIP_DIRS & set(rel.parts):
            continue
        if rel.parts[0] == "data" and path.name not in DATA_ALLOW:
            continue
        if path.resolve() == self_path:
            continue
        yield rel, path


def audit(root, allow_local_list=False):
    root = Path(root).resolve()
    findings, warnings, scanned = [], [], 0
    for rel, path in iter_files(root):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue  # binary asset; nothing textual to leak
        scanned += 1
        for kind, pattern in PATTERNS.items():
            for match in pattern.finditer(text):
                value = match.group(0)
                if kind == "email" and (
                        value.lower() in ALLOWED_EMAILS
                        or value.rsplit("@", 1)[-1].lower()
                        in ALLOWED_EMAIL_DOMAINS):
                    continue
                findings.append({"kind": kind, "file": str(rel),
                                 "match": value[:80]})
    usernames = root / "data" / "usernames.txt"
    if usernames.exists() and usernames.read_text(
            encoding="utf-8", errors="replace").strip():
        entry = {"kind": "nonempty_username_list",
                 "file": "data/usernames.txt",
                 "match": "list must ship empty"}
        (warnings if allow_local_list else findings).append(entry)
    mobile, docs = root / "mobile", root / "docs"
    if mobile.is_dir() and docs.is_dir():
        names = {p.relative_to(mobile) for p in mobile.rglob("*") if p.is_file()}
        names |= {p.relative_to(docs) for p in docs.rglob("*") if p.is_file()}
        for rel in sorted(names, key=str):
            if str(rel) in {"README.md", ".nojekyll"}:
                continue  # known, intentional differences
            a, b = mobile / rel, docs / rel
            if not a.exists() or not b.exists() or a.read_bytes() != b.read_bytes():
                findings.append({"kind": "mobile_docs_drift",
                                 "file": str(rel),
                                 "match": "mobile/ and docs/ differ"})
    return {"root": str(root), "files_scanned": scanned,
            "findings": findings, "warnings": warnings,
            "clean": not findings}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--allow-local-list", action="store_true")
    args = parser.parse_args(argv)
    report = audit(args.root, allow_local_list=args.allow_local_list)
    if args.json:
        print(json.dumps(report, indent=1))
    else:
        print(f"privacy audit: {report['files_scanned']} files scanned, "
              f"{len(report['findings'])} finding(s), "
              f"{len(report['warnings'])} warning(s)")
        for entry in report["warnings"]:
            print(f"  WARNING {entry['kind']}: {entry['file']} ({entry['match']})")
        for entry in report["findings"]:
            print(f"  FINDING {entry['kind']}: {entry['file']} ({entry['match']})")
        print("CLEAN" if report["clean"] else "NOT CLEAN — do not sync/release")
    return 0 if report["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
