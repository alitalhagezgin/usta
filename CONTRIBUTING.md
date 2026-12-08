# Contributing to usta

Thanks for helping. usta is an agent skill for Claude Code and OpenAI Codex:
most of it is Markdown that tells the agent how to teach, plus two small Python
scripts. Good contributions
are often a better concept card or a sharper stack guide, not code.

## Ground rules

- **usta is read-only.** Nothing may make it write outside `.learn/` (and
  `.gitignore`, with the user's permission). Changes that weaken this are not
  accepted.
- **Secrets stay closed.** usta never opens `.env` files (including
  `.env.example`) and never prints secret values.
- **No private code or data.** Examples, tests and screenshots come only from
  the fixtures in `tests/fixtures/`. Use fake values for anything secret-like.
- **English everywhere**, except `README.tr.md`, `docs/tr/`, `examples/tr/` and
  `skills/usta/references/i18n/tr-terms.md`. A test enforces this.
- **Size budgets:** `SKILL.md` under 500 lines; each reference file about 300
  lines at most, with a `## Contents` section near the top.
- **Scripts:** Python 3.8+, standard library only.

## Setup and tests

```bash
git clone https://github.com/alitalhagezgin/usta.git
cd usta
python -m unittest discover -s tests -v
```

No dependencies are needed. CI runs the same command on Ubuntu and Windows
with Python 3.9 and 3.13.

To try the skill, copy it into a test project (see the README's Quick start)
and run `/usta` in Claude Code. The fixtures make good test projects:

```bash
cp -r tests/fixtures/nextjs-app /tmp/try-usta
cd /tmp/try-usta && git init -q && git add -A && git commit -qm initial
mkdir -p .claude/skills && cp -r /path/to/usta/skills/usta .claude/skills/
```

To try it in Codex, copy it to `.agents/skills/` instead, start a new Codex
session and run `$usta`. Changes to `SKILL.md` should keep working in both
agents: write tool-neutral instructions, or add the difference to section 0.

## Repository layout

| Path | What it is |
|---|---|
| `skills/usta/SKILL.md` | Entry point: modes, pipeline, rules, which reference to load when |
| `skills/usta/references/` | Loaded on demand: pedagogy, analysis, live mode, catalog, concepts, stacks, i18n |
| `skills/usta/templates/` | Skeletons for lessons, the project map, the curriculum and progress |
| `skills/usta/scripts/` | `scan_project.py`, `import_graph.py` |
| `tests/` | `unittest` suite and fixtures |
| `docs/` | Design document (EN and TR) |
| `examples/` | Real output from the `nextjs-app` fixture (EN and TR) |

## Adding a stack guide

1. **Detection.** In `skills/usta/scripts/scan_project.py`, make sure the stack
   is detected (see `detect_stacks` and the `_detect_*` helpers) and add it to
   `STACK_REFERENCES`, mapping the stack name to your guide's file name.
2. **Guide.** Create `skills/usta/references/stacks/<name>.md` with these
   sections (a test checks them):
   1. Folder structure: a table of paths with 🔒 (required by the framework or
      a strong convention) or 🤷 (a habit). Say which is which.
   2. Request lifecycle: an ASCII flow from the incoming request to the
      response, plus 2-3 teaching points.
   3. Stack-specific sections as needed (for example "Beans and proxies").
   4. Common problems in generated projects: a table of problem, where to look,
      and label with severity.
   5. Official documentation: root links only, official sources only.
3. **Tests.** Add a case to `test_stack_matrix` in `tests/test_scan_project.py`.
   The knowledge-layer tests pick the guide up from `STACK_REFERENCES`.
4. **Try it** on a small project of that stack and check every `path:line`.

## Adding or improving a concept card

Concept files live in `skills/usta/references/concepts/`. Each card is a
numbered `## N. Title` section with these fields (a test checks them):

```markdown
## 4. Global stores (Zustand, Redux Toolkit, Jotai)

- **What:** one or two sentences, no jargon left unexplained.
- **Signals:** files, folders and code patterns to Grep or Glob for.
- **Common mistakes:** concrete ones, with severity when they are ⚠️.
- **Alternatives:** what else solves the same problem.
- **Related:** decision IDs from decisions-catalog.md (e.g. D14).
```

Add the card to the file's `## Contents` list. Signals matter most: they are
how usta finds the concept in a user's project.

## Adding a decision to the catalog

Entries in `skills/usta/references/decisions-catalog.md` use sequential IDs
(`D31`, `D32`, …; a test checks the order) and five fields: **Options**,
**Choose**, **Common default**, **Typical ⚠️**, **Find it**. Keep each entry to
about six lines. The catalog is a checklist for `why` mode, not an essay.

## Adding an output language

1. Create `skills/usta/references/i18n/<code>-terms.md`, modelled on
   `tr-terms.md`: core rules, heading and label map, status words, a glossary
   of 60+ terms, concept synonyms, and natural-writing examples.
2. Add the language to the onboarding question in `references/pedagogy.md`
   (section 8) and to the output-language rules (section 7).
3. Allow the new file in the language test (`tests/test_skill_files.py`).

## Commits and pull requests

- [Conventional Commits](https://www.conventionalcommits.org/) in English:
  `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`.
- One topic per pull request. Fill in the template's checklist.
- Behaviour changes: say which fixture and mode you tried, and paste a short
  excerpt of the output.
