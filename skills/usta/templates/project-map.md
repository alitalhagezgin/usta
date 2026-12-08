---
project: {{project name}}
scanned_at: {{YYYY-MM-DD}}
commit: {{short HEAD hash, or "none"}}
scanner: {{script | manual}}
language: {{en | tr}}
stacks: [{{nextjs 15.x}}, {{...}}]
---

<!--
usta project map (v1): the cached result of the discovery step.
- Built from scan_project.py / import_graph.py output plus README, key config
  files and `git log --oneline -n 50`. If the scripts failed, scanner: manual.
- Refresh only the sections touched by changes when HEAD moves (see SKILL.md).
- Never copy values from env files. List variable NAMES only, and only from
  non-secret sources (.env.example, config code).
- Links here are relative to .learn/:  [db.ts](../src/lib/db.ts)
- Delete all HTML comments before saving.
-->

# Project map: {{project name}}

## In one paragraph

{{What the project does and how it is built, in 3-4 sentences.}}

## Stack

| Part | Technology | Version | Evidence | Usta support |
|---|---|---|---|---|
| {{framework}} | {{name}} | {{15.x}} | [package.json](../package.json) | {{deep | detection only}} |

Key libraries: {{prisma, zustand, zod, ...}}

## Entry points

- [{{path}}](../{{path}}): {{what starts here}}

## Structure

```text
{{depth-limited tree from the scanner}}
```

## Layers and modules

| Layer | Where | Role | Talks to |
|---|---|---|---|
| {{UI / routes / API / service / data / config}} | [{{folder}}](../{{folder}}) | {{role}} | {{layers}} |

Architecture pattern: {{e.g. layered, feature-based, MVC, "everything in one file"}}. Signals: {{links}}.

## Dependency hubs

<!-- From import_graph.py: the most imported files. Skip if unavailable. -->

| File | Imported by | Why it matters |
|---|---|---|
| [{{path}}](../{{path}}) | {{n}} files | {{note}} |

## Data, auth and config at a glance

- **Data:** {{database, ORM/driver, schema location}}
- **Auth:** {{mechanism and where it lives, or "none found"}}
- **State:** {{client/server state approach, or "n/a"}}
- **Config and env:** env files present: {{names only}}; variables referenced: {{NAMES only}}
- **Tests:** {{test dirs and runner, or "none found"}}
- **Deploy:** {{Dockerfile / vercel.json / none found}}

## Decisions spotted

<!-- Seed list for lessons. Each with a label and evidence or "likely reason". -->

- {{label}} {{decision}}: {{link}} ({{evidence | likely reason}})

## Open questions

- {{Things the code alone cannot answer; ask the user when relevant.}}
