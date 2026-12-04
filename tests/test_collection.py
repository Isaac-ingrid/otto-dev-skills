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

    def test_leak_regex_catches_forward_and_backslash_and_slugger_handles_fences_dups(self) -> None:
        import tempfile

        self.assertTrue(vr._PROJECT_PATH_RE.search("D:/project/" + "otto/AGENTS.md"))
        self.assertTrue(vr._PROJECT_PATH_RE.search("D:\\project\\" + "otto\\AGENTS.md"))
        self.assertFalse(vr._PROJECT_PATH_RE.search("D:/agent/otto-skills"))

        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            sample = Path(tmp) / "doc.md"
            sample.write_text(
                "# Intro\n\n"
                "````markdown\n"
                "```sh\n"
                "# Fake Inside Fence\n"
                "```\n"
                "## Fake Still Inside\n"
                "````\n\n"
                "## Section\n\n"
                "## Section\n",
                encoding="utf-8",
            )
            slugs = vr.extract_heading_slugs(sample)
            self.assertIn("intro", slugs)
            self.assertIn("section", slugs)
            self.assertIn("section-1", slugs)
            self.assertNotIn("fake-inside-fence", slugs)
            self.assertNotIn("fake-still-inside", slugs)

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
