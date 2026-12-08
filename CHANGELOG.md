# Changelog

All notable changes to this project are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project uses [Semantic Versioning](https://semver.org/).

## [0.2.0] - 2026-12-08

### Added

- OpenAI Codex support. The same skill folder runs in Codex (install to
  `.agents/skills/usta/`, run `$usta`). `SKILL.md` section 0 maps the command
  prefix, tool names and the ask-the-user step, and falls back when arguments
  or the skill folder path are not substituted.
- `agents/openai.yaml` with Codex display metadata.

### Changed

- An answer to usta's own question (onboarding, `.gitignore`, a check question,
  a level suggestion) is parsed before any mode, so `$usta English` answers the
  language question instead of starting a concept lesson.
- The scanner and live mode also skip `.agents/` and `.codex/`, where Codex
  installs skills.
- README, design notes and contributing guide cover both agents.

## [0.1.0] - 2026-12-08

First public release.

### Added

- `/usta` project tour: onboarding (language first, then level, goal and
  `.gitignore` consent), project discovery, a personal curriculum of 6-10
  lessons, and lessons taught from the user's own code.
- Deep modes: `/usta <path>`, `/usta <concept>`, `/usta trace <feature>` and
  `/usta why <decision>`.
- Live mode: `/usta diff`, `/usta diff last <n>` and `/usta diff since-lesson`
  explain recent changes, with secret files excluded from every diff.
- `/usta progress` and `/usta level <level>`, with level suggestions after three
  correct answers in a row or two struggles.
- Lesson template with file and line references, decision labels
  (✅ best practice, 🔒 framework rule, 🤷 arbitrary / AI default,
  ⚠️ problematic), project-specific "what if" alternatives and a check question.
- Beginner, intermediate and advanced depth from one template.
- English and Turkish output, with a Turkish glossary and style rules.
- Knowledge layer: decisions catalog (30 decisions), concept cards (6 topics),
  stack guides for React/Next.js, Node/Express and Spring Boot.
- `scan_project.py` and `import_graph.py` (Python 3.8+, standard library only),
  with a manual Glob/Grep/Read fallback when Python is not available.
- Test fixtures (`nextjs-app`, `spring-boot-api`, `express-messy`), a stdlib
  `unittest` suite and CI on Ubuntu and Windows.

[0.2.0]: https://github.com/alitalhagezgin/usta/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/alitalhagezgin/usta/releases/tag/v0.1.0
