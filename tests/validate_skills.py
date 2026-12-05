#!/usr/bin/env python3
"""
AI Skill Navigator — Automated Repository & Supply-Chain Validator.

Checks:
1. Bilingual parity between skills/en and skills/ko (exact directory & slug match).
2. SKILL.md YAML frontmatter validity (name matches directory slug, description present).
3. Supply-chain & privacy safety:
   - Zero compiled/archive binaries across the repository.
   - Zero leaked API keys, private tokens, or local user paths in tracked/public files.
4. README.md skill links integrity (no broken links, every skill listed in both EN and KO catalogs).

Zero external dependencies (Python 3.10+ standard library only).
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"

IGNORED_DIRS = {
    ".git",
    "_work",
    "_raw",
    "_catalog",
    "__pycache__",
    "node_modules",
    ".venv",
    ".pytest_cache",
}

FORBIDDEN_BINARY_EXTS = {
    ".exe", ".dll", ".so", ".dylib", ".bin", ".msi", ".dmg", ".pkg",
    ".apk", ".ipa", ".wasm", ".o", ".a", ".lib", ".pyc", ".pyo",
    ".zip", ".tar", ".gz", ".tgz", ".7z", ".rar", ".jar", ".class",
}

TEXT_SCAN_EXTS = {
    ".md", ".json", ".yml", ".yaml", ".py", ".js", ".ts", ".html", ".css", ".txt", ".bat", ".sh",
}

SECRET_PATTERNS = [
    ("OpenAI/Stripe-like secret key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("GitHub PAT", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("Google API key", re.compile(r"\bAIzaSy[A-Za-z0-9_-]{25,}\b")),
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private key header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]

PRIVATE_PATH_PATTERNS = [
    ("Local Windows user path", re.compile(r"(?i)\bC:\\Users\\[A-Za-z0-9._-]+\\")),
    ("Local macOS user path", re.compile(r"/Users/[A-Za-z0-9._-]+/")),
    ("Local Linux home path", re.compile(r"/home/[A-Za-z0-9._-]+/")),
]


def parse_frontmatter(text: str) -> tuple[dict[str, str], str | None]:
    """Minimal dependency-free YAML frontmatter parser for SKILL.md."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, "Missing opening YAML frontmatter delimiter '---'"

    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return {}, "Missing closing YAML frontmatter delimiter '---'"

    data: dict[str, str] = {}
    current_key: str | None = None
    for raw in lines[1:end_idx]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if not raw.startswith((" ", "\t")) and ":" in raw:
            key, val = raw.split(":", 1)
            current_key = key.strip()
            val = val.strip()
            if val in (">", ">-", "|", "|-"):
                data[current_key] = ""
            else:
                data[current_key] = val.strip('"').strip("'")
        elif current_key is not None:
            chunk = raw.strip()
            data[current_key] = (data[current_key] + " " + chunk).strip() if data[current_key] else chunk

    return data, None


def collect_skills(lang: str) -> dict[str, Path]:
    base = SKILLS_DIR / lang
    found: dict[str, Path] = {}
    if not base.exists():
        return found
    for skill_md in sorted(base.glob("*/*/SKILL.md")):
        rel = skill_md.parent.relative_to(base).as_posix()
        found[rel] = skill_md
    return found


