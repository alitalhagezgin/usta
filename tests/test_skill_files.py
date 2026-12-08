"""Structural checks on the skill files and the repository's language rules."""

import re
import subprocess
import sys
import unittest

from support import REPO_ROOT, SCRIPTS_DIR, git_available

SKILL_DIR = REPO_ROOT / "skills" / "usta"
SKILL_MD = SKILL_DIR / "SKILL.md"

MAX_SKILL_LINES = 500
MAX_REFERENCE_LINES = 320  # spec: "about 300"

READ_ONLY_GIT = {"status", "log", "diff", "show", "rev-parse", "ls-files", "check-ignore"}

# Files SKILL.md already points to but a later milestone delivers.
# Remove entries as the files land; the test then guards them.
PENDING_FILES = set()

# Turkish-specific letters, built from code points so this file stays ASCII.
TURKISH_CHARS = re.compile("[" + "".join(map(chr, (
    0xE7, 0x11F, 0x131, 0xF6, 0x15F, 0xFC, 0xC7, 0x11E, 0x130, 0xD6, 0x15E, 0xDC))) + "]")
TURKISH_ALLOWED_PATHS = ("README.tr.md", "docs/tr/", "examples/tr/",
                         "skills/usta/references/i18n/tr-terms.md")
# Single words allowed elsewhere: the language's own name and level aliases.
TURKISH_ALLOWED_WORDS = (
    "T" + chr(0xFC) + "rk" + chr(0xE7) + "e",
    "ba" + chr(0x15F) + "lang" + chr(0x131) + chr(0xE7),
)


def frontmatter(text):
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return {}
    fields = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields


class SkillMdTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = SKILL_MD.read_text(encoding="utf-8")
        cls.fields = frontmatter(cls.text)

    def test_line_budget(self):
        self.assertLess(len(self.text.splitlines()), MAX_SKILL_LINES)

    def test_frontmatter_fields(self):
        self.assertEqual(self.fields.get("name"), "usta")
        for key in ("description", "argument-hint", "allowed-tools"):
            self.assertTrue(self.fields.get(key), key)
        self.assertLessEqual(len(self.fields["description"]), 1536)
        self.assertIn("Not for writing", self.fields["description"])

    def test_git_permissions_are_read_only(self):
        tools = self.fields["allowed-tools"]
        self.assertNotIn("Bash(git *)", tools)
        for sub in re.findall(r"Bash\(git ([\w-]+)", tools):
            self.assertIn(sub, READ_ONLY_GIT)

    def test_referenced_files_exist(self):
        mentioned = set(re.findall(r"(?:references|templates|scripts)/[\w./-]+?\.(?:md|py)", self.text))
        self.assertTrue(mentioned)
        for rel in sorted(mentioned):
            if rel in PENDING_FILES:
                continue
            with self.subTest(file=rel):
                self.assertTrue((SKILL_DIR / rel).is_file(), rel)

    def test_pending_list_is_not_stale(self):
        for rel in PENDING_FILES:
            with self.subTest(file=rel):
                self.assertFalse((SKILL_DIR / rel).exists(),
                                 f"{rel} exists now: remove it from PENDING_FILES")


class ReferenceFileTests(unittest.TestCase):
    def test_reference_files_are_short_and_have_contents(self):
        files = sorted((SKILL_DIR / "references").rglob("*.md"))
        self.assertTrue(files)
        for path in files:
            with self.subTest(file=path.relative_to(SKILL_DIR).as_posix()):
                text = path.read_text(encoding="utf-8")
                self.assertLessEqual(len(text.splitlines()), MAX_REFERENCE_LINES)
                self.assertIn("## Contents", text)

    def test_templates_exist(self):
        for name in ("lesson.md", "project-map.md", "curriculum.md", "progress.md"):
            self.assertTrue((SKILL_DIR / "templates" / name).is_file(), name)


