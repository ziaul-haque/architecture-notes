"""Check the notes: links, ADR structure, index coverage, and anything private.

    python scripts/check.py             while drafting
    python scripts/check.py --publish   before pushing; also rejects unfilled sections

Put names that must never appear, one per line, in an untracked `.sanitize-terms` file.
"""
import re
import subprocess
import sys
from pathlib import Path

ADR_SECTIONS = ["## Context", "## Decision", "## Alternatives considered", "## Consequences"]
PRIVATE = {
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "AWS access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    "private IP": re.compile(
        r"\b(?:10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2})\b"),
    "email address": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]*[A-Za-z]\b"),
}
UNFILLED = "TODO(author)"
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def repo_files(root):
    """Tracked files plus new ones git would add, so ignored files are skipped."""
    out = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root, capture_output=True, check=True).stdout.decode("utf-8")
    return [root / p for p in out.split("\0") if p and (root / p).is_file()]


def load_terms(root):
    path = root / ".sanitize-terms"
    if not path.exists():
        return []
    return [t.strip() for t in path.read_text(encoding="utf-8").splitlines() if t.strip()]


def check(root, files, terms, publish=False):
    problems = []
    texts = {}
    for path in files:
        try:
            texts[path] = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

    for path, text in texts.items():
        name = path.relative_to(root).as_posix()
        for number, line in enumerate(text.splitlines(), 1):
            for label, pattern in PRIVATE.items():
                if pattern.search(line):
                    problems.append(f"{name}:{number}: {label}")
            for term in terms:
                if term.lower() in line.lower():
                    problems.append(f"{name}:{number}: private term")
            if publish and path.suffix == ".md" and UNFILLED in line:
                problems.append(f"{name}:{number}: section still needs the author")
        if path.suffix == ".md":
            for target in LINK.findall(text):
                if re.match(r"[a-z]+:|#", target):
                    continue
                if not (path.parent / target.split("#")[0]).exists():
                    problems.append(f"{name}: broken link {target}")

    adrs = sorted(p for p in texts if p.parent == root / "adr" and p.suffix == ".md")
    for expected, path in enumerate(adrs, 1):
        if not path.name.startswith(f"{expected:04d}-"):
            problems.append(f"adr/{path.name}: expected number {expected:04d}")
        for section in ADR_SECTIONS:
            if section not in texts[path].splitlines():
                problems.append(f"adr/{path.name}: missing '{section}'")

    index = texts.get(root / "README.md", "")
    for path in texts:
        name = path.relative_to(root).as_posix()
        if name.startswith(("adr/", "design-notes/")) and f"({name})" not in index:
            problems.append(f"{name}: not linked from README.md")
    return problems


def main():
    root = Path(__file__).resolve().parent.parent
    terms = load_terms(root)
    problems = check(root, repo_files(root), terms, "--publish" in sys.argv[1:])
    print("\n".join(problems) or "All checks passed")
    if not terms:
        print("Note: no .sanitize-terms file, so private names were not checked")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
