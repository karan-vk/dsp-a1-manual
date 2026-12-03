import type { RefsFile, Src } from '../../lib/types.ts';
import { boxAround, normSrc } from '../../lib/provenance.ts';
import { blockName, blockTarget, family, sheetSrc, type IcFile, type Sheet, type Voltage } from './model.ts';
import type { Stage } from './tracing.ts';

export function describeProbe(stage: Stage, sheets: Sheet[], icFiles: (IcFile | undefined)[], refs?: RefsFile) {
  const edge = stage.edge;
  const block = stage.nodes.at(-1)!;
  const target = blockTarget(block, refs, edge?.fromPart ?? block.perChannel?.[edge?.channels?.[0] ?? '']);
  const sheet = sheets.find((entry) => entry.sheet.pdfPage === target.page);
  const icData = icFiles.flatMap((entry) => entry?.ics ?? []).find((ic) => ic.id === target.ic
    || (ic.ref === target.ref && family(ic.board) === target.board));
  const ref = target.ref;
  const chip = sheet?.ics?.find((ic) => ic.ref === ref && (!target.bbox || JSON.stringify(target.bbox) === JSON.stringify(ic.bbox)))
    ?? sheet?.ics?.find((ic) => ic.ref === ref);
  const channel = edge?.channels?.length === 1 ? edge.channels[0] : stage.incoming?.channels?.length === 1 ? stage.incoming.channels[0] : undefined;
  const section = channel && /^[LR]$/.test(channel) ? chip?.sections?.find((candidate) =>
    candidate.role?.startsWith(`Main ${channel}`) && typeof candidate.pins === 'object' && candidate.pins.out != null) : undefined;
  const pinFromSection = section && typeof section.pins === 'object' ? section.pins.out : undefined;
  const pinFromNet = chip?.pins?.find((candidate) => {
    if (block.id === 'dir' && edge?.to === 'sw-ic36') return candidate.label === 'DOUT' && candidate.net?.includes('IC36');
    if (channel !== 'L' && channel !== 'R') return false;
    if (ref === 'IC402' && target.page === 54) return candidate.net?.startsWith(`${channel} output`);
    if (ref === 'IC802' && target.page === 59) return candidate.net?.startsWith(channel === 'L' ? 'TOL;' : 'TOR;');
    return false;
  });
  const pin = edge?.fromPin ?? pinFromSection ?? (typeof pinFromNet?.pin === 'number' ? pinFromNet.pin : undefined);
  const icPin = pin != null ? icData?.pins?.find((item) => item.pin === pin) : undefined;
  const type = edge?.domain ?? stage.incoming?.domain;
  const isOptical = block.id.startsWith('in-opt-') || block.id.startsWith('out-opt-');
  const expect = type === 'video'
    ? 'A live video signal while the source is playing.'
    : isOptical
      ? 'The selected optical signal should reach a compatible receiver.'
      : type === 'digital-audio'
        ? 'Digital activity with the source playing. Activity alone does not confirm valid audio.'
        : 'A waveform that follows the sound being played.';
  const chipPin = pin != null ? chip?.pins?.find((item) => item.pin === pin) : undefined;
  const region = sheet?.regions?.find((item) => item.id === chip?.region);
  const reading = ref && pin ? region?.voltages?.find((item) => item.where.toUpperCase().startsWith(`${ref.toUpperCase()} PIN ${pin} `)
    || item.where.toUpperCase() === `${ref.toUpperCase()} PIN ${pin}`) : undefined;
  const normalizedChip = normSrc(chip?.src);
  const focus = chipPin?.src ? normSrc(chipPin.src)?.bbox : undefined;
  const at = chipPin?.at ?? section?.at;
  const bbox = focus ?? (at ? boxAround(at) : undefined) ?? target.bbox ?? chip?.bbox ?? normalizedChip?.bbox;
  const predicted = chipPin?.voltage ?? chipPin?.dcV ?? chipPin?.printedVoltage;
  let dc: Voltage | undefined = reading;
  if (!dc && sheet && predicted != null) {
    dc = { ...chipPin, where: `${ref} pin ${pin}`, value: predicted, src: sheetSrc(sheet, { src: chipPin?.src, bbox, at }) };
  }
  if (dc && sheet) dc = { ...dc, src: sheetSrc(sheet, dc) };
  const schematicPinSrc = sheet && (chipPin || section) ? sheetSrc(sheet, { src: chipPin?.src, bbox, at }) : undefined;
  const src: Src | undefined = schematicPinSrc ?? edge?.src ?? block.src;
  const connector = ref && pin && sheet?.connectors?.flatMap((connector) => (connector.pins ?? [])
    .filter((item) => item.net?.includes(`${ref} pin ${pin}`) && item.signal === channel)
    .map((item) => ({ label: `${connector.ref} pin ${item.pin}`, src: sheetSrc(sheet, { src: item.src, at: item.at, bbox: item.at ? boxAround(item.at) : connector.bbox }) })))[0];
  const label = block.direction
    ? blockName(block)
    : [ref || blockName(block), pin != null ? `pin ${pin}` : 'output', icPin?.name || edge?.fromPinName || chipPin?.label].filter(Boolean).join(' · ');
  const chain = icFiles.map((file) => file?.signalChain).find((value) =>
    [...(value?.audio ?? []), ...(value?.video ?? [])].some((step) => step.ic && step.ic === icData?.id));
  const chainText = [...(chain?.audio ?? []), ...(chain?.video ?? [])].find((step) => step.ic === icData?.id)?.text;
  return { block, target: { ...target, bbox, ic: target.ic ?? icData?.id }, expect, isOptical, src, label, pin, icPin, dc, chain, chainText, connector };
}
