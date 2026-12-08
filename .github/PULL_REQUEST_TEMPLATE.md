## What this changes

<!-- One or two sentences. Link the issue if there is one. -->

## How it was checked

- [ ] `python -m unittest discover -s tests` passes
- [ ] For skill behaviour changes: tried on at least one fixture in `tests/fixtures/` (say which, and which mode)
- [ ] Every `path:line` in new examples points at the right line

## Checklist

- [ ] `SKILL.md` stays under 500 lines; each reference file stays around 300 lines and has a `## Contents` section
- [ ] usta still writes only to `.learn/` (and `.gitignore` with permission)
- [ ] No env file contents, secrets, or personal, company or customer code or data
- [ ] English everywhere except `README.tr.md`, `docs/tr/`, `examples/tr/` and `skills/usta/references/i18n/tr-terms.md`
- [ ] Scripts use the Python standard library only and still work on Python 3.8
- [ ] `CHANGELOG.md` updated under `## [Unreleased]` if users will notice the change
