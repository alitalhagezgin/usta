"""Tests for skills/usta/scripts/scan_project.py."""

import json
import unittest

from support import CANARY, FIXTURES, TempProject, git, git_available, run_script

SCRIPT = "scan_project.py"


def scan(path, *extra):
    code, stdout, data = run_script(SCRIPT, path, *extra)
    return code, stdout, data


class FixtureDetectionTests(unittest.TestCase):
    def test_nextjs_fixture(self):
        with TempProject("nextjs-app") as project:
            code, _, data = scan(project.path)
        self.assertEqual(code, 0)
        stack = data["stacks"][0]
        self.assertEqual(stack["name"], "nextjs")
        self.assertEqual(stack["version"], "15.x")
        self.assertEqual(stack["reference"], "react-nextjs")
        self.assertEqual(stack["support"], "deep")
        self.assertIn("src/app/layout.tsx", data["entry_points"])
        self.assertIn("src/app/page.tsx", data["entry_points"])
        self.assertIn("prisma/schema.prisma", data["notable_files"])
        self.assertIn("src/lib/session.ts", data["notable_files"])
        self.assertIn("next.config.mjs", data["config_files"])
        self.assertIn("tsconfig.json", data["config_files"])
        self.assertIn("src/__tests__", data["test_dirs"])
        self.assertIn("zustand", data["libraries"])
        self.assertIn("@prisma/client", data["libraries"])
        self.assertEqual(data["languages"]["TypeScript"], 23)
        self.assertGreater(data["size"]["loc"], 0)

    def test_spring_boot_fixture(self):
        with TempProject("spring-boot-api") as project:
            code, _, data = scan(project.path)
        self.assertEqual(code, 0)
        stack = data["stacks"][0]
        self.assertEqual(stack["name"], "spring-boot")
        self.assertEqual(stack["version"], "3.x")
        self.assertEqual(stack["build"], "maven")
        self.assertEqual(
            data["entry_points"],
            ["src/main/java/com/example/library/LibraryApplication.java"])
        self.assertIn("src/main/resources/db/migration/", data["notable_files"])
        self.assertIn("src/main/resources/application.yml", data["config_files"])
        self.assertIn("src/test", data["test_dirs"])
        self.assertIn("spring-data-jpa", data["libraries"])
        self.assertIn("flyway", data["libraries"])

    def test_express_fixture(self):
        with TempProject("express-messy") as project:
            code, _, data = scan(project.path)
        self.assertEqual(code, 0)
        self.assertEqual(data["stacks"][0]["name"], "express")
        self.assertEqual(data["stacks"][0]["reference"], "node-express")
        self.assertEqual(data["entry_points"], ["server.js"])
        self.assertIn("jsonwebtoken", data["libraries"])
        self.assertIn("test", data["test_dirs"])


class SecretSafetyTests(unittest.TestCase):
    """The scanner must report .env files by name and never print their contents."""

    def _assert_no_leak(self, stdout, data):
        self.assertNotIn(CANARY, stdout)
        self.assertIn(".env", data["env_files"])
        self.assertIn(".env", data["notable_files"])

    def test_no_canary_without_git(self):
        for fixture in FIXTURES:
            with self.subTest(fixture=fixture), TempProject(fixture) as project:
                code, stdout, data = scan(project.path)
                self.assertEqual(code, 0)
                self.assertEqual(data["scanner"]["file_source"], "walk")
                self._assert_no_leak(stdout, data)

    @unittest.skipUnless(git_available(), "git is not installed")
    def test_no_canary_with_git(self):
        for fixture in FIXTURES:
            with self.subTest(fixture=fixture), TempProject(fixture, git_init=True) as project:
                code, stdout, data = scan(project.path)
                self.assertEqual(code, 0)
                self.assertEqual(data["scanner"]["file_source"], "git")
                self._assert_no_leak(stdout, data)

    def test_other_env_names_are_listed_not_read(self):
        with TempProject() as project:
            project.write("package.json", "{}")
            project.write(".env.local", f"TOKEN={CANARY}")
            project.write("config/production.env", f"TOKEN={CANARY}")
            project.write("certs/server.pem", CANARY)
            code, stdout, data = scan(project.path)
        self.assertEqual(code, 0)
        self.assertNotIn(CANARY, stdout)
        self.assertIn(".env.local", data["env_files"])
        self.assertIn("config/production.env", data["env_files"])


