---
name: Bug report
about: usta did something wrong (a wrong reference, a wrong label, a crash, a write outside .learn/)
title: "bug: "
labels: bug
---

**What happened**

<!-- One or two sentences. -->

**What you expected**

**Command and context**

- Command: <!-- e.g. /usta trace delete task, or $usta trace delete task in Codex -->
- Stack and size: <!-- e.g. Next.js 15, ~120 files -->
- Profile level and language: <!-- from .learn/progress.md -->
- Scanner: <!-- "script" or "manual" (shown in .learn/project-map.md) -->
- OS and Python version (if any): <!-- e.g. Windows 11, no Python -->
- Agent and version: <!-- Claude Code: claude --version; Codex: codex --version or the app version -->

**Excerpt**

<!--
Paste the smallest part of the output that shows the problem.
Do NOT paste secrets, .env contents, or private or company code.
If the problem needs code to reproduce, describe it or reproduce it in one
of the fixtures under tests/fixtures/.
-->

**Safety issue?**

- [ ] usta wrote or changed a file outside `.learn/` (other than `.gitignore` with permission)
- [ ] usta showed the contents of an env or secret file
