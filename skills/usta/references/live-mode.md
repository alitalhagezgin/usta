# Live mode (`/usta diff`)

Answers "what just happened?" after a vibe-coding session: which files changed,
which concepts came in, what it does to the architecture, which decisions were
made, and what deserves attention.

## Contents

1. Scopes and git commands
2. Safety: what never enters a diff
3. Size check and focus
4. Analysis steps
5. Output structure
6. Saving and progress
7. Edge cases

---

## 1. Scopes and git commands

| Usage | Scope | Base |
|---|---|---|
| `/usta diff` | Uncommitted work: unstaged, staged and untracked | `HEAD` |
| `/usta diff last <n>` | The last n commits (n = 1-50) | `HEAD~<n>` |
| `/usta diff since-lesson` | Everything since the last lesson, committed or not | `last_lesson_commit` in `.learn/progress.md` |

In every command below, `<EXCLUDES>` stands for the pathspec list in section 2.

**Uncommitted** (`/usta diff`):

```bash
git status --porcelain -- . <EXCLUDES>
git diff --stat HEAD -- . <EXCLUDES>          # staged + unstaged together
git diff HEAD -- . <EXCLUDES>
git ls-files --others --exclude-standard -- . <EXCLUDES>   # new files: Read them whole
```

**Last n commits:**

```bash
git log --format="%h %ad %s" --date=short -n <n>
git diff --stat HEAD~<n> HEAD -- . <EXCLUDES>
git diff HEAD~<n> HEAD -- . <EXCLUDES>
```

If the repository has n commits or fewer, `HEAD~<n>` does not exist: use the
empty tree as the base, `4b825dc642cb6eb9a060e54bf8d69288fbee4904`.

**Since the last lesson:**

```bash
git rev-parse --verify --quiet <last_lesson_commit>^{commit}   # must succeed
git log --format="%h %ad %s" --date=short <last_lesson_commit>..HEAD
git diff --stat <last_lesson_commit> -- . <EXCLUDES>   # commits + working tree
git diff <last_lesson_commit> -- . <EXCLUDES>
git ls-files --others --exclude-standard -- . <EXCLUDES>
```

No progress file, `last_lesson_commit: none`, or a hash that no longer exists
(rebased away) → say so in one line and offer `/usta diff` or `/usta diff last 1`.

**Not a git repository:** there is nothing to diff. Ask the user which files
they changed (or want explained), then explain those files with the same output
structure, treating them as new.

## 2. Safety: what never enters a diff

A tracked `.env` would print its values in a plain `git diff`. Always pass these
exclusions (quote each one):

```
":(exclude,glob)**/.env*"   ":(exclude,glob)**/*.env"   ":(exclude,glob)**/*.pem"
":(exclude,glob)**/*.key"   ":(exclude,glob)**/id_rsa*" ":(exclude,glob)**/credentials*.json"
":(exclude).learn"          ":(exclude).claude"         ":(exclude).agents"
":(exclude).codex"
":(exclude,glob)**/package-lock.json" ":(exclude,glob)**/yarn.lock"
":(exclude,glob)**/pnpm-lock.yaml"    ":(exclude,glob)**/poetry.lock"
```

