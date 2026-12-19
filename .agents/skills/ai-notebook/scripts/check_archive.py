"""Read-only integrity and navigation checks for AI-Notebook. Python 3.10+."""
import argparse
import hashlib
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
import re
import sys
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile, BadZipFile


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = set()

    def handle_starttag(self, tag, attrs):
        for attr, value in attrs:
            if attr in ("src", "href", "poster") and value:
                self.paths.add(value)


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def verify(root, deep=False):
    root = root.resolve()
    problems = []
    seen = set()
    archive_count = 0
    member_count = 0
    size = 0
    manifest = root / "projects" / "SHA256SUMS"
    for lineno, line in enumerate(manifest.read_text("utf-8-sig").splitlines(), 1):
        match = re.fullmatch(r"([a-f0-9]{64})  (.+)", line)
        if not match:
            problems.append(f"Invalid row {lineno}")
            continue
        expected, name = match.groups()
        p = root / name
        if (p.is_absolute() and not p.resolve().is_relative_to(root)) or (
            PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts
            or "\\" in name or ":" in name or p.is_symlink() or name.casefold() in seen
        ):
            problems.append(f"Ambiguous entry {lineno}: {name}")
            continue
        seen.add(name.casefold())
        try:
            if not p.is_file():
                problems.append("Missing: " + name)
                continue
            size += p.stat().st_size
            if digest(p) != expected:
                problems.append("Changed: " + name)
                continue
            if deep and p.suffix.lower() == ".zip":
                with ZipFile(p) as z:
                    if z.testzip() is not None:
                        problems.append("CRC mismatch: " + name)
                    archive_count += 1
                    member_count += sum(not entry.is_dir() for entry in z.infolist())
        except (OSError, BadZipFile, RuntimeError, ValueError) as err:
            problems.append(f"Unreadable: {name} ({err})")
    if not seen:
        problems.append("Empty manifest")
    required = [
        "projects/3d/outputs/EmberInn/Assets/Walk/AfterHours.unity",
        "projects/3d/outputs/EmberInn/Assets/EmberInn.unity",
        "projects/3d/outputs/Windows/EmberInn.exe",
        "projects/3d/outputs/Cloudfall/Explore/Assets/Cloudfall.unity",
        "projects/3d/outputs/Cloudfall/Cloudfall.blend",
        "projects/3d/outputs/Cloudfall/Traveller.blend",
        "projects/3d/outputs/Cloudfall/Windows/Cloudfall.exe",
        "projects/early/Unity-sources.zip", "projects/early/LanternInn-Windows.zip",
        "projects/early/Design.md", "projects/pixel-lab/Research.md.txt",
        "projects/pixel-lab/work/trainset.json", "projects/pixel-lab/work/service.json",
        "projects/pixel-lab/references/2831184.jpg", "projects/pixel-lab/references/28204411.jpg",
        "projects/pixel-lab/references/26086128.jpg",
        "skills/game-dev-loop/SKILL.md"
    ]
    for name in required:
        if name.casefold() not in seen:
            problems.append("Not archived: " + name)
    docs = [root / n for n in ("README.md", "PROFILE.md", "AGENTS.md", "AI.md", "MAINTENANCE.md", "打开笔记.html",
                                "projects/README.md", "projects/pixel-lab.md", "projects/early/Design.md",
                                "book/SUMMARY.md", "skills/README.md", ".agents/skills/ai-notebook/SKILL.md")]
    docs.extend(p for p in (root / ".agents/skills").glob("*/SKILL.md") if p not in docs)
    for part in ("journal", "methods", "skills/game-dev-loop", "projects/3d/outputs"):
        docs.extend((root / part).rglob("*.md"))
    docs.append(root / "projects/3d/outputs/Cloudfall/导览.html")
    checked = 0
    for doc in docs:
        if not doc.is_file():
            problems.append(f"Missing page: {doc.relative_to(root)}")
            continue
        text = doc.read_text("utf-8-sig")
        if doc.suffix == ".md":
            text = re.sub(r'(?ms)^\s*\x60{3}.*?^\s*\x60{3}', '', text)
            links = set(re.findall(r"\]\(([^)\r\n]+)\)", text))
        else:
            reader = Links()
            reader.feed(text)
            links = reader.paths
        for url in sorted(links):
            parsed = urlsplit(url)
            if parsed.scheme in ("http", "https", "data", "mailto") or not parsed.path:
                continue
            path = (doc.parent / unquote(parsed.path)).resolve()
            checked += 1
            if not path.is_relative_to(root) or not path.exists():
                problems.append(f"Bad link: {doc.relative_to(root)} -> {url}")
    print(f"Archive: {len(seen)} entries, {size:,} bytes; pages: {len(docs)}; file links: {checked}")
    if deep:
        print(f"ZIP: {archive_count} containers, {member_count} files read back")
    for error in problems:
        print(error, file=sys.stderr)
    print(f"FAIL: {len(problems)} issue(s)" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument("--deep", action="store_true", help="Also read ZIP members and verify CRCs")
    args = parser.parse_args()
    try:
        sys.exit(verify(args.root, args.deep))
    except (OSError, UnicodeError) as exc:
        print("FAIL:", exc, file=sys.stderr)
        sys.exit(1)