class LanguageRuleTests(unittest.TestCase):
    """Repo text is English except the Turkish doors (spec, section 10)."""

    def tracked_files(self):
        if git_available():
            proc = subprocess.run(["git", "ls-files", "-z", "--cached", "--others",
                                   "--exclude-standard"], cwd=str(REPO_ROOT),
                                  capture_output=True)
            if proc.returncode == 0:
                return [p for p in proc.stdout.decode("utf-8").split("\0") if p]
        return [p.relative_to(REPO_ROOT).as_posix() for p in REPO_ROOT.rglob("*")
                if p.is_file() and ".git" not in p.parts]

    def test_no_turkish_outside_allowed_paths(self):
        offenders = []
        for rel in self.tracked_files():
            if rel.startswith(TURKISH_ALLOWED_PATHS):
                continue
            path = REPO_ROOT / rel
            if not path.is_file():
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for number, line in enumerate(text.splitlines(), 1):
                for word in TURKISH_ALLOWED_WORDS:
                    line = line.replace(word, "")
                if TURKISH_CHARS.search(line):
                    offenders.append(f"{rel}:{number}")
        self.assertEqual(offenders, [])


class KnowledgeLayerTests(unittest.TestCase):
    """M5 knowledge files: catalog, concept cards, stack guides, Turkish glossary."""

    REFS = SKILL_DIR / "references"

    def read(self, rel):
        return (self.REFS / rel).read_text(encoding="utf-8")

    def test_catalog_has_at_least_25_complete_entries(self):
        text = self.read("decisions-catalog.md")
        entries = re.split(r"^### ", text, flags=re.M)[1:]
        self.assertGreaterEqual(len(entries), 25)
        for entry in entries:
            with self.subTest(entry=entry.splitlines()[0]):
                for field in ("**Options:**", "**Choose:**", "**Common default:**",
                              "**Typical ⚠️:**", "**Find it:**"):
                    self.assertIn(field, entry)

    def test_catalog_ids_are_unique_and_sequential(self):
        ids = re.findall(r"^### D(\d\d) ", self.read("decisions-catalog.md"), flags=re.M)
        self.assertEqual([int(i) for i in ids], list(range(1, len(ids) + 1)))

    def test_stack_references_match_the_scanner(self):
        sys.path.insert(0, str(SCRIPTS_DIR))
        saved, sys.dont_write_bytecode = sys.dont_write_bytecode, True
        try:
            import scan_project
        finally:
            sys.path.pop(0)
            sys.dont_write_bytecode = saved
        for name in sorted(set(scan_project.STACK_REFERENCES.values())):
            with self.subTest(stack=name):
                text = self.read(f"stacks/{name}.md")
                for section in ("Folder structure", "Request lifecycle",
                                "Common problems", "Official documentation"):
                    self.assertIn(section, text)
                self.assertIn("https://", text)

    def test_concept_cards_have_all_fields(self):
        names = ("architecture-patterns", "data-layer", "state-management", "auth",
                 "api-design", "config-env-deploy")
        for name in names:
            text = self.read(f"concepts/{name}.md")
            cards = re.split(r"^## \d+\. ", text, flags=re.M)[1:]
            with self.subTest(file=name):
                self.assertGreaterEqual(len(cards), 5)
            for card in cards:
                with self.subTest(file=name, card=card.splitlines()[0]):
                    for field in ("**What:**", "**Signals:**", "**Common mistakes:**",
                                  "**Alternatives:**"):
                        self.assertIn(field, card)

    def test_turkish_glossary_has_at_least_60_terms(self):
        text = self.read("i18n/tr-terms.md")
        section = text.split("## 4. Glossary", 1)[1].split("\n## 5.", 1)[0]
        rows = [line for line in section.splitlines()
                if line.startswith("| ") and not line.startswith("| Term")]
        self.assertGreaterEqual(len(rows), 60)

    def test_turkish_heading_map_covers_lesson_sections(self):
        template = (SKILL_DIR / "templates" / "lesson.md").read_text(encoding="utf-8")
        headings = re.findall(r"^## (.+)$", template, flags=re.M)
        self.assertTrue(headings)
        terms = self.read("i18n/tr-terms.md")
        for heading in headings:
            with self.subTest(heading=heading):
                self.assertIn(f"| {heading} |", terms)


if __name__ == "__main__":
    unittest.main()
