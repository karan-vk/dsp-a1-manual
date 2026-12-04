# Phase 2: small 3D part previews ("what does this part look like?")

First read `_3D_COMMON.md` (in this folder) and `site/src/lib/three3d/README.md`, then use the kit.

## Goal
Beginners often can't tell what a "C.EL 4700µ 45V", an "R.FUS 1/4W" or a "2SC5200" looks like on the board.
Build a small, fast 3D preview component that turns a part's type and description into a recognisable model, with
real-world size where the data gives it.

## Package families
- **Resistors:**
  - axial carbon film with the correct colour bands computed from the value and tolerance;
  - flame-proof, metal oxide and wirewound ceramic bodies;
  - fusible;
  - chip 0603/1206 with the value code.
- **Capacitors:**
  - radial electrolytic with the sleeve colour, the minus stripe, value and voltage printed, and the vent cross;
  - snap-in and large can;
  - bipolar (marked NP);
  - film box, ceramic disc, MLCC chip;
  - the C21 0.047 F 5.5 V coin-type backup cap, from the parts data.
- **Semiconductors:**
  - TO-92, TO-126, TO-220, TO-3P and MT-200 power transistors (lead order E, C, B or B, C, E per the part, from
    `data/research/semiconductors.json` where known);
  - DO-35 and DO-41 diodes with the cathode band;
  - bridge rectifiers;
  - DIP, SIP, SOP and QFP ICs with pin 1 marked.
- **Other:** 5×20 mm glass fuse, relay box, HC-49 crystal, ceramic resonator, trimmer potentiometer, coil.

## Behaviour
- Drag to turn the part.
- Pin and lead labels as DOM hotspots, e.g. "Collector (also the metal tab)", "Minus stripe: this lead goes to the
  hole marked −".
- Optional "next to a coin" scale reference.
- Each preview is a tiny on-demand canvas.
- Many previews must be cheap: share one renderer, render into a single offscreen canvas and blit, or render on
  open only. Never create one WebGL context per row.

## Where to use it
Export a component, e.g. `<PartPreview type desc partNo />`, from `site/src/lib/three3d/parts/`.

Mount it yourself only in `site/src/features/glossary/`, for entries that name a component type. For the parts
pages (row detail panel, Buy panel) and the component inspector, don't edit those files; write in your final
message exactly where and how to mount it (file and line) so the integrator can wire it.

## Files you own
- `site/src/lib/three3d/parts/**`
- `site/src/features/glossary/**`
- a demo route `/_kitchen/parts3d`, only if the kitchen allows adding one without touching shared files
  (otherwise skip it)

## Fidelity
Follow "Fidelity" in `_3D_COMMON.md`. Use real package dimensions from JEDEC or maker outlines (TO-92, TO-220,
TO-3P, MT-200, DIP, SIP, radial and axial bodies), correct lead pitch, correct colour-band order for the exact
value, sleeve colours and printed markings. Cite the outline source in a comment.