Then run `git status --porcelain` once *without* exclusions to see the names of
changed env or secret files. Mention them by name only ("`.env` changed; I don't
open env files"). A tracked env file is itself worth a ⚠️.

Also skip generated or bundled output that slipped past `.gitignore`: `dist/`,
`build/`, `.next/`, `out/`, `*.min.js`, `*.map`, generated clients. List them
by name in the summary, without explaining their content.

## 3. Size check and focus

From `--stat`, count changed lines (insertions + deletions) after exclusions.

- **Up to ~500 lines:** explain everything.
- **More than ~500 lines:** first send only section 1 of the output (change
  summary, grouped by layer, with +/- counts) and ask which part to focus on,
  offering 2-4 groups ("the new auth middleware", "the dashboard UI", …).
  Stop and wait. Then explain the chosen part in full.
- A single huge new file: summarise its outline with line ranges, then explain
  the most important part.

## 4. Analysis steps

1. **Read the change.** Diff hunks for modified files; whole content for new
   files; for deleted files, what they did (from the diff) and who used them.
2. **Place each file in a layer** (analysis-playbook.md 4) and note which files
   import the new code (Grep the new export names).
3. **New concepts.** New dependencies in manifest diffs, new framework features
   (`middleware.ts`, `"use server"`, `@Transactional`, a migration), new
   patterns (debounce, optimistic update, retry). Check the concept notebook in
   progress: mark concepts the user has not met yet.
4. **Architecture impact.** A new layer or cross-cutting piece? A new external
   dependency or service? A changed boundary (e.g. client code reaching the DB)?
   A shift in pattern (logic moving from routes into a service)? "None" is a
   valid answer: say so.
5. **Decisions.** Implicit decisions in the change, each labelled per
   pedagogy.md 4, with evidence (commit message, comment) or "likely reason".
6. **Attention.** Check every change against this list; anything found is ⚠️ with
   impact and severity:

   | Area | Look for |
   |---|---|
   | Security | Missing auth or ownership checks, string-built SQL, secrets in code or client, disabled validation, permissive CORS, `dangerouslySetInnerHTML`/`innerHTML` with user data, auth checks that trust unverified input |
   | Correctness | Unhandled promise or error paths, race conditions, removed checks, changed behaviour other code relies on |
   | Performance | Queries in loops (N+1), missing pagination, work moved onto every request, large client bundles |
   | Maintainability | Duplicated logic, dead code left behind, a second way of doing something the project already does |

7. **Learning suggestion.** Match the change to a curriculum lesson ("This is
   the topic of lesson 06, auth; it's next for you") or propose an ad-hoc lesson
   with its command (`/usta trace <feature>`, `/usta why <decision>`).

## 5. Output structure

Chat and file use the same sections, in this order. References point to the
**new** version of a file (`path:line` in the working tree or at HEAD). For
removed code write `(removed; was path:line at <base hash>)`.

1. **Change summary**: one sentence on what the change does, then a table
   `File | Layer | Change (+/-) | What it does`.
2. **New concepts**: each with a one-line definition and its `path:line`. Mark
   concepts new to the user.
3. **Architecture impact**: before → after in one or two lines; an ASCII sketch
   when a request now takes a different path.
4. **Decisions**: table `Decision | Label | Reasoning | Evidence`.
5. **Attention**: every ⚠️ with impact and severity, or "Nothing that needs
   attention" (say what was checked).
6. **Learning suggestion**: the matching lesson or command, then one check
   question about the change, answerable from the code.

Depth follows the profile level (pedagogy.md 2): beginners get plain-language
definitions and fewer decisions; advanced users get trade-offs and scale effects.

## 6. Saving and progress

- Save to `.learn/diffs/YYYY-MM-DD-slug.md` (today's date; slug from the
  change, e.g. `auth-middleware`). Same name already there → add `-2`, `-3`.
- File frontmatter:

  ```yaml
  ---
  date: YYYY-MM-DD
  scope: uncommitted | last-<n> | since-lesson | files
  base: <hash or "empty tree" or "none">
  head: <hash or "working tree">
  files_changed: <n>
  lines_changed: <n>
  level: <level>
  language: <en | tr>
  ---
  ```

- Links in the file are relative to `.learn/diffs/` (`../../src/...#L12`).
- Progress: add a row to "Other sessions" (mode `diff`), add new concepts to
  the concept notebook as `needs review` until the user answers the check
  question correctly, and track the answer like any check question.
- `last_lesson_commit` does not change: it marks lessons, not diff sessions.

## 7. Edge cases

| Situation | What to do |
|---|---|
| No changes in scope | Say so; suggest `/usta diff last 1` or `since-lesson` |
| Only lock files or generated files changed | Name them, explain what regenerating them means, stop |
| Only formatting or renames | Say so (`git diff -M --stat` shows renames); explain the rename's intent if visible |
| Merge commits in `last <n>` | Use the first-parent diff (`git diff HEAD~<n> HEAD` already does); mention the merge |
| Binary files | Name them; do not explain contents |
| `.gitignore` differs only by the `.learn/` line usta added | usta's own change: leave it out of the summary table and the counts. Other `.gitignore` edits are explained as usual |
| `n` missing, zero, negative or over 50 | Use 1 for missing; otherwise ask for a number from 1 to 50 |
| The change undoes something a lesson taught | Point to that lesson file and explain what is different now |
