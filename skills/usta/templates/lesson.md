---
lesson: {{NN}}
slug: {{slug}}
title: "{{title}}"
mode: {{tour | path | concept | trace | why}}
level: {{beginner | intermediate | advanced}}
language: {{en | tr}}
commit: {{short HEAD hash, or "none" outside git}}
date: {{YYYY-MM-DD}}
concepts: [{{concept-a}}, {{concept-b}}]
---

<!--
usta lesson template (v1). How to fill it:
- Keep every section, in this order. Drop "Core concept" unless level is beginner
  (or the user asked for it at intermediate).
- Headings are canonical English. For Turkish output, use the heading map in
  references/i18n/tr-terms.md.
- Every claim about the project carries a verified link. In this file links are
  relative to .learn/lessons/:  [name.ts:42](../../path/to/name.ts#L42)
- Depth per level: references/pedagogy.md.
- Delete all HTML comments before saving.
-->

# {{NN}}. {{title}}

## What is it?

<!-- 2-3 sentences. -->

## Where is it in your project?

<!-- Verified file:line links, one short note each, largest unit first. -->
- [{{file}}:{{line}}](../../{{path}}#L{{line}}): {{what lives here}}

## How does it work?

<!-- One verbatim excerpt of at most ~20 lines, with its real line range.
     Link the rest instead of pasting it. -->

[{{path}}:{{start}}-{{end}}](../../{{path}}#L{{start}}-L{{end}})

```{{language}}
{{excerpt}}
```

{{explanation keyed to line numbers}}

## Why is it like this?

<!-- At least one labelled decision. Label rules: references/pedagogy.md.
     Evidence = README / comment / commit hash. Without evidence write "likely reason". -->

| Decision | Label | Reasoning | Evidence |
|---|---|---|---|
| {{decision}} | {{✅ Best practice / 🔒 Framework rule / 🤷 Arbitrary or AI default / ⚠️ Problematic}} | {{why}} | {{link, commit, or "likely reason"}} |

## What if it were different?

<!-- At least 2 alternatives. The third column must name files or behaviour
     of THIS project, not generic consequences. -->

| Alternative | When it is better | What would change in this project | Cost |
|---|---|---|---|
| {{alternative}} | {{when}} | {{project-specific consequence with links}} | {{cost}} |

## Core concept

<!-- Beginner level only. -->

> **Analogy:** {{analogy}}
>
> **Good to know first:** {{prerequisite in one or two sentences}}

## Check yourself

<!-- One question or one mini task. The answer must be findable in the user's
     code. Do not write the answer here before the user replies. -->

{{question or mini task}}

<!-- After the user answers, append:
**Your answer:** {{summary}} · **Result:** {{correct | partly | not yet}}
**From the code:** {{the answer with a link}}
-->

## Go deeper

<!-- Official documentation only. Unsure of a deep link? Give the official root domain. -->

- [{{official doc title}}]({{official url}})
