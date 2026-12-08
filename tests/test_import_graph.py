"""Tests for skills/usta/scripts/import_graph.py."""

import shutil
import unittest

from support import CANARY, SCRIPTS_DIR, TempProject, git_available, run_script

SCRIPT = "import_graph.py"


def graph(path):
    code, stdout, data = run_script(SCRIPT, path)
    return code, stdout, data


def edge_set(data):
    return {tuple(edge) for edge in data["edges"]}


class NextjsGraphTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with TempProject("nextjs-app") as project:
            cls.code, cls.stdout, cls.data = graph(project.path)

    def test_exit_code(self):
        self.assertEqual(self.code, 0)

    def test_path_alias_resolves(self):
        self.assertIn(("src/app/tasks/page.tsx", "src/components/TaskList.tsx"),
                      edge_set(self.data))

    def test_relative_import_resolves(self):
        self.assertIn(("src/components/TaskList.tsx", "src/components/TaskItem.tsx"),
                      edge_set(self.data))

    def test_side_effect_import_resolves(self):
        self.assertIn(("src/app/layout.tsx", "src/app/globals.css"), edge_set(self.data))

    def test_external_packages_counted(self):
        external = self.data["external"]
        self.assertIn("next", external)
        self.assertIn("zustand", external)
        self.assertIn("@prisma/client", external)
        self.assertIn("node:crypto", external)
        self.assertNotIn("@/lib/db", external)

    def test_hubs(self):
        self.assertEqual(self.data["hubs"][0]["file"], "src/lib/session.ts")
        self.assertLessEqual(len(self.data["hubs"]), 10)

    def test_no_unresolved_imports(self):
        self.assertEqual(self.data["stats"]["unresolved_internal"], 0)


class SpringGraphTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with TempProject("spring-boot-api") as project:
            cls.code, _, cls.data = graph(project.path)

    def test_layered_edges(self):
        base = "src/main/java/com/example/library/"
        edges = edge_set(self.data)
        self.assertIn((base + "controller/BookController.java",
                       base + "service/BookService.java"), edges)
        self.assertIn((base + "service/BookService.java",
                       base + "repository/BookRepository.java"), edges)

    def test_same_package_reference_without_import(self):
        base = "src/main/java/com/example/library/"
        self.assertIn((base + "model/Loan.java", base + "model/Book.java"),
                      edge_set(self.data))

    def test_external_groups(self):
        self.assertIn("org.springframework", self.data["external"])
        self.assertIn("jakarta.persistence", self.data["external"])


class ExpressGraphTests(unittest.TestCase):
    def test_require_edges(self):
        with TempProject("express-messy") as project:
            code, _, data = graph(project.path)
        self.assertEqual(code, 0)
        edges = edge_set(data)
        self.assertIn(("server.js", "config.js"), edges)
        self.assertIn(("server.js", "routes/admin.js"), edges)
        self.assertIn("node:assert", data["external"])


class PythonGraphTests(unittest.TestCase):
    def test_absolute_and_relative_imports(self):
        with TempProject() as project:
            project.write("app/__init__.py", "")
            project.write("app/main.py",
                          "import os\nfrom fastapi import FastAPI\nfrom app.routes import users\n"
                          "from .db import session\n")
            project.write("app/db.py", "session = None\n")
            project.write("app/routes/__init__.py", "")
            project.write("app/routes/users.py",
                          "from ..db import session\nfrom . import helpers\n")
            project.write("app/routes/helpers.py", "")
            code, _, data = graph(project.path)
        self.assertEqual(code, 0)
        edges = edge_set(data)
        self.assertIn(("app/main.py", "app/routes/users.py"), edges)
        self.assertIn(("app/main.py", "app/db.py"), edges)
        self.assertIn(("app/routes/users.py", "app/db.py"), edges)
        self.assertIn(("app/routes/users.py", "app/routes/helpers.py"), edges)
        self.assertIn("fastapi", data["external"])
        self.assertIn("stdlib:os", data["external"])


class SafetyAndErrorTests(unittest.TestCase):
    def test_env_files_never_parsed(self):
        with TempProject() as project:
            project.write("index.js", "require('./config');\n")
            project.write("config.js", "module.exports = {};\n")
            project.write(".env.js", f"require('{CANARY}');\n")
            code, stdout, data = graph(project.path)
        self.assertEqual(code, 0)
        self.assertNotIn(CANARY, stdout)
        self.assertNotIn(".env.js", data["nodes"])

    def test_writes_no_bytecode_next_to_scripts(self):
        # The skill may live inside the user's project; it must not write there.
        cache = SCRIPTS_DIR / "__pycache__"
        if cache.exists():
            shutil.rmtree(cache)
        with TempProject("express-messy") as project:
            graph(project.path)
        self.assertFalse(cache.exists())

    def test_error_returns_json_and_exit_code_1(self):
        code, _, data = graph("this/path/does/not/exist")
        self.assertEqual(code, 1)
        self.assertIn("error", data)

    @unittest.skipUnless(git_available(), "git is not installed")
    def test_git_mode_matches_walk_mode(self):
        with TempProject("nextjs-app") as plain:
            _, _, walk_data = graph(plain.path)
        with TempProject("nextjs-app", git_init=True) as repo:
            _, _, git_data = graph(repo.path)
        self.assertEqual(walk_data["edges"], git_data["edges"])


if __name__ == "__main__":
    unittest.main()
