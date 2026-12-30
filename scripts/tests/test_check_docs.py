import importlib.util
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parents[1]))
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("check_docs", Path(__file__).parents[1] / "check_docs.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class DocumentationChecks(unittest.TestCase):
    def test_local_links_and_external_links(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            path = root / "README.md"
            path.write_text("[bad](missing.md) [web](https://example.com) [ok](target.md)\n```\n[x](placeholder)\n```\n")
            (root / "target.md").write_text("# Target\n")
            errors = module.link_errors(root, path)
            self.assertEqual(len(errors), 1)
            self.assertIn("missing.md", errors[0])

    def test_issue_index_and_archive_links_survive_moving_the_body(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            folder = root / "repairs"
            folder.mkdir()
            issues = folder / "issues.md"
            archive = folder / "issues.archive.md"
            index = "## 问题索引\n| ID | 问题 |\n|---|---|\n| [ISS-007](#iss-007) | A |\n"
            title = "### ISS-007\n"
            body = title + "![证据](images/screen.png)\n"
            current = index + "## 当前问题\n" + body
            issues.write_text(current)
            self.assertIn("images/screen.png", "\n".join(module.link_errors(root, issues)))
            (folder / "images").mkdir()
            (folder / "images/screen.png").touch()
            self.assertEqual(module.link_errors(root, issues), [])

            archive.write_text(body)
            archived = index + "## 已归档问题\n" + title + "[记录](issues.archive.md#iss-007)\n"
            issues.write_text(archived)
            self.assertIn(archive, module.active_files(root))
            self.assertEqual(module.link_errors(root, issues), [])
            self.assertEqual(module.link_errors(root, archive), [])

            for stale in ("## 已归档问题\n", current):
                issues.write_text(stale)
                self.assertIn("ISS-007", "\n".join(module.link_errors(root, issues)))
            archive.write_text("")
            self.assertEqual(module.link_errors(root, issues), [])

            issues.write_text(archived)
            for fence in ("```", "~~~"):
                with self.subTest(fence=fence):
                    archive.write_text(f"### ISS-008\n{fence}md\n### ISS-007\n{fence}\n")
                    self.assertIn(
                        "issues.archive.md#iss-007", "\n".join(module.link_errors(root, issues))
                    )
            issues.write_text(current + title)
            self.assertIn("#iss-007", "\n".join(module.link_errors(root, issues)))

    def test_issue_index_and_archive_redirect_keep_the_same_id(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            folder = root / "repairs"
            folder.mkdir()
            issues = folder / "issues.md"
            (folder / "issues.archive.md").write_text("### ISS-001\n### ISS-002\n")
            redirect = "[记录](./issues.archive.md#iss-001)"
            text = (
                "## 问题索引\n| ID | 问题 |\n|---|---|\n"
                "| [ISS-001](#iss-001) | A |\n| [ISS-002](#iss-002) | B |\n"
                "| [ISS-003](#iss-003) | C |\n"
                "## 当前问题\n### ISS-003\n[关联问题](#iss-001)\n[参考](issues.archive.md#iss-002)\n"
                f"## 已归档问题\n### ISS-001\n{redirect}\n"
                "### ISS-002\n[记录](issues.archive.md#iss-002)\n"
            )
            issues.write_text(text)
            self.assertEqual(module.link_errors(root, issues), [])
            issues.write_text(text.replace("[ISS-001]", "[`ISS-001`]"))
            self.assertEqual(module.link_errors(root, issues), [])
            for original, wrong in (
                ("[ISS-001](#iss-001)", "[ISS-001](#iss-002)"),
                ("[ISS-001](#iss-001)", "[ISS-001](./#iss-001)"),
                ("| [ISS-001](#iss-001)", "  | [ISS-001](#iss-002)"),
                ("[ISS-001](#iss-001)", "ISS-001"),
                ("| [ISS-001](#iss-001) | A |\n", ""),
                (redirect, "[记录](issues.archive.md#iss-002)"),
                (redirect, f"`{redirect}`"),
                (redirect, f"<!-- {redirect} -->"),
                (redirect, "!" + redirect),
                (redirect, ""),
            ):
                with self.subTest(original=original, wrong=wrong):
                    issues.write_text(text.replace(original, wrong))
                    self.assertIn("ISS-001", "\n".join(module.link_errors(root, issues)))

    def test_agents_length_gate(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "AGENTS.md").write_text("rule\n" * 61)
            self.assertTrue(any("exceeds 60" in e for e in module.validate(root)))


    def test_skill_guidance_is_included_and_validated(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            skill = root / ".agents/skills/demo/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("[bad](missing.md)\nRead `docs/frontend/README.md`.")
            self.assertIn(skill, module.active_files(root))
            self.assertTrue(module.link_errors(root, skill))
            self.assertTrue(any("stale execution" in e for e in module.hygiene_errors(root)))

    def test_duplicate_skill_and_legacy_worktree_are_rejected(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            for folder in (".agents/skills/demo", ".codex/skills/demo"):
                p = root / folder
                p.mkdir(parents=True)
                (p / "SKILL.md").write_text("# Demo")
            (root / "frontend-agent-template").mkdir()
            errors = module.hygiene_errors(root)
            self.assertTrue(any("duplicate skill" in e for e in errors))
            self.assertTrue(any("frontend-agent-template" in e for e in errors))

    def test_local_link_cannot_escape_repository(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            p = root / "README.md"
            p.write_text("[escape](../outside.md)")
            self.assertTrue(any("escapes" in e for e in module.link_errors(root, p)))

    def test_archived_change_cannot_remain_active(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "openspec/changes/archive/2026-09-17-bootstrap").mkdir(parents=True)
            active = root / "openspec/changes/bootstrap"
            active.mkdir()
            self.assertTrue(any("archived change still present" in e for e in module.hygiene_errors(root)))
            active.rmdir()
            self.assertFalse(module.hygiene_errors(root))


class MiniprogramDocumentationChecks(unittest.TestCase):
    def test_optional_app_requires_short_routing_and_root_owned_docs(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "miniprogram").mkdir()
            self.assertTrue(any("missing miniprogram/AGENTS.md" in e for e in module.validate(root)))
            entry = root / "miniprogram/AGENTS.md"
            entry.write_text("# Routing\n")
            self.assertIn(entry, module.active_files(root))
            (root / "miniprogram/docs").mkdir()
            self.assertTrue(any("miniprogram/docs" in e for e in module.hygiene_errors(root)))

    def test_app_readme_links_are_checked(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            app = root / "miniprogram"
            app.mkdir()
            readme = app / "README.md"
            readme.write_text("[missing](../docs/missing.md)\n")
            self.assertIn(readme, module.active_files(root))
            self.assertTrue(any("broken link" in e for e in module.validate(root)))
