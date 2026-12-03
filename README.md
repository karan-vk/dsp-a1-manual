# DSP-A1 Service Manual, rebuilt

[![Live site](https://img.shields.io/badge/live-dsp--a1.karan.qzz.io-1f6feb)](https://dsp-a1.karan.qzz.io)
[![Build and deploy](https://github.com/karan-vk/dsp-a1-manual/actions/workflows/deploy.yml/badge.svg)](https://github.com/karan-vk/dsp-a1-manual/actions/workflows/deploy.yml)
[![Code: MIT](https://img.shields.io/badge/code-MIT-green)](LICENSE)
[![Text: CC BY 4.0](https://img.shields.io/badge/text-CC%20BY%204.0-lightgrey)](LICENSE)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)](CONTRIBUTING.md)

**Live site: https://dsp-a1.karan.qzz.io**

This is an unofficial, interactive rebuild of the factory service manual for the Yamaha DSP-A1 (1997) AV amplifier.
It is written for two kinds of reader:

- **Owners with no electronics background.** They get plain-language explanations, safety first, a question-by-question
  diagnosis wizard and guided step-by-step journeys.
- **Technicians.** They get every value, table, schematic and board drawing from the manual, cross-linked, searchable and
  deep-zoomable.

> Not affiliated with, endorsed by or sponsored by Yamaha. Mains voltage and the large power-supply capacitors in
> this amplifier can kill. Read the Safety page before opening the case.

## What's inside

| Area | What it does |
|---|---|
| Schematics and boards | Every sheet and PCB is deep-zoomable. You can tap a part, highlight its net, and jump between the schematic, the board and the parts list. |
| Signal and power tracer | Follows the audio and power paths block by block and tells you what to measure at each stage. |
| Diagnose | A simple-question wizard that maps symptoms to likely faults, the checks to make and the parts involved. |
| Guides | Video-style guided journeys for idling-current adjustment, disassembly, protection faults, recapping and more. |
| Parts | The full parts list, with explanations and modern, buyable replacements linked to distributors. Links carry a verified flag and price/stock with the date they were checked. |
| Refurbish | A cost-effective refurbishment plan with a priority-ordered shopping list. |
| ICs, specs, adjustments, display, remote, SET MENU, DSP programs | All the manual's reference tables, explained. |
| Original | The original 91-page scan, with full-text search. Every fact on the site links back to the page it came from. |

Every fact carries a provenance chip:

- **manual**: transcribed from the scan.
- **derived**: worked out from the manual.
- **general**: textbook electronics.
- **external**: a cited datasheet or source.

Three adversarial verification passes checked the extraction against the scans. Their reports are in `work/verify/`.

## Repository layout

```
site/     the web app (Vite + React + TypeScript); see site/README.md
data/     manual/ (transcribed manual), research/ (datasheets, refurbishment, modern parts),
          synth/ (guides, diagnosis trees, glossary), notes/ (extraction notes and doubts)
design/   design system and artboards
work/     page scans and OCR the build reads, data-builder scripts, verification reports, agent briefs
```

## Build

Requires [Bun](https://bun.sh).

```sh
cd site
bun install
bun run pages   # deep-zoom tiles from work/pages/full (first run ~2 min)
bun run data    # copy and index ../data into public/data
bun run dev     # http://localhost:5173
bun run check   # typecheck → contrast → validate → build → Playwright smoke
```

Every push to `main` is deployed to Cloudflare Pages by `.github/workflows/deploy.yml`.

## Found a problem?

Please [open an issue](https://github.com/karan-vk/dsp-a1-manual/issues/new/choose). There are templates for:
- wrong values, with the manual page (shown on every source chip) and what the scan shows;
- broken or better parts links;
- site bugs;
- ideas.

Repair questions and stories go in [Discussions](https://github.com/karan-vk/dsp-a1-manual/discussions).
Pull requests are welcome; read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## Credits

- Put together by **Karan Vijayakumar** ([@karan-vk](https://github.com/karan-vk)).
- Source material: the Yamaha DSP-A1 service manual (© Yamaha Corporation).
- Repair walkthrough that shaped the guided journeys:
  [Bughunter's DSP-A1 repair video](https://www.youtube.com/watch?v=i4gIRO4OwXs).
- Built with React, Vite, OpenSeadragon and MiniSearch.
- Extraction, writing and verification were done with AI agents (Claude, Codex), checked against the page scans by
  independent verification passes. Errors are still possible: verify safety-critical values against the scan.

## License

- Code: MIT.
- Original explanations and research: CC BY 4.0.
- The Yamaha manual scans and transcribed manual content: Yamaha's copyright, not licensed by this repository.

See [LICENSE](LICENSE).
