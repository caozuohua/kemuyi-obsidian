"""Dependency-free structural validation; does not verify legal correctness."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path, PurePosixPath
import re
from urllib.parse import unquote, urlsplit

WIKILINK = re.compile(r"\[\[([^\]\n]+)\]\]")
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
HTTPS = re.compile(r"\]\(https://[^\s)]+\)")
DATE = re.compile(r"核对日期[：: ]+(\d{4}-\d{2}-\d{2})")
SECTIONS = re.compile(r"^## (?:校对依据|进一步查阅依据)\s*$", re.M)
CATEGORY = {"penalties", "traffic", "signs", "safety", "documents", "practice", "vehicle"}
MD_LINK = re.compile(r"\[[^\]\n]+\]\(([^\s)]+)\)")


def markup_lines(content: str):
    """Return (line number, text) outside fenced code blocks."""
    fence = None
    for number, line in enumerate(content.splitlines(), 1):
        match = FENCE.match(line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence) and re.fullmatch(r"\s*" + re.escape(marker) + r"\s*", line):
                fence = None
            continue
        if fence is None:
            yield number, line


def table_width(line: str) -> int | None:
    """Check the explicit pipe-delimited table convention used by this vault."""
    line = line.strip()
    if not (line.startswith("|") and line.endswith("|")):
        return None
    return len(re.split(r"(?<!\\)\|", line[1:-1]))


def validate(root: Path) -> tuple[list[str], dict[str, int]]:
    errors = []
    paths = sorted([*root.glob("*.md"), *root.glob("nodes/**/*.md"), *root.glob("docs/**/*.md")])
    files = {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8") for p in paths}
    nodes = {p for p in files if p.startswith("nodes/")}
    names = {}
    for path in files:
        names.setdefault(PurePosixPath(path).stem, []).append(path)
    for name, matches in names.items():
        if len(matches) > 1:
            errors.append(f"ambiguous filename: {name}: {matches}")
    references = 0
    adjacency = {}
    for path, content in files.items():
        adjacency[path] = set()
        width = None
        for number, line in markup_lines(content):
            columns = table_width(line)
            if columns is None:
                width = None
            elif width is None:
                width = columns
            elif width != columns:
                errors.append(f"{path}:{number}: table has {columns} cells, expected {width}")
            for value in WIKILINK.findall(line):
                references += 1
                target = value.split("|", 1)[0].split("#", 1)[0].strip().removesuffix(".md")
                if not target:
                    continue  # Heading reference in the current note.
                candidates = ([target + ".md"] if "/" in target and target + ".md" in files else []) if "/" in target else names.get(target, [])
                if len(candidates) != 1:
                    errors.append(f"{path}:{number}: unresolved/ambiguous wikilink: {value}")
                elif candidates[0] == path:
                    errors.append(f"{path}:{number}: self wikilink: {value}")
                else:
                    adjacency[path].add(candidates[0])
            # Verify relative Markdown file links; do not open external URLs.
            for link in MD_LINK.findall(line):
                url = urlsplit(link)
                if url.scheme or url.netloc or not url.path:
                    continue
                target_path = (root / path).parent / unquote(url.path)
                if not target_path.resolve().is_relative_to(root.resolve()) or not target_path.is_file():
                    errors.append(f"{path}:{number}: missing local link: {link}")
    moc = "科目一总览.md"
    for node in sorted(nodes - adjacency.get(moc, set())):
        errors.append(f"{node}: absent from MOC")
    if moc not in files or not nodes:
        errors.append("missing MOC or nodes")
    index_path = root / "data/node-index.json"
    by_path = {}
    ids = set()
    try:
        index = json.loads(index_path.read_text(encoding="utf-8"))
        if index.get("schema_version") != 1 or not isinstance(index.get("nodes"), list):
            raise ValueError("unsupported index schema")
        for entry in index["nodes"]:
            if not isinstance(entry, dict):
                errors.append("index record is not an object")
                continue
            node_id, category, path, status = (entry.get(k) for k in ("id", "category", "path", "review_status"))
            if not isinstance(node_id, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", node_id):
                errors.append(f"invalid node id: {node_id}")
            elif node_id in ids:
                errors.append(f"duplicate node id: {node_id}")
            else:
                ids.add(node_id)
            if not isinstance(category, str) or category not in CATEGORY:
                errors.append(f"invalid category: {category}")
            if not isinstance(path, str) or path not in nodes:
                errors.append(f"index path is not a knowledge node: {path}")
                continue
            if path in by_path:
                errors.append(f"duplicate indexed path: {path}")
            by_path[path] = status
            if status not in ("source-linked", "needs-review"):
                errors.append(f"{path}: invalid review status: {status}")
    except (OSError, ValueError, AttributeError) as exc:
        errors.append(f"invalid or missing index: {exc}")
    for path in sorted(nodes):
        content = files[path]
        if path not in by_path:
            errors.append(f"{path}: not indexed")
        plain = "\n".join(line for _, line in markup_lines(content))
        if not re.search(r"^# .+", plain, re.M):
            errors.append(f"{path}: missing main heading")
        if not re.search(r"^## .*易错点", plain, re.M):
            errors.append(f"{path}: missing error-prone section")
        if not re.search(r"^## 关联节点", plain, re.M) or not adjacency.get(path):
            errors.append(f"{path}: missing related node section/link")
        section = SECTIONS.search(plain)
        if not section or not HTTPS.search(plain[section.end():]):
            errors.append(f"{path}: missing source section/HTTPS citation")
        if by_path.get(path) == "source-linked":
            match = DATE.search(plain)
            try:
                if not match:
                    raise ValueError("missing date")
                date.fromisoformat(match.group(1))
            except ValueError:
                errors.append(f"{path}: missing/invalid review date")
        if "尚未逐条验证" in plain and by_path.get(path) != "needs-review":
            errors.append(f"{path}: review status contradicts pending note")
        if by_path.get(path) == "needs-review" and "尚未" not in plain and "待" not in plain:
            errors.append(f"{path}: no explicit pending-review note")
    metrics = {"markdown_files": len(files), "nodes": len(nodes), "wikilinks": references, "source_linked": sum(s == "source-linked" for s in by_path.values()), "needs_review": sum(s == "needs-review" for s in by_path.values())}
    return errors, metrics


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    errors, metrics = validate(args.root.resolve())
    print(json.dumps(metrics, ensure_ascii=False, sort_keys=True))
    for error in errors:
        print("ERROR:", error)
    print(f"{len(errors)} structural errors; no legal/content correctness claim.")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
