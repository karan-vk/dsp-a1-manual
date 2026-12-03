DOC = (
    'Printed-circuit-board navigation and reference locations for pdfPages 42–47. '
    'Each view identifies the printed board and the parts shown in that drawing. Landmarks locate component '
    'bodies. The additional components array locates printed reference labels or the associated component outlines, with the bounds in bbox '
    'and their center in at. Copper is shown from the foil side even where outlines of parts fitted on the '
    'opposite face are overlaid. Test-point leaders and waveform figures can occur on different pages. '
    'Coordinates are 300-dpi page pixels. Coverage compares distinct references in each parts-list board scope. '
    'Tentative readings carry uncertain and are excluded from coverage. See data/notes/T08.md for scope rules '
    'and unresolved references. '
    'A connection\'s pins list is the foil lettering verbatim; where the schematic names the nets differently a connection may add netMap '
    '(foil position to electrical net, derived by order) and endNumberingNote.'
)
CONVENTIONS = {
    'locations': 'Use the PCB board name together with ref. The same reference can occur on different boards.',
    'coverage': 'Distinct component references in the electrical parts lists, excluding assembly rows. Printed jumpers and other layout-only designators are counted separately.',
}
