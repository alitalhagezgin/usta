**English** | [Türkçe](tr/DESIGN.md)

# usta: design

This document describes how usta works and why it is built this way. The
skill itself lives in [`skills/usta/`](../skills/usta/); its entry point is
[`SKILL.md`](../skills/usta/SKILL.md).

## Contents

1. Goal and audience
2. Principles
3. Architecture
4. Pipeline
5. Modes
6. The lesson
7. Decision labels
8. Levels
9. Live mode
10. Files usta writes
11. Safety
12. Decisions and their reasons
13. Out of scope for v1

---

## 1. Goal and audience

usta turns a vibe-coded project into a personal textbook for its owner. It
scans the project, builds a curriculum for the user's level, and teaches each
lesson from the user's own code, with clickable file and line references.

The order is big to small: folder structure and architecture first, then the
code systems inside them, then the reasons behind decisions, their alternatives
and what would change if another structure had been chosen. **The goal is
understanding, not writing code.**

The design centre is the user who can read some code but wants to go deeper
(intermediate). Beginners and advanced users get the same lesson template with
a different depth.

Three things make usta different, and the design protects them:

1. **"What if" analysis.** For each important decision: if the alternative had
   been chosen, what concretely changes **in this project** (files, lines,
   behaviour, cost).
2. **Honest decision labels.** ✅ 🔒 🤷 ⚠️, including the distinction "this is a
   common default, not a deliberate choice".
3. **Architecture-first, persistent curriculum and real bilingual output.** A
   project map, traces, progress tracking, and natural English and Turkish.

## 2. Principles

1. **Grounded in code.** Every claim comes with a `path:line` reference that was
   read in the session. What cannot be referenced is not taught.
2. **Big to small.** Architecture → modules → code patterns → decisions.
3. **What, why, and what if.** Counter-scenarios are mandatory.
4. **Honest labels.** Every important structure gets one of the four labels.
5. **Read-only.** The user's source code is never touched. usta writes only to
   `.learn/` and, with permission, `.gitignore`.
6. **Active learning.** Each lesson ends with a check question or a small,
   reversible task that the user does, not usta.
7. **No invention.** An undocumented reason is presented as a "likely reason".
   External links point only to official documentation, and to the root domain
   when a deep link is uncertain.

## 3. Architecture

```
skills/usta/
├── SKILL.md                 modes, pipeline, rules, when to load which reference
├── agents/openai.yaml       Codex display metadata (name, short description, default prompt)
├── references/              loaded on demand (progressive disclosure)
│   ├── pedagogy.md          lesson rules, levels, tone, labels, check questions, onboarding
│   ├── analysis-playbook.md discovery, manual scan, architecture signals, git history
│   ├── live-mode.md         /usta diff in detail
│   ├── decisions-catalog.md 30 common decisions with alternatives
│   ├── concepts/            6 files of concept cards
│   ├── stacks/              react-nextjs, node-express, spring-boot
│   └── i18n/tr-terms.md     Turkish output rules and glossary
├── scripts/
│   ├── scan_project.py      project summary as JSON
│   └── import_graph.py      file-to-file import graph as JSON
└── templates/               lesson, project map, curriculum, progress
```

`SKILL.md` stays under 500 lines and holds only what every run needs. Details
live in `references/`, each file about 300 lines at most with a table of
contents, and are read only when a mode needs them. Only the stack guide that
matches the scan is loaded.

The scripts use the Python standard library only (3.8+). If Python is missing
or a script fails, usta scans the project with Glob, Grep and Read instead and
adds one short line saying so.

**Agent compatibility.** The folder follows the open Agent Skills format and runs
in Claude Code and OpenAI Codex. Codex reads only `name` and `description` from
the frontmatter and ignores the rest. `SKILL.md` section 0 bridges the
differences: the command prefix (`/usta` or `$usta`), tool names, an
ask-the-user tool that may be missing, and arguments or the skill folder path
that Codex does not substitute. Codex applies a skill to one message at a time,
so a message that waits for an answer ends with "Reply with `$usta <your
answer>`", and an answer to usta's own question is parsed before any mode.

## 4. Pipeline

```
[A] Discovery ──▶ [B] Curriculum ──▶ [C] Lesson ──▶ [D] Reinforcement ──▶ [E] Progress
      └──▶ .learn/project-map.md (cache)                     .learn/progress.md
