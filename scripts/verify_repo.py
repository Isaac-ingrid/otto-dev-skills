#!/usr/bin/env python3
"""Zero-dependency verifier for the otto-dev-skills repository (Python 3.10+ stdlib only)."""

from __future__ import annotations

import argparse
import hashlib
from html.parser import HTMLParser
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

if sys.version_info < (3, 10):
    sys.stderr.write("Error: Python 3.10 or higher is required.\n")
    raise SystemExit(2)

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = REPO_ROOT / "skills"
EXPECTED_SKILLS = ("otto-dev", "otto-spec", "otto-build", "otto-debug", "otto-docs")
UNIVERSAL_SKILLS = set(EXPECTED_SKILLS)

MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
INLINE_CODE_RE = re.compile(r"(`+)[^\n]*?\1")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
HTML_LINK_ATTRS: dict[str, frozenset[str]] = {
    "a": frozenset({"href"}),
    "img": frozenset({"src", "srcset"}),
    "source": frozenset({"src", "srcset"}),
}
ALLOWED_EXTERNAL_SCHEMES: frozenset[str] = frozenset({"http", "https", "mailto", "data", "tel", "javascript"})
WINDOWS_RESERVED_NAMES: frozenset[str] = frozenset(
    {"con", "prn", "aux", "nul"}
    | {f"com{i}" for i in range(1, 10)}
    | {f"lpt{i}" for i in range(1, 10)}
)

# Check for accidental local developer machine paths or legacy unmigrated skill names across text files
_PRIVATE_ABS_PATH_RE = re.compile(
    r"(?i)(?<![A-Za-z0-9_])(?:[a-z]:(?:\\+|/+)(?:users|projects?|workspaces?|repos?|agent)(?:\\+|/+)|/(?:users|home)/[a-z0-9._-]+/)"
)
_LEGACY_OIL_RE = re.compile(r"\bo" + r"il-(?:explore|research|plan|delegate|code-review|govern|bug-fix|skill-creator)\b")
FORBIDDEN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("local_developer_path", _PRIVATE_ABS_PATH_RE),
    ("legacy_oil_skill_ref", _LEGACY_OIL_RE),
)
TEXT_SCAN_EXTS = {".md", ".py", ".json"}


def parse_frontmatter(skill_md: Path) -> tuple[dict[str, str], str]:
    raw = skill_md.read_bytes()
    if b"\r\n" in raw:
        raise ValueError(f"{skill_md}: contains CRLF line endings")
    text = raw.decode("utf-8")
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        raise ValueError(f"{skill_md}: missing opening YAML frontmatter '---'")
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError(f"{skill_md}: missing closing YAML frontmatter '---'")

    fm: dict[str, str] = {}
    i = 1
    while i < end_idx:
        line = lines[i]
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not m:
            i += 1
            continue
        key, val = m.group(1), m.group(2).strip()
        if val in {">-", "|", ">", "|-"}:
            block: list[str] = []
            i += 1
            while i < end_idx and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
                block.append(lines[i].strip())
                i += 1
            fm[key] = " ".join(part for part in block if part)
            continue
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        fm[key] = val
        i += 1
    body = "\n".join(lines[end_idx + 1 :])
    return fm, body


def extract_heading_slugs_from_text(text: str) -> set[str]:
    """Extract GitHub-style heading anchors from Markdown text (respecting fence lengths & duplicates)."""
    slugs: set[str] = set()
    counts: dict[str, int] = {}
    in_fence = False
    fence_char = ""
    fence_len = 0
    for line in text.splitlines():
        fm = FENCE_RE.match(line)
        if fm:
            marker = fm.group(1)
            if not in_fence:
                in_fence = True
                fence_char, fence_len = marker[0], len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len and not line[fm.end() :].strip():
                in_fence = False
                fence_char, fence_len = "", 0
            continue
        if in_fence:
            continue
        m = re.match(r"^#{1,6}\s+(.*?)\s*#*\s*$", line)
        if not m:
            continue
        heading = re.sub(r"[`*_]", "", m.group(1)).strip().lower()
        base = re.sub(r"[^\w\s-]", "", heading, flags=re.UNICODE).replace(" ", "-").strip("-")
        if not base:
            continue
        idx = counts.get(base, 0)
        counts[base] = idx + 1
        slug = base if idx == 0 else f"{base}-{idx}"
        slugs.add(slug)
    return slugs


