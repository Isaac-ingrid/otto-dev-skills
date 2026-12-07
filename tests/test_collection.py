from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VERIFY_SCRIPT = REPO_ROOT / "scripts" / "verify_repo.py"
SPEC = importlib.util.spec_from_file_location("otto_dev_verify_repo", VERIFY_SCRIPT)
assert SPEC and SPEC.loader
vr = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(vr)


class CollectionTests(unittest.TestCase):
    def test_expected_skills_frontmatter_and_references_exist(self) -> None:
        errors: list[str] = []
        vr.verify_skills(errors)
        self.assertEqual(errors, [])

        for name in vr.EXPECTED_SKILLS:
            skill_md = REPO_ROOT / "skills" / name / "SKILL.md"
            fm, body = vr.parse_frontmatter(skill_md)
            self.assertEqual(fm["name"], name)
            self.assertTrue(len(fm["description"]) >= 40)
            self.assertTrue(body.strip())

    def test_markdown_links_anchors_and_hygiene_pass(self) -> None:
        errors: list[str] = []
        vr.verify_markdown_hygiene_and_links(errors)
        vr.scan_forbidden_leaks(errors)
        self.assertEqual(errors, [])

    def test_leak_regex_slugger_and_html_link_checks_in_memory(self) -> None:
        # Synthetic developer-machine paths constructed dynamically (zero real local paths in source)
        self.assertTrue(vr._PRIVATE_ABS_PATH_RE.search("X:" + "/pro" + "ject/acme/AGENTS.md"))
        self.assertTrue(vr._PRIVATE_ABS_PATH_RE.search("X:" + "\\pro" + "ject\\acme\\AGENTS.md"))
        self.assertTrue(vr._PRIVATE_ABS_PATH_RE.search("/" + "Users/" + "alice/work/repo"))
        self.assertTrue(vr._PRIVATE_ABS_PATH_RE.search("/" + "home/" + "dev/repo"))
        self.assertFalse(vr._PRIVATE_ABS_PATH_RE.search("src/acme/AGENTS.md"))
        self.assertFalse(vr._PRIVATE_ABS_PATH_RE.search("C:\\secret\\**"))

        sample_md = (
            "# Intro\n\n"
            "````markdown\n"
            "```sh\n"
            "# Fake Inside Fence\n"
            "```\n"
            "## Fake Still Inside\n"
            "````\n\n"
            "## Section\n\n"
            "## Section\n"
        )
        slugs = vr.extract_heading_slugs_from_text(sample_md)
        self.assertIn("intro", slugs)
        self.assertIn("section", slugs)
        self.assertIn("section-1", slugs)
        self.assertNotIn("fake-inside-fence", slugs)
        self.assertNotIn("fake-still-inside", slugs)

        # In-memory verification of HTMLParser link extraction:
        # catches broken anchors, srcset, multiline <img>, unquoted src, mixed data-URL+local srcset,
        # ignores data-src, and accepts local ?query and percent-encoded paths
        bad_doc = (
            "# Valid Heading\n\n"
            '<a href="./README.md?plain=1">Valid Query</a>\n'
            '<a href="./README%2Emd">Valid Percent Encoded</a>\n'
            '<a href="#missing-anchor">Bad Anchor</a>\n'
            '<picture><source srcset="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw== 1x, ./assets/readme/missing-dark.svg 2x">'
            '<img\n  alt="multiline"\n  data-src="./assets/readme/ignored-data-src.svg"\n'
            "  src=./assets/readme/missing-unquoted.svg></picture>\n"
        )
        link_errors: list[str] = []
        vr.check_markdown_links_in_text(
            REPO_ROOT / "README.md",
            bad_doc,
            link_errors,
            {},
            label="synthetic.md",
        )
        self.assertEqual(len(link_errors), 3)
        self.assertTrue(any("missing anchor #missing-anchor" in e for e in link_errors))
        self.assertTrue(any("missing-dark.svg" in e for e in link_errors))
        self.assertTrue(any("missing-unquoted.svg" in e for e in link_errors))
        self.assertFalse(any("ignored-data-src.svg" in e for e in link_errors))
        self.assertFalse(any("R0lGOD" in e for e in link_errors))
        self.assertFalse(any("plain=1" in e or "%2E" in e for e in link_errors))

    def test_srcset_preserves_url_commas_and_checks_following_candidates(self) -> None:
        for srcset in (
            "./assets/readme/en/architecture-light.svg?v=1,2 1x, ./missing.svg 2x",
            "./assets/readme/en/architecture-light.svg?v=1,2, ./missing.svg 2x",
            "data:image/gif;base64,AAAA,\t./missing.svg 2x",
        ):
            with self.subTest(srcset=srcset):
                errors: list[str] = []
                vr.check_markdown_links_in_text(
                    REPO_ROOT / "README.md",
                    f'<source srcset="{srcset}">',
                    errors,
                    {},
                    label="synthetic.md",
                )
                self.assertEqual(errors, ["synthetic.md:1: broken link './missing.svg'"])

    def test_invalid_url_reports_location_and_continues_link_checks(self) -> None:
        for target in ("http://[broken", "//[broken", "./foo%00bar.md", "#bad%00anchor"):
            with self.subTest(target=target):
                text = (
                    "# Valid Heading\n"
                    f'<a href="{target}">Invalid URL</a>\n'
                    '<a href="#missing-after-invalid-url">Missing Anchor</a>\n'
                    '<a href="./README.md?plain=1">Valid Link</a>\n'
                )
                errors: list[str] = []
                vr.check_markdown_links_in_text(
                    REPO_ROOT / "README.md", text, errors, {}, label="synthetic.md"
                )
                self.assertEqual(len(errors), 2)
                self.assertTrue(errors[0].startswith("synthetic.md:2: invalid URL "))
                self.assertIn(repr(target), errors[0])
                self.assertEqual(
                    errors[1],
                    "synthetic.md:3: missing anchor #missing-after-invalid-url in README.md",
                )

    def test_rejects_unsupported_schemes_repo_escapes_and_reserved_paths(self) -> None:
        cases = [
            ("file:README.md", "unsupported URL scheme"),
            ("custom:README.md", "unsupported URL scheme"),
            ("foo:", "unsupported URL scheme"),
            ("/etc/passwd", "non-relative local link"),
            ("..\\README.md", "non-relative local link"),
            ("../../outside.md", "link escapes repository root"),
            ("NUL", "invalid local path"),
            ("con.md", "invalid local path"),
        ]
        for target, expected_phrase in cases:
            with self.subTest(target=target):
                errors: list[str] = []
                vr.check_markdown_links_in_text(
                    REPO_ROOT / "README.md",
                    f'<a href="{target}">Bad</a>',
                    errors,
                    {},
                    label="synthetic.md",
                )
                self.assertEqual(len(errors), 1, f"expected 1 error for {target!r}, got {errors}")
                self.assertIn(expected_phrase, errors[0])

        # Protocol-relative external URL remains allowed
        ext_errors: list[str] = []
        vr.check_markdown_links_in_text(
            REPO_ROOT / "README.md",
            '<img src="//cdn.example.com/logo.svg">',
            ext_errors,
            {},
            label="synthetic.md",
        )
        self.assertEqual(ext_errors, [])

    def test_dark_palette_covers_all_svg_theme_roles(self) -> None:
        palette_path = REPO_ROOT / "assets" / "readme" / "dark-palette.json"
        palette = json.loads(palette_path.read_text(encoding="utf-8"))
        declared_roles = set((palette.get("roles") or {}).keys())
        used_roles: set[str] = set()
        for svg in sorted((REPO_ROOT / "assets" / "readme").rglob("*-light.svg")):
            used_roles.update(re.findall(r'data-theme-role="([^"]+)"', svg.read_text(encoding="utf-8")))
        self.assertTrue(used_roles, "expected at least one data-theme-role in light SVGs")
        self.assertLessEqual(
            used_roles,
            declared_roles,
            f"dark-palette.json missing roles used in light SVGs: {sorted(used_roles - declared_roles)}",
        )

    def test_fixtures_schema_and_optional_sibling_hash_parity(self) -> None:
        errors: list[str] = []
        warnings: list[str] = []
        vr.verify_scripts_and_fixtures(errors, warnings)
        self.assertEqual(errors, [])

        fixtures = json.loads((REPO_ROOT / "spec" / "fixtures" / "profile-fixtures.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(fixtures["parse_cases"]), 5)
        self.assertGreaterEqual(len(fixtures["glob_cases"]), 10)
        self.assertGreaterEqual(len(fixtures["invalid_do_not_edit_cases"]), 10)
        self.assertGreaterEqual(len(fixtures["merge_cases"]), 2)

        master_sha = hashlib.sha256(
            (REPO_ROOT / "spec" / "fixtures" / "profile-fixtures.json").read_bytes()
        ).hexdigest()
        for sibling_name in ("otto-git", "otto-code-review"):
            copy_path = REPO_ROOT.parent / sibling_name / "tests" / "fixtures" / "profile-fixtures.json"
            if copy_path.is_file():
                self.assertEqual(hashlib.sha256(copy_path.read_bytes()).hexdigest(), master_sha)

    def test_eval_matrix_covers_required_quotas_and_thresholds(self) -> None:
        eval_text = (REPO_ROOT / "evals" / "trigger-and-handoff.md").read_text(encoding="utf-8")
        for prefix, expected_count in (
            ("ZH-", 8),
            ("EN-", 8),
            ("MIX-", 4),
            ("NEG-", 8),
            ("HANDOFF-", 2),
            ("BLIND-", 5),
        ):
            ids = set(re.findall(rf"`({prefix}\d+)`", eval_text))
            self.assertEqual(len(ids), expected_count, f"expected {expected_count} unique {prefix}* eval IDs, got {sorted(ids)}")
        self.assertIn("HANDOFF-01A", eval_text)
        self.assertIn("HANDOFF-01B", eval_text)
        self.assertIn("90%", eval_text)

    def test_verify_repo_main_passes_without_spawning_recursion(self) -> None:
        self.assertEqual(vr.main(["--skip-tests"]), 0)


if __name__ == "__main__":
    unittest.main()
