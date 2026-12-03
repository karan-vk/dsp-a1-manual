# Contributing

Thanks for helping keep an old amplifier alive. This project is a community rebuild of the Yamaha DSP-A1
service manual. People use it to measure live circuits and order parts, so **accuracy beats everything**.

## Ways to help

| You have… | Do this |
|---|---|
| Found a wrong value, part, pin or explanation | Open a [data correction](https://github.com/karan-vk/dsp-a1-manual/issues/new?template=1-data-correction.yml). Include the manual page and a crop of the scan. |
| A broken or better parts link | Open a [parts issue](https://github.com/karan-vk/dsp-a1-manual/issues/new?template=2-parts-link.yml). |
| A site bug | Open a [bug report](https://github.com/karan-vk/dsp-a1-manual/issues/new?template=3-bug.yml). |
| Repaired a DSP-A1 | Share the fault, the fix and your measurements in [Discussions](https://github.com/karan-vk/dsp-a1-manual/discussions). Real repairs become guides. |
| Code or writing time | Pick an issue labelled `good first issue` or `help wanted`, and say you're on it. |

Not sure? Open an issue anyway. A short issue beats a perfect one never written.

## Ground rules

1. **Never invent.** Every fact needs a source: the manual page (`manual`), a calculation from manual values
   (`derived`), textbook electronics (`general`), or a cited datasheet or URL (`external`).
   If the scan is unreadable, say so. Don't guess.
2. **Safety first.**
   - Changes to mains wiring, supply rails, fuses, idling current, protection or Yamaha safety-marked parts get extra review.
   - Never suggest a "close enough" substitute for a safety-marked part.
3. **Plain language, exact values.**
   - Write so someone with no electronics background can follow.
   - Keep the exact value, part and page for the technician.
   - Short sentences. Explain every abbreviation on first use, or link the glossary.
4. **Unofficial.**
   - No Yamaha logos or branding.
   - Don't add other copyrighted manuals or scans.
   - Don't paste video transcripts; link the video with a timestamp instead.
5. **Be kind.** See the [Code of Conduct](CODE_OF_CONDUCT.md).

## Running it

You need [Bun](https://bun.sh).

```sh
git clone https://github.com/karan-vk/dsp-a1-manual
cd dsp-a1-manual/site
bun install
bun run pages     # deep-zoom tiles from work/pages/full (first run ~2 min)
bun run data      # copy ../data into public/data and build the search index
bun run dev       # http://localhost:5173 (/_kitchen shows every widget)
```

Before opening a PR, run:

```sh
bun run check     # typecheck → contrast → validate → build → Playwright smoke test
```

The smoke test needs a local Chrome or Chromium.

## Where things live

```
data/manual/     facts transcribed from the scan (one file per page group)
data/research/   datasheets, substitutes, refurbishment plan, modern buyable parts
data/synth/      guides, troubleshooting trees, how-it-works, glossary (GENERATED, see below)
work/tmp/*.py    builder scripts that generate data/synth and some data/manual files
work/pages/full/ 300 dpi page scans (the ground truth)
site/            the web app; see site/README.md and site/CONTRIBUTING-AGENTS.md
design/          design system (design/DESIGN.md)
```

- **Fixing a fact:**
  1. Edit the JSON in `data/manual` or `data/research`. If the file has a builder script in `work/tmp/`, edit the builder and re-run it instead.
  2. Run `bun run data && bun run validate` in `site/`.
- **Fixing a guide or troubleshooting tree:** edit the `work/tmp/syn_*.py` builder, then run `python3 work/tmp/syn_build.py`. Never hand-edit `data/synth/*.json`.
- **Never edit `site/public/data`.** It is generated.
- **New site feature:**
  1. Add a folder under `site/src/features/<id>/` with a `feature.ts`. The registry picks it up.
  2. Use the shared widgets in `site/src/ui/` and the tokens in `site/src/styles/`.

## Checking a value against the scan

```sh
python3 work/tools/view.py <pdfPage> <x> <y> <w> <h> --out crop.png   # crop a region of a page scan
```

Attach the crop to your issue or PR. Coordinates in the data are page pixels at 300 dpi
(`bbox=[x,y,w,h]`, `at=[cx,cy]`).

## Pull requests

- Keep PRs small and focused: one fault, one feature or one batch of corrections.
- Fill in the PR template. Data changes need the evidence table.
- Commit messages are short, imperative and say what changed: `Fix R445 idling-current trimmer ref (p.10)`.
- A maintainer reviews every change. Safety-relevant changes need a second look, so please be patient.

## Licence of contributions

By contributing, you agree that:
- code you contribute is licensed under MIT;
- explanations and research you contribute are licensed under CC BY 4.0, as described in [LICENSE](LICENSE).
