## What this changes

<!-- One or two sentences. Link the issue: "Fixes #123". -->

## Type

- [ ] Data correction (value, part, pin, coordinate, explanation)
- [ ] Parts / buy links
- [ ] New or improved guide, troubleshooting tree or explanation
- [ ] Site feature or bug fix
- [ ] Docs / tooling

## Evidence (data changes)

<!-- For every changed fact: manual pdf page + what the scan shows (a crop helps), or the datasheet / source URL. -->

| Fact | Was | Now | Source (pdf page / URL) |
|---|---|---|---|
|  |  |  |  |

## Checklist

- [ ] `cd site && bun run check` passes (typecheck, contrast, validate, build, smoke)
- [ ] Data edits were made in the source (`data/manual`, `data/research`, or the builder scripts in `work/tmp/` for `data/synth`), not in `site/public/data`
- [ ] Every new fact has a provenance kind (`manual` / `derived` / `general` / `external`) and a page or URL
- [ ] Safety-relevant changes (mains, rails, fuses, bias, protection, safety-marked parts) are called out above
- [ ] Plain language: a beginner can follow it, and a technician still gets the exact value
- [ ] UI changes checked in light and dark themes and at phone width (screenshots below)

## Screenshots