def extract_heading_slugs(md_path: Path) -> set[str]:
    return extract_heading_slugs_from_text(md_path.read_text(encoding="utf-8"))


def verify_skills(errors: list[str]) -> None:
    if not SKILLS_ROOT.is_dir():
        errors.append(f"missing skills directory: {SKILLS_ROOT}")
        return
    actual = sorted(p.name for p in SKILLS_ROOT.iterdir() if p.is_dir())
    if set(actual) != set(EXPECTED_SKILLS):
        errors.append(f"unexpected skill dirs: actual={actual} expected={sorted(EXPECTED_SKILLS)}")

    for name in EXPECTED_SKILLS:
        skill_dir = SKILLS_ROOT / name
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"missing SKILL.md: {skill_md}")
            continue
        try:
            fm, _ = parse_frontmatter(skill_md)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        if fm.get("name") != name:
            errors.append(f"{skill_md}: frontmatter name {fm.get('name')!r} != {name!r}")
        desc = fm.get("description", "")
        if not desc:
            errors.append(f"{skill_md}: empty description")
        if "<" in desc or ">" in desc:
            errors.append(f"{skill_md}: angle bracket '<'/'>' not allowed in frontmatter description")
        if not fm.get("license"):
            errors.append(f"{skill_md}: missing license field")


def _parse_srcset_urls(raw_val: str) -> list[str]:
    """Extract candidate URLs using HTML srcset token boundaries, without validating descriptors."""
    # https://html.spec.whatwg.org/multipage/images.html#parsing-a-srcset-attribute
    ascii_whitespace = " \t\n\r\f"
    urls: list[str] = []
    i = 0
    n = len(raw_val)
    while i < n:
        while i < n and (raw_val[i] in ascii_whitespace or raw_val[i] == ","):
            i += 1
        if i >= n:
            break
        start = i
        while i < n and raw_val[i] not in ascii_whitespace:
            i += 1
        token = raw_val[start:i]
        urls.append(token.rstrip(","))
        if token.endswith(","):
            continue

        # Skip descriptors up to the next comma outside parentheses.
        in_parens = False
        while i < n:
            ch = raw_val[i]
            if ch == "(":
                in_parens = True
            elif ch == ")":
                in_parens = False
            elif ch == "," and not in_parens:
                i += 1
                break
            i += 1
    return urls