def validate_bilingual_skills(errors: list[str]) -> tuple[dict[str, Path], dict[str, Path]]:
    en_skills = collect_skills("en")
    ko_skills = collect_skills("ko")

    if not en_skills:
        errors.append("No English skills found under skills/en/*/*/SKILL.md")
    if not ko_skills:
        errors.append("No Korean skills found under skills/ko/*/*/SKILL.md")

    only_en = sorted(set(en_skills) - set(ko_skills))
    only_ko = sorted(set(ko_skills) - set(en_skills))
    for rel in only_en:
        errors.append(f"Bilingual parity mismatch: skills/en/{rel} has no matching skills/ko/{rel}")
    for rel in only_ko:
        errors.append(f"Bilingual parity mismatch: skills/ko/{rel} has no matching skills/en/{rel}")

    for lang, mapping in (("en", en_skills), ("ko", ko_skills)):
        for rel, path in mapping.items():
            slug = rel.split("/")[-1]
            text = path.read_text(encoding="utf-8")
            fm, err = parse_frontmatter(text)
            if err:
                errors.append(f"skills/{lang}/{rel}/SKILL.md: {err}")
                continue
            name = fm.get("name", "")
            desc = fm.get("description", "")
            if not name:
                errors.append(f"skills/{lang}/{rel}/SKILL.md: missing 'name' in frontmatter")
            elif name != slug:
                errors.append(f"skills/{lang}/{rel}/SKILL.md: frontmatter name '{name}' != directory '{slug}'")
            if not desc:
                errors.append(f"skills/{lang}/{rel}/SKILL.md: missing 'description' in frontmatter")
            if "license" in fm and not fm["license"]:
                errors.append(f"skills/{lang}/{rel}/SKILL.md: empty 'license' in frontmatter")

    return en_skills, ko_skills


def validate_supply_chain(errors: list[str]) -> int:
    scanned = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in IGNORED_DIRS]
        for fname in filenames:
            fpath = Path(dirpath) / fname
            rel = fpath.relative_to(ROOT).as_posix()
            ext = fpath.suffix.lower()
            scanned += 1

            if ext in FORBIDDEN_BINARY_EXTS:
                errors.append(f"Supply-chain violation: forbidden binary/archive file '{rel}'")
                continue

            # Skip self-test regex definitions in validate_skills.py
            if rel == "tests/validate_skills.py":
                continue

            if ext in TEXT_SCAN_EXTS:
                try:
                    content = fpath.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    errors.append(f"Encoding error: '{rel}' is not valid UTF-8")
                    continue

                for label, pattern in SECRET_PATTERNS:
                    if pattern.search(content):
                        errors.append(f"Secret leak ({label}) detected in '{rel}'")

                for label, pattern in PRIVATE_PATH_PATTERNS:
                    if pattern.search(content):
                        errors.append(f"Privacy leak ({label}) detected in '{rel}'")
    return scanned


def validate_readme_links(en_skills: dict[str, Path], ko_skills: dict[str, Path], errors: list[str]) -> None:
    readme_path = ROOT / "README.md"
    if not readme_path.exists():
        errors.append("Missing README.md")
        return

    text = readme_path.read_text(encoding="utf-8")
    link_re = re.compile(r"\((skills/(en|ko)/[^)\s]+/SKILL\.md)\)")
    found_en: set[str] = set()
    found_ko: set[str] = set()

    for match in link_re.finditer(text):
        rel_link = match.group(1)
        lang = match.group(2)
        target = ROOT / rel_link
        if not target.exists():
            errors.append(f"README.md broken skill link: {rel_link}")
        rel_skill = rel_link.removeprefix(f"skills/{lang}/").removesuffix("/SKILL.md")
        if lang == "en":
            found_en.add(rel_skill)
        else:
            found_ko.add(rel_skill)

    for rel in sorted(set(en_skills) - found_en):
        errors.append(f"README.md missing EN catalog link for: skills/en/{rel}/SKILL.md")
    for rel in sorted(set(ko_skills) - found_ko):
        errors.append(f"README.md missing KO catalog link for: skills/ko/{rel}/SKILL.md")


def main() -> int:
    errors: list[str] = []
    en_skills, ko_skills = validate_bilingual_skills(errors)
    scanned_files = validate_supply_chain(errors)
    validate_readme_links(en_skills, ko_skills, errors)

    print(f"EN skills: {len(en_skills)} | KO skills: {len(ko_skills)} | Files scanned: {scanned_files}")
    if errors:
        print(f"\nFAIL: {len(errors)} issue(s) found:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("PASS: Bilingual parity, frontmatter, supply-chain safety, and README links verified (0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
