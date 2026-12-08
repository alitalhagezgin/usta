# usta

**Learn the project you vibe-coded, from your own code.**

*Usta (Turkish): a master craftsman who teaches an apprentice.*

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/alitalhagezgin/usta/actions/workflows/ci.yml/badge.svg)](https://github.com/alitalhagezgin/usta/actions/workflows/ci.yml)

**English** | [Türkçe](README.tr.md)

usta is an agent skill for [Claude Code](https://code.claude.com/docs/en/overview)
and [OpenAI Codex](https://developers.openai.com/codex/skills). Type `/usta`
(in Codex: `$usta`) in your project and it builds a personal curriculum, then
teaches each lesson from your own files, with clickable file and line
references, honest labels on every design decision, and what would change in
*your* project if a decision had gone the other way.

<!--
DEMO IMAGE: replace this comment with a screenshot or GIF of a lesson, e.g.
![A usta lesson in Claude Code](docs/assets/demo.png)
How to capture: install usta in tests/fixtures/nextjs-app (see Quick start),
run `/usta trace delete task`, and capture the chat from the step list to the
"Why is it like this?" table. Save it as docs/assets/demo.png (or demo.gif).
-->

From [a real lesson](examples/en/lesson-trace-delete-task.md) on the
`nextjs-app` test fixture (`/usta trace delete task`):

```
[Delete button]                    TaskItem.tsx:22
   └─▶ removeTask(id)              useTaskStore.ts:53
         ├─ tasks.filter(...)      useTaskStore.ts:54   (UI updates now)
         └─▶ DELETE /api/tasks/:id (fetch, cookie)      useTaskStore.ts:55
               └─▶ DELETE handler  api/tasks/[id]/route.ts:30
                     ├─ getSessionUserId()  route.ts:31 → session.ts:32
                     └─▶ db.task.delete     route.ts:37   ⚠️ no owner check
                           └─▶ SQLite (Task)              → external
               ◀── 200 { ok: true }         route.ts:38   (ignored by the store)
```

| Decision | Label | Reasoning |
|---|---|---|
| Route at `api/tasks/[id]/route.ts`, function named `DELETE` | 🔒 Framework rule | The App Router maps the folder to the URL and the export name to the HTTP method; another name would never be called. |
| `delete` filters by `id` only | ⚠️ Problematic (**high**) | Any logged-in user who has another user's task id can delete that task. |

## Why

AI tools let you build a working app before you understand it. The code runs,
but the structure, the decisions behind it and the trade-offs stay a black box:
which folder does what, why there is a store, whether that auth check is enough.
Generic tutorials don't help much, because they teach *a* project, not yours.

usta reads your project and teaches it back to you, big picture first. The goal
is understanding, not more generated code: usta never edits your source.

## What makes usta different

1. **"What if" analysis, specific to your project.** For every important
   decision, usta shows what would concretely change in *this* project if the
   alternative had been chosen: which files, which lines, which behaviour, and
   what it would cost. Not "Redux needs more boilerplate", but "your
   `useTaskStore.ts` would split into a slice and a store file, and the three
   components that call it would switch to `useSelector`".
2. **Honest decision labels.** Every important structure gets one of ✅ best
   practice, 🔒 framework rule, 🤷 arbitrary / AI default, or ⚠️ problematic,
   with evidence from your README, comments or commits, or an explicit "likely
   reason". The 🤷 label says what tutorials rarely do: this works, but nothing
   shows it was a deliberate choice.
3. **Architecture-first, persistent and bilingual.** A project map, a curriculum
   that remembers where you stopped, end-to-end traces, progress tracking, and
   natural output in English or Turkish.

## Features

- **Project tour** with a 6-10 lesson curriculum built from what your project
  actually contains.
- **Lessons grounded in your code:** every claim has a verified `path:line`
  link; excerpts are verbatim and explained line by line.
- **Deep dives** into a folder or file, a concept, a feature trace, or a single
  decision.
- **Live mode:** `/usta diff` explains what just changed after a coding session,
  what it does to the architecture, and what deserves a second look.
- **Active learning:** each lesson ends with a question you answer from your own
  code, with hints before answers.
- **Three levels** (beginner, intermediate, advanced) from one template, with
  level suggestions based on your answers.
- **English and Turkish** output, chosen at the start and kept in your profile.
- **Read-only and local:** lessons are saved in `.learn/` in your project;
  nothing is sent anywhere.

## Quick start

**Requirements:** [Claude Code](https://code.claude.com/docs/en/overview) or
[OpenAI Codex](https://developers.openai.com/codex/skills). Optional: git (for
history and live mode) and Python 3.8+ (faster scanning; without it usta scans
with the agent's own file tools).

**1. Get usta**

```bash
git clone https://github.com/alitalhagezgin/usta.git
```

**2. Install it into your project** (create the `skills` folder first, so the
copy lands in `skills/usta/`). The commands below are for Claude Code; for
Codex, see [Using usta in Codex](#using-usta-in-codex).

macOS / Linux / Git Bash:

```bash
mkdir -p <your-project>/.claude/skills
cp -r usta/skills/usta <your-project>/.claude/skills/
test -f <your-project>/.claude/skills/usta/SKILL.md && echo "usta installed"
```

Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force "<your-project>\.claude\skills" | Out-Null
Copy-Item -Recurse "usta\skills\usta" "<your-project>\.claude\skills\"
Test-Path "<your-project>\.claude\skills\usta\SKILL.md"   # should print True
```

`<your-project>` is the folder you open Claude Code in (the project root), not
a subfolder. To use usta in every project instead, copy it to
`~/.claude/skills/usta/` (Windows: `%USERPROFILE%\.claude\skills\usta\`).

**3. Run it.** Start a new Claude Code session in your project and type
`/usta` in Claude Code (not in your shell). usta asks for your language first,
then your level, your goal, and whether it may add `.learn/` to `.gitignore`.

**Troubleshooting**

- *`/usta` is not recognised:* skills load when a session starts; open a new
  session. Check that the path above prints `True` / `usta installed`.
- *"Python not found, so I scanned the project manually":* usta works without
  Python. On Windows, `python3` often opens a Microsoft Store placeholder.
  Install Python from [python.org](https://www.python.org/downloads/) or with
  `winget install Python.Python.3.13`, or turn off the `python.exe` /
  `python3.exe` entries under *Settings → Apps → Advanced app settings → App
  execution aliases*.
- *Permission prompts:* usta pre-approves read-only git commands and Python,
  and writes only to `.learn/`. Claude Code may still ask before writing files;
  if you deny, usta keeps teaching in chat only.

### Using usta in Codex

usta follows the open [Agent Skills](https://agentskills.io) format, so the same
folder works in OpenAI Codex. Codex looks for skills in `.agents/skills/` (in
the project, from your working folder up to the repository root) and in
`~/.agents/skills/` (all projects).

macOS / Linux / Git Bash:

```bash
mkdir -p <your-project>/.agents/skills
cp -r usta/skills/usta <your-project>/.agents/skills/
test -f <your-project>/.agents/skills/usta/SKILL.md && echo "usta installed"
```

Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force "<your-project>\.agents\skills" | Out-Null
Copy-Item -Recurse "usta\skills\usta" "<your-project>\.agents\skills\"
Test-Path "<your-project>\.agents\skills\usta\SKILL.md"   # should print True
```

Start a new Codex session in your project and type `$usta`, or pick usta from
the `/skills` menu. Codex applies a skill to one message at a time, so when
usta asks you something, answer with `$usta <your answer>` (usta reminds you).

- *usta does not appear:* restart Codex; skills are discovered at start-up.
  Older Codex versions read `~/.codex/skills/` instead of `.agents/skills/`.
- *Permissions:* usta's pre-approved commands are a Claude Code feature. In
  Codex, your sandbox and approval settings decide; usta only needs to read
  files, run read-only git commands, and write to `.learn/`.

## Commands

| Command | What it does |
|---|---|
| `/usta` | First run: onboarding, curriculum, lesson 01. Later: the next lesson. |
| `/usta <path>` | Explains a folder or file: its role, who uses it, what it uses. Accepts `path:line`. |
| `/usta <concept>` | Explains a concept (e.g. `middleware`, `auth`) through your code, or says plainly that your project doesn't use it. |
| `/usta trace <feature>` | Follows one feature end to end, from the click to the database and back. |
| `/usta why <decision>` | Why the project does X: evidence, label, alternatives and their cost here. |
| `/usta diff` | Explains uncommitted changes. |
| `/usta diff last <n>` | Explains the last n commits. |
| `/usta diff since-lesson` | Explains everything since your last lesson. |
| `/usta progress` | Shows your curriculum, concept notebook and answers. |
| `/usta level <level>` | `beginner`, `intermediate` or `advanced` (Turkish: `başlangıç`, `orta`, `ileri`). |

In Codex, every command starts with `$usta` instead (`$usta trace login`).
Plain questions work too: "how does login work?" becomes a trace, "why Prisma?"
becomes a `why` lesson.

## How it works

```
[A] Discovery ──▶ [B] Curriculum ──▶ [C] Lesson ──▶ [D] Reinforcement ──▶ [E] Progress
      └──▶ .learn/project-map.md (cache)                     .learn/progress.md
```

**A. Discovery:** a scan of the stack, entry points, folder tree and import
graph, plus your README, config and git history. **B. Curriculum:** 6-10 lessons
from the topics your project really has. **C. Lesson:** one idea per lesson.
**D. Reinforcement:** a check question with hints. **E. Progress:** level,
lessons, concepts and answers, so the next session continues where you stopped.

**Anatomy of a lesson**

| Section | What you get |
|---|---|
| What is it? | The thing and its job in your project |
| Where is it in your project? | 2-6 verified `path:line` links, largest unit first |
| How does it work? | One real excerpt (about 20 lines at most), explained by line number |
| Why is it like this? | Labelled decisions with evidence or "likely reason" |
| What if it were different? | At least two alternatives and what would change in your files |
| Core concept | For beginners: an analogy and the one idea you need first |
| Check yourself | A question you answer from your own code |
| Go deeper | 1-3 official documentation links |

**Decision labels**

| Label | Meaning |
|---|---|
| ✅ Best practice | The established, right choice in this context |
| 🔒 Framework rule | Not a choice: the framework requires it |
| 🤷 Arbitrary / AI default | Works, but equally valid alternatives exist; no sign of a deliberate choice |
| ⚠️ Problematic | Security hole, bug, does not scale, or a known anti-pattern, with a severity |

More detail: [docs/DESIGN.md](docs/DESIGN.md). Full examples:
[examples/](examples/).

## Levels

| | Beginner | Intermediate | Advanced |
|---|---|---|---|
| Explanations | Plain words and analogies | Technical terms, briefly defined | Short and direct |
| Code | Line by line | Key lines | The one critical line |
| Alternatives | 1-2, simple | 2-3 | 3+, with migration difficulty |
| Check question | Multiple choice | Find it in the code | Design or refactor reasoning |

Three correct answers in a row and usta offers to go deeper; two hard ones and
it offers to slow down. It never changes your level without asking.

## Privacy & safety

- **Read-only.** usta never edits your source code. It writes only to `.learn/`
  and, if you say yes, adds `.learn/` to `.gitignore`.
- **Secrets stay closed.** `.env` files (including `.env.example`) are never
  opened; usta only mentions that they exist. Secrets found in code are shown
  as `"<redacted>"`. Diffs always exclude env, key and credential files.
- **Narrow permissions.** In Claude Code, only read-only git commands and
  Python are pre-approved.
- **Local only.** Lessons stay in your project. usta sends nothing anywhere
  beyond your normal Claude Code or Codex session.

## Supported stacks

| Support | Stacks |
|---|---|
| Deep (stack guide, lifecycle, typical problems) | Next.js (App and Pages Router), React (Vite, Create React App), Node.js / Express, Spring Boot (Maven, Gradle) |
| Detected, taught from general knowledge | NestJS, Fastify, Koa, Vue, Nuxt, SvelteKit, Angular, Django, FastAPI, Flask, Go, Rust |

Any project can be toured: architecture, decisions and traces work everywhere.
Deep support adds stack-specific rules, request lifecycles and common pitfalls.

## Roadmap

- Plugin packaging, with an optional hook that suggests `/usta diff` after a
  coding session
- Quiz mode and spaced repetition built on the answer history
- Deep stack guides for Django and FastAPI
- More output languages
- Optional diagrams (Mermaid) next to the ASCII traces

## Contributing

Contributions are welcome, especially new stack guides and concept cards. See
[CONTRIBUTING.md](CONTRIBUTING.md). Tests use only the Python standard library:
`python -m unittest discover -s tests`.

## License

[MIT](LICENSE) © 2026 Ali Talha Gezgin
