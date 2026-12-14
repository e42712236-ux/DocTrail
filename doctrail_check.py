"""Offline repository documentation checks."""
import argparse
import difflib
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import unquote
from markdown_it import MarkdownIt

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", ".tox"}
MD = {".md", ".markdown"}


def linked(path):
    return path.is_symlink() or getattr(path, "is_junction", lambda: False)()


def documents(root):
    def fail(error):
        raise error
    for folder, dirs, files in os.walk(root, onerror=fail):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not linked(Path(folder, d)))
        for name in sorted(files):
            path = Path(folder, name)
            if path.suffix.lower() in MD and not linked(path) and path.is_file():
                yield path


def parse(path):
    parser = MarkdownIt().enable("table")
    anchors, links = set(), []
    heading = False
    for token in parser.parse(path.read_text(encoding="utf-8-sig")):
        if token.type == "heading_open":
            heading = True
        if token.type != "inline":
            continue
        if heading:
            title = "".join(t.content for t in token.children if t.type in ("text", "code_inline", "image"))
            base = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            slug, n = base, 0
            while slug in anchors:
                n += 1
                slug = f"{base}-{n}"
            anchors.add(slug)
            heading = False
        line = token.map[0] + 1
        for child in token.children:
            if child.type in ("softbreak", "hardbreak"):
                line += 1
            if child.type in ("link_open", "image"):
                url = child.attrGet("href" if child.type == "link_open" else "src")
                if not re.match(r"^(?:[a-zA-Z][\w+.-]*:|//)", url):
                    links.append((line, url))
    return anchors, links


def nearest(name, choices):
    return next(iter(difflib.get_close_matches(name, sorted(choices), n=1)), "")


def scan(directory):
    root = Path(directory).resolve(strict=True)
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    issues, anchors, refs, cache = [], {}, [], {}
    count = 0

    def report(code, hint=""):
        issues.append(dict(file=source.relative_to(root).as_posix(), line=line,
                           target=unquote(url), code=code, hint=hint))

    paths = list(documents(root))
    for source in paths:
        line, url = 1, ""
        try:
            anchors[source], links = parse(source)
            refs.extend((source, i, u) for i, u in links)
        except (UnicodeError, OSError) as exc:
            report("read", str(exc))

    for source, line, url in refs:
        count += 1
        raw, _, fragment = url.partition("#")
        name = unquote(raw.split("?")[0]).replace("\\", "/")
        fragment = unquote(fragment)
        target = source if not name else (root if name.startswith("/") else source.parent)
        for part in name.split("/"):
            if not part or part == ".":
                continue
            if part == "..":
                if target == root:
                    report("outside")
                    break
                target = target.parent
                continue
            if target not in cache:
                cache[target] = {p.name for p in target.iterdir()} if target.is_dir() else set()
            names = cache[target]
            if part not in names:
                match = next((s for s in sorted(names) if s.casefold() == part.casefold()), "")
                report("case" if match else "missing", match or nearest(part, names))
                break
            target = target / part
            if linked(target):
                report("symlink")
                break
        else:
            if fragment and target in anchors and fragment not in anchors[target]:
                report("anchor", nearest(fragment, anchors[target]))
    return dict(files=len(paths), links=count, issues=issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        data = scan(args.directory)
    except OSError as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        for i in data["issues"]:
            hint = " -> " + i["hint"] if i["hint"] else ""
            print(f"{i['file']}:{i['line']} [{i['code']}] {i['target']}{hint}")
        print(f"{data['files']} documents, {data['links']} local links, {len(data['issues'])} issues")
    return int(bool(data["issues"]))


if __name__ == "__main__":
    sys.exit(main())
