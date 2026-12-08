---
usta_progress: 1
profile:
  level: {{beginner | intermediate | advanced}}
  language: {{en | tr}}
  goal: "{{the user's goal}}"
  onboarded_at: {{YYYY-MM-DD}}
gitignore: {{added | declined | already-present | no-git}}
curriculum:
  current: {{NN of the next lesson to teach}}
  completed: [{{01}}, {{02}}]
  last_check: {{pending | answered | skipped}}
last_lesson_commit: {{short HEAD hash when the last lesson was taught, or "none"}}
streak:
  correct: {{consecutive correct answers, reset on a miss}}
  struggled: {{consecutive answers that needed a hint or were wrong, reset on a correct one}}
level_suggestion: {{none | up | down}}
updated_at: {{YYYY-MM-DD}}
---

<!--
usta progress file (v1). The frontmatter is the machine-readable state; keep
it valid YAML. The body is for the user to read. Update both after every
lesson, check answer, level change and diff session.
Delete all HTML comments before saving.
-->

# Your progress

**Level:** {{level}} · **Language:** {{language}} · **Goal:** {{goal}} · **Started:** {{date}}

## Curriculum

| # | Lesson | Status | Date |
|---|---|---|---|
| 01 | [{{title}}](lessons/01-{{slug}}.md) | {{done}} | {{YYYY-MM-DD}} |

**Next:** {{NN. title}}

## Concept notebook

| Concept | Status | Seen in | Note |
|---|---|---|---|
| {{middleware}} | {{understood | needs review}} | {{lesson 03}} | {{short note}} |

## Check question history

| Date | Lesson | Question | Result |
|---|---|---|---|
| {{YYYY-MM-DD}} | {{03}} | {{question in a few words}} | {{pending | correct | partly | not yet | skipped}} |

## Other sessions

<!-- Deep dives, traces, why-analyses and diff explanations, newest first. -->

| Date | Mode | Topic | File |
|---|---|---|---|
| {{YYYY-MM-DD}} | {{diff}} | {{auth middleware added}} | [diffs/{{file}}.md](diffs/{{file}}.md) |