class ExclusionTests(unittest.TestCase):
    def test_default_excluded_dirs(self):
        with TempProject("express-messy") as project:
            project.write("node_modules/express/index.js", "module.exports = 1;")
            project.write("dist/bundle.js", "x")
            project.write(".learn/progress.md", "# progress")
            project.write("build/out.js", "x")
            code, _, data = scan(project.path)
        self.assertEqual(code, 0)
        for name in ("node_modules", "dist/", "build/", ".learn"):
            self.assertNotIn(name, data["tree"])

    def test_skill_installed_in_project_is_not_scanned(self):
        # Per-project install (Claude Code: .claude/skills, Codex: .agents/skills or
        # .codex/skills) must not count as project code.
        folders = (".claude", ".agents", ".codex")
        for use_git in (False, True) if git_available() else (False,):
            with self.subTest(git=use_git), TempProject("nextjs-app", git_init=use_git) as project:
                for folder in folders:
                    project.write(f"{folder}/skills/usta/scripts/scan_project.py", "import os\n")
                project.write(".claude/settings.json", "{}")
                if use_git:
                    git(project.path, "add", "-A")
                    git(project.path, "commit", "-qm", "track agent config")
                code, _, data = scan(project.path)
                self.assertEqual(code, 0)
                for folder in folders:
                    self.assertNotIn(folder, data["tree"])
                self.assertNotIn("Python", data["languages"])

    def test_gitignore_without_git(self):
        with TempProject() as project:
            project.write(".gitignore", "secret_stuff/\n*.log\n/only-root.txt\n")
            project.write("app.js", "")
            project.write("secret_stuff/a.js", "")
            project.write("debug.log", "")
            project.write("only-root.txt", "")
            project.write("nested/only-root.txt", "")
            code, _, data = scan(project.path)
        self.assertEqual(code, 0)
        tree = data["tree"]
        self.assertIn("app.js", tree)
        self.assertNotIn("secret_stuff", tree)
        self.assertNotIn("debug.log", tree)
        self.assertIn("nested/", tree)
        self.assertEqual(data["size"]["files"], 3)  # .gitignore, app.js, nested/only-root.txt

    @unittest.skipUnless(git_available(), "git is not installed")
    def test_gitignore_with_git(self):
        with TempProject("express-messy", git_init=True) as project:
            project.write("node_modules/x/index.js", "")
            project.write("notes.db", "")
            with open(project.path / ".gitignore", "a", encoding="utf-8") as handle:
                handle.write("*.db\n")
            code, _, data = scan(project.path)
        self.assertEqual(code, 0)
        self.assertNotIn("notes.db", data["tree"])
        self.assertNotIn("node_modules", data["tree"])


@unittest.skipUnless(git_available(), "git is not installed")
class GitInfoTests(unittest.TestCase):
    def test_clean_then_dirty(self):
        with TempProject("express-messy", git_init=True) as project:
            _, _, clean = scan(project.path)
            head = git(project.path, "rev-parse", "--short", "HEAD")
            project.write("server.js", "// changed\n")
            _, _, dirty = scan(project.path)
        self.assertTrue(clean["git"]["is_repo"])
        self.assertEqual(clean["git"]["head"], head)
        self.assertFalse(clean["git"]["dirty"])
        self.assertTrue(dirty["git"]["dirty"])

    def test_untracked_files_are_listed(self):
        with TempProject("express-messy", git_init=True) as project:
            project.write("routes/notes.js", "module.exports = {};\n")
            _, _, data = scan(project.path)
        self.assertIn("notes.js", data["tree"])

    def test_not_a_repo(self):
        with TempProject("express-messy") as project:
            _, _, data = scan(project.path)
        self.assertFalse(data["git"]["is_repo"])
        self.assertIsNone(data["git"]["head"])


class LimitTests(unittest.TestCase):
    def test_tree_line_limit(self):
        with TempProject("spring-boot-api") as project:
            code, _, data = scan(project.path, "--max-tree-lines", "10", "--max-depth", "20")
        self.assertEqual(code, 0)
        lines = data["tree"].splitlines()
        self.assertLessEqual(len(lines), 11)
        self.assertTrue(data["limits"]["tree_truncated"])
        self.assertIn("truncated", lines[-1])

    def test_depth_limit_summarizes_folders(self):
        with TempProject("spring-boot-api") as project:
            _, _, data = scan(project.path, "--max-depth", "2")
        self.assertTrue(data["limits"]["tree_depth_limited"])
        self.assertRegex(data["tree"], r"main/ \(\d+ files\)")

    def test_error_returns_json_and_exit_code_1(self):
        code, _, data = scan("this/path/does/not/exist")
        self.assertEqual(code, 1)
        self.assertIn("error", data)
        self.assertIn("partial", data)


class StackDetectionTests(unittest.TestCase):
    CASES = [
        ({"package.json": json.dumps({"dependencies": {"react": "^18.2.0"},
                                      "devDependencies": {"vite": "^5.0.0"}})},
         "react-vite", "18.x"),
        ({"package.json": json.dumps({"dependencies": {"react": "18.2.0",
                                                       "react-scripts": "5.0.1"}})},
         "react-cra", "18.x"),
        ({"package.json": json.dumps({"dependencies": {"@nestjs/core": "^10.3.0",
                                                       "@nestjs/platform-express": "^10.3.0"}})},
         "nestjs", "10.x"),
        ({"build.gradle.kts": 'plugins {\n  id("org.springframework.boot") version "3.2.1"\n}\n'},
         "spring-boot", "3.x"),
        ({"requirements.txt": "Django==4.2.7\npsycopg2-binary==2.9.9\n"}, "django", "4.x"),
        ({"pyproject.toml": '[project]\ndependencies = ["fastapi>=0.110", "uvicorn"]\n'},
         "fastapi", None),
        ({"requirements.txt": "flask==3.0.0\n"}, "flask", "3.x"),
    ]

    def test_stack_matrix(self):
        for files, expected_name, expected_version in self.CASES:
            with self.subTest(stack=expected_name), TempProject() as project:
                for rel, content in files.items():
                    project.write(rel, content)
                code, _, data = scan(project.path)
                self.assertEqual(code, 0)
                names = {s["name"]: s for s in data["stacks"]}
                self.assertIn(expected_name, names)
                if expected_version:
                    self.assertEqual(names[expected_name]["version"], expected_version)

    def test_detection_only_stacks_have_no_reference(self):
        with TempProject() as project:
            project.write("requirements.txt", "fastapi==0.110.0\n")
            _, _, data = scan(project.path)
        self.assertEqual(data["stacks"][0]["support"], "detection-only")
        self.assertIsNone(data["stacks"][0]["reference"])


if __name__ == "__main__":
    unittest.main()
