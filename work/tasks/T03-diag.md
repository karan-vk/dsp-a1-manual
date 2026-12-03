# T03 — self-diagnosis function (DIAG)

Pages: pdfPage 11–22 and the top of 23 (item "11. VER/EXT"; the DISPLAY DATA section that starts lower on
pdfPage 23 belongs to T04).

This is the heart of the troubleshooting experience: the site will have an interactive DIAG-mode simulator
(the FL display text for every menu/sub-menu, which signal-path blocks are active, expected output levels)
and a protection-message decoder. Capture it completely and exactly — every menu, sub-menu, display string,
level table, bit definition and caution — and explain it.

Output: `data/manual/diag.json`
```jsonc
{
  "_doc": "...", "_task": "T03", "_pages": [11, ..., 23],
  "intro": {"text": "verbatim", "beginner": "what DIAG is and when to use it"},
  "start": {"text": "verbatim key sequence", "keys": ["POWER (STANDBY/ON)", "SET MENU +", "NEXT"], "where": "…", "src": {...}},
  "cancel": [{"text": "verbatim", "src": {...}}], "cautions": [{"text": "verbatim", "plain": "…", "src": {...}}],
  "opening": {"flLines": ["DSP-A1 SUM:FD80", " DIAGNOSTIC MODE"], "explain": "model name + checksum of main microprocessor …",
              "monitorMenu": ["1.ANALOG THR", "…as shown on the monitor display"], "src": {...}},
  "protection": {
    "intro": "verbatim (what happens when protection works after DIAG is started)",
    "displays": [{
      "id": "I PROTECTION", "flLines": ["DSP-A1 SUM:FD80", "  I PROTECTION"],
      "behaviour": "The power turns OFF instantly, display is provided only to show the history.",
      "cause": "verbatim", "supplementary": "verbatim", "detail": ["Transformer secondary winding …", "…"],
      "beginner": "what this means and the safe first moves", "technician": "what circuit detects it, what to measure (derived, labelled)",
      "src": {...} }],
    "history": {"text": "verbatim 'Protection history' box", "plain": "…", "src": {...}},
    "otherCauses": "verbatim paragraph about connectors/CPU and the A/D % value"
  },
  "operation": {"text": "verbatim menu/sub-menu selection instructions (main unit keys and remote keys)", "src": {...}},
  "menuTable": [{"no": 1, "menu": "ANALOG THR.", "subMenus": ["MAIN BYPASS", "DSP 0dB", "DSP FULL BIT"]}],   // the table on pdfPage 12, every row
  "troubleCauses": [{"symptom": "Digital sound is not produced",
    "causes": [{"title": "Failure in signal path", "check": "verbatim", "menus": [2], "ics": ["…"], "src": {...}}], "src": {...}}],
  "troubleCausesFootnote": "verbatim paragraph under the table",
  "generalConditions": "verbatim ('In each menu, SPEAKERS is always set to LARGE …')",
  "menus": [{
    "no": 1, "name": "ANALOG THR.", "title": "ANALOG THR. (Analog through)", "intro": "verbatim",
    "beginner": "what this test proves and how to use it", "technician": "…",
    "subMenus": [{
      "name": "MAIN BYPASS", "flLines": ["1. ANALOG THR.", "   MAIN BYPASS"], "text": "verbatim description",
      "signalPath": {                                   // from the block diagram drawn for this sub-menu
        "figureBbox": [...], "pdfPage": 14,
        "blocks": [{"id": "adc", "label": "A/D AK5340", "state": "active | bypassed | off"}],   // shaded blocks = not operating: capture exactly which
        "flow": ["ANALOG → …"], "outputs": ["L/R", "C/LFE", "FL/FR", "RL/RR"], "legend": "verbatim legend"
      },
      "conditions": {"input": "CD ANALOG IN 1kHz –20dBV", "volume": "MAX"},
      "expected": [{"output": "PRE OUT MAIN L/R", "level": "+13.6dBV"}],        // every line of every level list
      "notes": ["verbatim cautions (e.g. the shaded CAUTION box on CDSP DIRECT)"], "src": {...} }],
    "tables": [...], "figures": [...], "src": {...} }],
  "blocksCatalog": [{"id": "adc", "label": "A/D", "ic": "AK5340", "what": "…"}]      // the union of blocks used in the path diagrams, consistent ids
}
```
Specific things that must not be missed:
- Menu 3 AC3/DTS THR.: the STATUS bit diagram (bit 7…0 meanings).
- Menu 5 SPEAKERS SET: the full sub-menu table (all 12 rows × all columns) and the abbreviation legend.
- Menu 6 DISPLAY CHK: the sequence diagram (what lights when, timings, dimmer %) as ordered steps.
- Menu 7 MANUAL TEST: every sub-menu and which channel gets noise.
- Menu 8 PRESET: INHIBIT vs RESERVED, exactly what each does to backup memory, and the shipping instruction.
- Menu 9 AD DATA CHK: both pages (REC/KEY/THM and PRD/PRV), the standard-value tables (every row), the
  tolerance statements, and the bullet list of what abnormal values mean.
- Menu 10 STATUS (1)–(8): every byte, every bit, both meanings (1 and 0), the hex indication table, and the
  "Digital sound is not produced" check table that follows.
- Menu 11 VER/EXT: display format, what M: and S: mean, the CPU compatibility rule.
Give each bit/byte its own object: `{"status": 1, "byte": 2, "bit": 7, "name": "…", "meaning1": "…", "meaning0": "…"}`.

FL display strings: reproduce the characters and spacing as drawn (the display is 2 lines × 16 characters —
confirm from the drawings). The simulator will render them, so leading spaces matter.

Finish with `data/notes/T03.md`: include a clear prose account of how a repairer should use DIAG to split
the fault between analog input / ADC / DIR / decoders / CDSP / DAC / volume / power amp, and of the four
protection messages and what each one physically monitors.