```

- **A. Discovery.** `scan_project.py` (stack, entry points, tree, notable and
  config files, test folders, size) and, for architecture lessons and traces,
  `import_graph.py` (internal edges, external packages, hub files). Then the
  README, config files and `git log`, where commit messages often hold the real
  reasons. The result is cached in `.learn/project-map.md` with the HEAD commit
  and refreshed only for what changed.
- **B. Curriculum.** 6-10 lessons from a default skeleton (overview, structure,
  request journey, data layer, state, auth, config and deploy, risks), keeping
  only topics the project actually has and adding project-specific lessons.
- **C. Lesson.** One idea per lesson, written from the template (section 6).
- **D. Reinforcement.** A check question; the answer is evaluated with a hint
  ladder (hint first, then the answer from the code).
- **E. Progress.** Level, curriculum state, concept notebook, answer history,
  streak counters and the commit of the last lesson.

## 5. Modes

| Command | What it does |
|---|---|
| `/usta` | First run: onboarding, `.gitignore` consent, curriculum, lesson 01. Later: the next lesson. |
| `/usta <path>` | Explains a folder or file: its role, who imports it, what it imports. |
| `/usta <concept>` | Explains a concept through this project's code, or says plainly that the project does not use it and where it would fit. |
| `/usta trace <feature>` | Follows one feature end to end: trigger → client → network → server → guards → validation → logic → data → response → UI. |
| `/usta why <decision>` | Analyses one decision: evidence, label, alternatives with their cost here, a verdict. |
| `/usta diff [last <n> \| since-lesson]` | Explains recent changes (section 9). |
| `/usta progress` | Shows progress; read-only. |
| `/usta level <level>` | Changes the level (`beginner`, `intermediate`, `advanced`, or Turkish aliases). |

Free text is mapped to the closest mode ("how does login work" → trace,
"why Prisma" → why). Lessons outside the curriculum are numbered from 50.

## 6. The lesson

| Section | Content |
|---|---|
| What is it? | 2-3 sentences: what the thing is and its job in this project |
| Where is it in your project? | 2-6 verified `path:line` links, largest unit first |
| How does it work? | One verbatim excerpt (about 20 lines at most), explained by line number |
| Why is it like this? | At least one labelled decision, with evidence or "likely reason" |
| What if it were different? | At least two alternatives; each names the files and behaviour that would change here |
| Core concept | Beginners: an analogy and the one prerequisite idea |
| Check yourself | One question or mini task, answerable from the code |
| Go deeper | 1-3 official documentation links |

A lesson is shown in chat and saved to `.learn/lessons/NN-slug.md`, with links
relative to that folder so they open in the editor.

## 7. Decision labels

| Label | Meaning |
|---|---|
| ✅ Best practice | The established, right choice in this context |
| 🔒 Framework rule | Not a choice: the framework requires it (or a universal convention) |
| 🤷 Arbitrary / AI default | Works, but equally valid alternatives exist; no sign of a deliberate choice |
| ⚠️ Problematic | Security hole, correctness bug, does not scale, or a known anti-pattern |

The label is chosen in a fixed order, stopping at the first yes: ⚠️ → 🔒 → ✅ →
🤷. Every ⚠️ carries a one-sentence impact and a severity (high, medium, low).
Evidence changes the wording ("the README says…"), not the label. usta never
claims that code was written by AI; it says "a common default in generated code
and tutorials".

## 8. Levels

| Section | Beginner | Intermediate (main target) | Advanced |
|---|---|---|---|
| What is it? | Plain words and an analogy | Technical terms, each defined briefly | Short |
| Core concept | Yes | On request | No |
| Code excerpt | Line by line | Key lines | Link plus the one critical line |
| Why? | Consequence for the user | Reasoning plus label | Trade-offs and scale |
| Alternatives | 1-2, simple | 2-3 | 3+, with migration difficulty |
| Check yourself | Multiple choice | Find it in the code | Design or refactor reasoning |

After three correct answers in a row usta offers to go one level up; after two
answers that needed help it offers to go down. It never changes the level
without a yes.

## 9. Live mode

`/usta diff` answers "what just happened?" after a coding session.

| Usage | Scope |
|---|---|
| `/usta diff` | Uncommitted work: staged, unstaged and untracked |
| `/usta diff last <n>` | The last n commits |
| `/usta diff since-lesson` | Everything since the last lesson, committed or not |

The output has six parts: change summary by layer, new concepts, architecture
impact, decisions with labels, things that need attention, and a learning
suggestion with one check question. Above about 500 changed lines usta shows
the summary first and asks where to focus. The explanation is saved to
`.learn/diffs/YYYY-MM-DD-slug.md`.

Every git command passes pathspec exclusions for env files, keys, credentials,
lock files and `.learn/`, so a tracked `.env` can never appear in a diff. A
changed env file is reported by name only.

## 10. Files usta writes

```
.learn/
├── project-map.md     stack, layers, entry points, notable files, commit
├── curriculum.md      the lesson plan and its status
├── progress.md        profile and state (YAML frontmatter) plus a readable body
├── lessons/           01-overview.md … ; 50+ for lessons outside the curriculum
└── diffs/             2026-12-08-auth-middleware.md …
```

Before the first write, usta asks once whether it may add `.learn/` to
`.gitignore`. If writes are denied, it keeps teaching in chat only.

## 11. Safety

- **Read-only.** Writes go only to `.learn/` and, with permission, to
  `.gitignore`. Claude Code cannot restrict writes by path, so this rule lives
  in the skill's instructions and is checked in every test run.
- **Secrets closed.** Env files (including `.env.example`) are never opened;
  only their names are reported. Hardcoded secrets in code are shown as
  `"<redacted>"`. The scanner refuses to read secret files.
- **Pre-approved tools are narrow.** `allowed-tools` lists only read-only git
  commands and the Python interpreter, not `git *`. Commands are issued one at
  a time so these rules match and the user is not asked again and again.
  Codex ignores `allowed-tools`; there the user's sandbox and approval settings
  apply.
- **Local only.** usta sends nothing anywhere; lessons stay in the project.

## 12. Decisions and their reasons

| Decision | Reason |
|---|---|
| A skill, not a plugin, for v1 | One folder to copy; the layout (`skills/usta/`) matches what a plugin expects later |
| Output in chat **and** in `.learn/` | Chat for the moment, files for reviewing later and for progress |
| `.gitignore` consent before the first write | Lessons quote code and notes; they stay local unless the user decides otherwise |
| Skill files in English, output in English or Turkish | One source of truth; the glossary keeps Turkish natural instead of translated |
| Language asked first, alone | The answer decides the language of every later question (from user testing) |
| Onboarding through an ask-the-user tool when available | Answers arrive in the same turn, while the skill's tool permissions still apply |
| Python stdlib scripts with a manual fallback | No install step; works on machines without Python, at some cost in speed |
| Narrow `allowed-tools` (read-only git only) | Pre-approval should never cover commands that change a repository |
| Live mode triggered by hand | A skill cannot install hooks; `/usta diff` is explicit and predictable |
| Lessons outside the curriculum numbered 50+ | Ad-hoc lessons never collide with curriculum numbers |
| Scanner skips `.claude/`, `.agents/` and `.codex/` | A per-project install of usta must not be taught as project code |
| One skill folder for Claude Code and Codex | Both read the Agent Skills format; a short bridge section beats two copies that drift apart |
| Labels decided in a fixed order | Problems are never hidden behind a "framework rule" or "best practice" label |

## 13. Out of scope for v1

- Plugin packaging, hooks and automatic triggering
- A quiz mode and spaced repetition (progress keeps the answer history only)
- Deep content for Python stacks (Django, FastAPI and Flask are detected only)
- Diagram generation; traces use ASCII summaries
- Any edit to the user's code