class _HTMLLinkExtractor(HTMLParser):
    """Extract local href/src/srcset targets from full HTML tags (multiline & unquoted safe)."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.targets: list[tuple[int, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        allowed = HTML_LINK_ATTRS.get(tag.lower())
        if not allowed:
            return
        line_no = self.getpos()[0]
        for attr_name, raw_val in attrs:
            if not attr_name or raw_val is None:
                continue
            key = attr_name.lower()
            if key not in allowed:
                continue
            if key == "srcset":
                for url in _parse_srcset_urls(raw_val):
                    self.targets.append((line_no, url))
            elif val := raw_val.strip():
                self.targets.append((line_no, val))


def _strip_fences_and_inline_code(text: str) -> list[str]:
    cleaned: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for line in text.splitlines():
        fm = FENCE_RE.match(line)
        if fm:
            marker = fm.group(1)
            if not in_fence:
                in_fence = True
                fence_char, fence_len = marker[0], len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len and not line[fm.end() :].strip():
                in_fence = False
                fence_char, fence_len = "", 0
            cleaned.append("")
            continue
        if in_fence:
            cleaned.append("")
            continue
        cleaned.append(INLINE_CODE_RE.sub("", line))
    return cleaned


def check_markdown_links_in_text(
    md_path: Path,
    text: str,
    errors: list[str],
    anchor_cache: dict[Path, set[str]],
    *,
    label: str | None = None,
    repo_root: Path | None = None,
) -> None:
    display = label or str(md_path.relative_to(REPO_ROOT))
    self_resolved = md_path.resolve()
    root_resolved = (repo_root or REPO_ROOT).resolve()
    self_slugs = extract_heading_slugs_from_text(text)
    cleaned_lines = _strip_fences_and_inline_code(text)

    targets: list[tuple[int, str]] = []
    for line_no, line in enumerate(cleaned_lines, start=1):
        for match in MD_LINK_RE.finditer(line):
            targets.append((line_no, match.group(1).strip()))

    parser = _HTMLLinkExtractor()
    parser.feed("\n".join(cleaned_lines))
    parser.close()
    targets.extend(parser.targets)

    for line_no, target in targets:
        if not target:
            continue
        try:
            parsed = urlsplit(target)
        except ValueError:
            errors.append(f"{display}:{line_no}: invalid URL {target!r}")
            continue
        scheme = parsed.scheme.lower()
        if scheme in ALLOWED_EXTERNAL_SCHEMES or (not scheme and parsed.netloc):
            continue
        if scheme:
            errors.append(f"{display}:{line_no}: unsupported URL scheme {target!r}")
            continue
        decoded_path = unquote(parsed.path)
        decoded_anchor = unquote(parsed.fragment)
        if "\x00" in decoded_path or "\x00" in decoded_anchor:
            errors.append(f"{display}:{line_no}: invalid URL {target!r}")
            continue
        if not decoded_path and not decoded_anchor:
            continue
        if decoded_path:
            if decoded_path.startswith("/") or "\\" in decoded_path:
                errors.append(f"{display}:{line_no}: non-relative local link {target!r}")
                continue
            raw_parts = [p for p in decoded_path.split("/") if p and p != "."]
            if any(part.split(".", 1)[0].lower() in WINDOWS_RESERVED_NAMES for part in raw_parts):
                errors.append(f"{display}:{line_no}: invalid local path {target!r}")
                continue
        try:
            target_path = (md_path.parent / decoded_path).resolve() if decoded_path else self_resolved
        except (ValueError, OSError):
            errors.append(f"{display}:{line_no}: invalid URL {target!r}")
            continue
        if not target_path.is_relative_to(root_resolved):
            errors.append(f"{display}:{line_no}: link escapes repository root {target!r}")
            continue
        if target_path != self_resolved and not target_path.exists():
            errors.append(f"{display}:{line_no}: broken link {target!r}")
            continue
        if decoded_anchor and target_path.suffix.lower() == ".md":
            if target_path != self_resolved and not target_path.is_file():
                errors.append(f"{display}:{line_no}: anchor target is not a file {target!r}")
                continue
            try:
                slugs = self_slugs if target_path == self_resolved else anchor_cache.setdefault(
                    target_path, extract_heading_slugs(target_path)
                )
            except (OSError, UnicodeDecodeError):
                errors.append(f"{display}:{line_no}: unreadable markdown target {target!r}")
                continue
            if decoded_anchor.lower() not in slugs:
                errors.append(f"{display}:{line_no}: missing anchor #{decoded_anchor} in {target_path.name}")


def verify_markdown_hygiene_and_links(errors: list[str]) -> None:
    anchor_cache: dict[Path, set[str]] = {}
    for md in sorted(REPO_ROOT.rglob("*.md")):
        if ".git" in md.parts or "node_modules" in md.parts:
            continue
        raw = md.read_bytes()
        if b"\r\n" in raw:
            errors.append(f"{md.relative_to(REPO_ROOT)}: CRLF line endings detected")
        text = raw.decode("utf-8")
        check_markdown_links_in_text(md, text, errors, anchor_cache)


def scan_forbidden_leaks(errors: list[str]) -> None:
    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts or "node_modules" in path.parts:
            continue
        if path.suffix.lower() not in TEXT_SCAN_EXTS:
            continue
        text = path.read_bytes().decode("utf-8")
        for label, pat in FORBIDDEN_PATTERNS:
            if pat.search(text):
                errors.append(f"{path.relative_to(REPO_ROOT)}: forbidden {label} reference")


def verify_scripts_and_fixtures(errors: list[str], warnings: list[str]) -> None:
    for py in sorted(REPO_ROOT.rglob("*.py")):
        if "__pycache__" in py.parts:
            continue
        if b"\r\n" in py.read_bytes():
            errors.append(f"{py.relative_to(REPO_ROOT)}: CRLF line endings detected")

    for jf in sorted(REPO_ROOT.rglob("*.json")):
        if ".git" in jf.parts or "__pycache__" in jf.parts or "node_modules" in jf.parts:
            continue
        raw_json = jf.read_bytes()
        rel_json = jf.relative_to(REPO_ROOT)
        if b"\r\n" in raw_json:
            errors.append(f"{rel_json}: CRLF line endings detected")
        try:
            json.loads(raw_json.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            errors.append(f"{rel_json}: invalid JSON: {exc}")

    fixtures_path = REPO_ROOT / "spec" / "fixtures" / "profile-fixtures.json"
    if not fixtures_path.is_file():
        errors.append(f"missing fixtures file: {fixtures_path}")
        return
    raw = fixtures_path.read_bytes()
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return

    for key in ("fixtures_version", "parse_cases", "file_limit_cases", "glob_cases", "invalid_do_not_edit_cases", "merge_cases"):
        if key not in data:
            errors.append(f"profile-fixtures.json missing key: {key}")

    digest = hashlib.sha256(raw).hexdigest()
    siblings = (
        REPO_ROOT.parent / "otto-git" / "tests" / "fixtures" / "profile-fixtures.json",
        REPO_ROOT.parent / "otto-code-review" / "tests" / "fixtures" / "profile-fixtures.json",
    )
    for sib in siblings:
        if sib.is_file():
            sib_digest = hashlib.sha256(sib.read_bytes()).hexdigest()
            if sib_digest != digest:
                errors.append(
                    f"fixture hash mismatch with {sib}: expected {digest[:12]}, got {sib_digest[:12]}"
                )
        else:
            warnings.append(f"sibling fixture copy absent (standalone skip): {sib.parent.parent.parent.name}")


def run_unittest(errors: list[str]) -> None:
    tests_dir = REPO_ROOT / "tests"
    if not tests_dir.is_dir():
        return
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(tests_dir), "-p", "test_*.py", "-v"],
        cwd=str(REPO_ROOT),
        check=False,
    )
    if proc.returncode != 0:
        errors.append("collection unit tests failed")


def run_validator(validator_path: Path, errors: list[str]) -> None:
    for name in EXPECTED_SKILLS:
        skill_dir = SKILLS_ROOT / name
        cmd = [sys.executable, str(validator_path), str(skill_dir), "--weak-model"]
        if name in UNIVERSAL_SKILLS:
            cmd.append("--universal")
        print(f"==> validate_skill: {name}")
        proc = subprocess.run(cmd, cwd=str(REPO_ROOT), check=False)
        if proc.returncode != 0:
            errors.append(f"validate_skill failed for {name}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Verify otto-dev-skills structure, links, fixtures, and hygiene.")
    parser.add_argument("--validator", help="Optional path to external validate_skill.py")
    parser.add_argument("--skip-tests", action="store_true", help="Skip spawning unittest discovery")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    errors: list[str] = []
    warnings: list[str] = []

    verify_skills(errors)
    verify_markdown_hygiene_and_links(errors)
    scan_forbidden_leaks(errors)
    verify_scripts_and_fixtures(errors, warnings)
    if args.skip_tests:
        warnings.append("collection unit tests skipped (--skip-tests)")
    else:
        run_unittest(errors)
    if args.validator:
        run_validator(Path(args.validator).expanduser().resolve(), errors)
    else:
        warnings.append("skill validator skipped (pass --validator <path> to enable)")

    for warn in warnings:
        print(f"[SKIP/INFO] {warn}")
    if errors:
        for err in errors:
            sys.stderr.write(f"[FAIL] {err}\n")
        return 1
    ran = ["skills", "links/anchors", "leak-scan", "scripts/fixtures"]
    if not args.skip_tests:
        ran.append("collection-tests")
    if args.validator:
        ran.append("validate_skill")
    print(f"CHECKS PASSED ({', '.join(ran)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
