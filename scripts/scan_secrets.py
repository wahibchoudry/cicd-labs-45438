"""Scan tracked files and full git history for common credential patterns.

Usage: python scripts/scan_secrets.py
Exits 1 if anything that looks like a real credential is found.
"""

from __future__ import annotations

import re
import subprocess
import sys

PATTERNS = {
    "GitHub personal access token": re.compile(r"gh[pous]_[A-Za-z0-9]{36,}"),
    "GitHub fine-grained token": re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    "AWS access key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "Private key block": re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----"),
    "OpenAI/Anthropic style API key": re.compile(r"(?:sk|sk-ant)-[A-Za-z0-9_-]{20,}"),
    "Google API key": re.compile(r"AIza[0-9A-Za-z_-]{35}"),
    "Slack token": re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    "Hard-coded password": re.compile(r"(?i)\bpassword\s*=\s*['\"][^'\"\s]{4,}['\"]"),
}


def git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    if result.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def scan(label: str, text: str) -> list[str]:
    findings = []
    for name, pattern in PATTERNS.items():
        match = pattern.search(text)
        if match:
            snippet = match.group(0)[:12] + "..."
            findings.append(f"{label}: possible {name} ({snippet})")
    return findings


def main() -> int:
    files = [f for f in git("ls-files").splitlines() if f]
    findings: list[str] = []
    for path in files:
        try:
            with open(path, encoding="utf-8", errors="ignore") as handle:
                findings.extend(scan(f"file {path}", handle.read()))
        except OSError:
            continue

    commits = git("rev-list", "--all").splitlines()
    diff = git("log", "--all", "-p", "--unified=0")
    findings.extend(scan("git history", diff))

    # De-duplicate while keeping order.
    seen = set()
    unique = [f for f in findings if not (f in seen or seen.add(f))]

    print(f"Scanned {len(files)} tracked files and {len(commits)} commits in full history.")
    if unique:
        print(f"Found {len(unique)} potential secret(s):")
        for item in unique:
            print(" -", item)
        return 1
    print("No credential patterns found in the working tree or git history.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
