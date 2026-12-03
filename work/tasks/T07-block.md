# T07 — block diagrams

Pages: pdfPage 40 and 41 (two A3 spreads, manual pages 38–41). Together they show the whole amplifier:
digital inputs → DIR → decoders → DSP → DACs, analog inputs/selectors, volume/tone, the seven power-amp
channels and speaker relays, plus the video section. The site will **redraw** this as a clean interactive
signal-flow diagram, so you are producing the graph, not a description of a picture.

Output: `data/manual/block-diagram.json`
```jsonc
{
  "_doc": "...", "_task": "T07", "_pages": [40, 41],
  "sheets": [{"pdfPage": 40, "manualPage": "38-39", "title": "as printed", "size": [w, h], "covers": "what part of the system"}],
  "nodes": [{
    "id": "dir",                               // kebab-case, stable
    "label": "DIR",                            // as printed in/near the block
    "ic": "IC8 YM3436", "refs": ["IC8"],       // refs/type numbers printed in the block
    "board": "DSP (1)",                        // if printed or evident (mark derived)
    "kind": "input | selector | adc | dir | demod | decoder | dsp | memory | dac | filter | volume | tone | buffer | amp | power-amp | relay | output | mcu | video-switch | video-amp | osd | supply | other",
    "domain": "digital-audio | analog-audio | video | control",
    "channels": ["L", "R"],                    // which channels this block carries, if shown
    "beginner": "what it does", "technician": "…",
    "bbox": [x, y, w, h], "pdfPage": 40,
    "layout": {"col": 3, "row": 2}             // your suggested position in a clean left-to-right redraw (col = stage order, row = lane)
  }],
  "edges": [{"from": "dir", "to": "ac3-decoder", "signal": "IEC958 bitstream / PCM", "domain": "digital-audio",
             "channels": ["…"], "label": "as printed on the line, if any", "via": "connector or switch if shown",
             "certain": true}],
  "ioTerminals": [{"id": "in-coax-cd", "label": "CD (COAXIAL)", "direction": "in|out", "group": "DIGITAL COAXIAL", "domain": "…", "at": [x, y], "pdfPage": 40}],
  "lanes": [{"id": "main", "name": "Main L/R"}, {"id": "center", "name": "Center"}, "…"],
  "paths": [{                                   // curated end-to-end journeys the UI can highlight
    "id": "ac3-laserdisc-to-center", "name": "Dolby Digital (AC-3 RF) from laserdisc → center speaker",
    "beginner": "one paragraph story of the journey", "nodes": ["in-ac3-rf", "rf-demod", "dir", "…"] }],
  "notes": [{"text": "verbatim notes/legends printed on the sheets", "bbox": [...], "pdfPage": 40}]
}
```
Method: view each sheet whole with `--grid 500`, then sweep at scale 1.0 (blocks carry small IC numbers and
type names — capture them all). Trace every line between blocks; where lines cross or you cannot follow one
with confidence, set `"certain": false`. Cross-check block names against the DIAG signal-path drawings on
pdfPage 14–19 (A/D AK5340, AC3PLav YSS249, DTS DEC DSP56009, CDSP YSS214, 1M-bit SRAM, D/A AK4324 ×4 …) and
keep the same names. Provide at least these `paths`: analog stereo (CD in → main speakers, direct/bypass),
analog with DSP effect (→ front effect + rear), digital PCM (optical/coax), Dolby Digital via coax/optical,
Dolby Digital via AC-3 RF, DTS, Pro Logic from an analog source, the subwoofer/LFE output, the 6-channel
EXTERNAL DECODER input, REC OUT, composite video with on-screen display, and S-video.

Also write `data/notes/T07.md`: a clear "how the DSP-A1 is organised" essay (signal domains, why there are
seven amplifier channels, what the front-effect channels are, where muting/relays sit, how the main and sub
microcomputers divide control) at both reading levels, plus doubts.
