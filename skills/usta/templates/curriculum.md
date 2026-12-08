---
generated_at: {{YYYY-MM-DD}}
based_on_commit: {{short HEAD hash, or "none"}}
level: {{beginner | intermediate | advanced}}
goal: "{{the user's goal}}"
language: {{en | tr}}
---

<!--
usta curriculum (v1).
- Order goes from big to small: architecture -> modules -> code patterns ->
  decisions. Start from the default skeleton in SKILL.md, drop topics the
  project does not have, add project-specific ones (e.g. "the loan rules").
- 6-10 lessons. Each lesson names the files it will teach from.
- Status values: todo | current | done | skipped.
- Slugs are short kebab-case English words even for Turkish output, so file
  names stay stable: lessons/NN-slug.md.
- Delete all HTML comments before saving.
-->

# Curriculum: {{project name}}

Goal: {{goal}} · Level: {{level}}

| # | Lesson | Slug | Teaches from | Concepts | Status |
|---|---|---|---|---|---|
| 01 | {{What this project is and its parts}} | overview | {{README.md, package.json}} | {{stack, entry point}} | current |
| 02 | {{Folder structure and why}} | structure | {{src/}} | {{...}} | todo |
| 03 | {{The journey of one request}} | request-journey | {{...}} | {{...}} | todo |

## Why this order

{{2-3 sentences tying the order to the user's goal and the project's shape.}}

## Not covered (and why)

- {{Topic}}: {{not present in this project / out of scope for the goal}}
