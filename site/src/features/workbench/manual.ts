import type { Expected, Measurement, Pinned } from '../../lib/case.ts';
import { useData } from '../../lib/data.ts';
import { refKey, boardKey } from '../../lib/designators.ts';
import { links } from '../../lib/links.ts';
import { boxAround, normSrc } from '../../lib/provenance.ts';
import type {
  AdjustmentsFile, DiagFile, DiagMenu, Ic, IcFile, IcPin, Point, SchematicFile, Src, SrcObject, Worded,
} from '../../lib/types.ts';
import { flags, pinIdentity, type Target } from './model.ts';

type CheckFields = { uncertain?: boolean; sic?: boolean | string; discrepancy?: boolean | string; note?: string };
type IdleData = NonNullable<AdjustmentsFile['idlingCurrent']>;
type IdleRow = NonNullable<IdleData['rows']>[number] & CheckFields & {
  testRefsCorrected?: string[];
  measureAcross?: string;
};
type Adjustments = AdjustmentsFile & {
  idlingCurrent?: IdleData & { preconditionSrc?: Src; tableSrc?: Src; rows?: IdleRow[] };
};
type VersionField = Worded & { label: string; src?: Src };
export type FirmwareMenu = DiagMenu & { versionFields?: VersionField[] };

export interface IdleTarget extends Target {
  channel: string;
  refs: string[];
  board?: string;
  across?: string;
  adjust?: string;
}

const channels = ['MAIN L', 'MAIN R', 'CENTER', 'REAR L', 'REAR R', 'FRONT L', 'FRONT R'];
function idleTargets(rows: IdleRow[] = []): IdleTarget[] {
  return channels.map((channel) => {
    const row = rows.find((r) => r.item === channel);
    const board = row?.adjustBoard ? boardKey(row.adjustBoard.replace(/\s+P\.C\.B\.$/i, '')) : undefined;
    const refs = row?.testRefsCorrected?.length ? row.testRefsCorrected : row?.testRefs ?? [];
    const aliases = board ? refs.map((ref) => refKey(ref, board)) : [];
    return {
      node: aliases[0] ?? `idle:${channel}`,
      aliases: [...aliases, `idle:${channel}`],
      label: `${channel} idling current`,
      channel, board, refs,
      across: row?.measureAcross === 'center and one end' ? 'Centre leg to either outer leg' : row?.measureAcross,
      adjust: row?.adjust,
      unit: 'mV',
      expected: row?.ratingMin_mV != null && row.ratingMax_mV != null
        ? { unit: 'mV', min: row.ratingMin_mV, max: row.ratingMax_mV } : undefined,
      src: row?.src,
      url: links.adjustments(),
      check: row && flags(row.note, row.uncertain, row.sic, row.discrepancy),
    };
  });
}

type Voltage = CheckFields & {
  where?: string;
  rail?: string;
  net?: string;
  value?: string | number;
  min?: number;
  max?: number;
  tol?: number;
  tolPct?: number;
  unit?: string;
  at?: Point;
  src?: Src;
};
type Schematic = SchematicFile & { voltages?: Voltage[]; rails?: (Voltage & { name?: string; printedVoltage?: string })[] };
const rails = ['+15', '-15', '+5', '-5', '+5D1', '+5D2', 'VP'];

// The net name alone is not a tolerance or a voltage measurement.
function railKey(raw = '') {
  const text = raw.trim().normalize('NFKC').replace(/[−–]/g, '-').toUpperCase();
  return text.match(/^(?:RAIL\s+)?(\+5D[12]|[+-](?:15|5)|VP)(?:\s*V)?(?=$|\s+(?:RAIL|OUTPUT)\b)/)?.[1];
}

function voltageValue(raw?: string | number) {
  if (raw === undefined) return undefined;
  const match = String(raw).trim().replace(/−/g, '-').match(/^([+-]?(?:\d+(?:\.\d+)?|\.\d+))\s*V?$/i);
  return match ? Number(match[1]) : undefined;
}

const railAliases = (rail: string) => ['+5', '-5'].includes(rail) ? [`rail:${rail}V`] : rail === 'VP' ? ['rail:-VP'] : [];

function railTargets(sheets: (Schematic | undefined)[]): Target[] {
  return rails.map((rail) => {
    let best: Target | undefined;
    for (const sheet of sheets) {
      if (!sheet?.sheet?.pdfPage) continue;
      const candidates: Voltage[] = [
        ...(sheet.rails ?? []).map((r) => ({ ...r, rail: r.rail ?? r.name, value: r.printedVoltage ?? r.value })),
        ...(sheet.voltages ?? []),
        ...(sheet.regions ?? []).flatMap((r) => r.voltages ?? []),
      ];
      for (const v of candidates) {
        if (railKey(v.rail ?? v.net ?? v.where) !== rail || (v.unit && !/^v(?:\s*dc)?$/i.test(v.unit))) continue;
        const nominal = voltageValue(v.value);
        if (nominal == null && v.min == null && v.max == null) continue;
        const { pdfPage, manualPage } = sheet.sheet;
        const source = normSrc(v.src);
        const bbox = source?.bbox ?? (v.at ? boxAround(v.at) : undefined);
        const check = flags(v.note, v.uncertain, v.sic, v.discrepancy);
        const candidate: Target = {
          node: `rail:${rail}`, aliases: railAliases(rail), label: rail, unit: 'V',
          expected: { unit: 'V', nominal, min: v.min, max: v.max, tol: v.tol, tolPct: v.tolPct },
          src: v.src ?? { pdfPage, manualPage, bbox },
          url: links.original(source?.pdfPage ?? pdfPage, bbox),
          check, rangeUnverified: !!(v.uncertain || v.sic || v.discrepancy),
        };
        if (!best || (best.rangeUnverified && !candidate.rangeUnverified)) best = candidate;
      }
    }
    return best ?? { node: `rail:${rail}`, aliases: railAliases(rail), label: rail, unit: 'V', url: links.original(rail === 'VP' ? 61 : 60) };
  });
}

type SchematicPin = CheckFields & { dcV?: string | number; at?: Point; src?: Src };
type Pin = IcPin & CheckFields & { schematic?: SchematicPin; signal?: string };
type Chip = Omit<Ic, 'pins'> & {
  pins: Pin[];
  schematicRef?: SrcObject;
  schematicCrossRef?: SrcObject & { dcVoltagesPrinted?: Record<string, string>; uncertainVoltages?: Record<string, string> };
};
type Chips = Omit<IcFile, 'ics'> & { ics: Chip[] };

function pinExpectation(raw?: string | number): Expected | undefined {
  if (raw == null || /^[\s\u2014–-]*$/.test(String(raw))) return undefined;
  const nominal = voltageValue(raw);
  return nominal == null ? { unit: '', text: String(raw) } : { unit: 'V', nominal };
}

function pinTarget(identity: NonNullable<ReturnType<typeof pinIdentity>>, label: string, chip?: Chip): Target {
  const pin = chip?.pins?.find((p) => p.pin === identity.pin);
  const crossRef = chip?.schematicCrossRef;
  const sheet = chip?.schematicRef ?? crossRef;
  const printed = pin?.schematic?.dcV ?? crossRef?.dcVoltagesPrinted?.[identity.pin];
  const uncertainVoltage = crossRef?.uncertainVoltages?.[identity.pin];
  const check = flags(pin?.schematic?.note ?? pin?.note, uncertainVoltage,
    pin?.schematic?.uncertain, pin?.uncertain, pin?.sic, pin?.discrepancy);
  const expected = pinExpectation(printed);
  return {
    node: identity.node, label, unit: expected?.unit ?? 'V', expected,
    src: printed == null ? pin?.src : pin?.schematic?.src ?? sheet,
    url: links.ic(identity.id, identity.pin),
    check,
    rangeUnverified: !!(uncertainVoltage || pin?.schematic?.uncertain),
  };
}

function probeSheetId(pin: Pinned) {
  return pin.key.match(/^ics:([\w-]+):probe-sheet$/)?.[1] ??
    pin.url?.match(/^\/ics\/([\w-]+)#probe-sheet$/)?.[1];
}

function icTargets(pins: Pinned[], chips: Chip[]) {
  return pins.flatMap((p) => {
    const identity = pinIdentity(p);
    if (identity) return [pinTarget(identity, p.label, chips.find((chip) => chip.id === identity.id))];
    const chip = chips.find((item) => item.id === probeSheetId(p));
    if (!chip) return [];
    return (chip.pins ?? []).flatMap((pin) => {
      const target = pinTarget({ id: chip.id, pin: pin.pin, node: `ic:${chip.id}:${pin.pin}` },
        `${chip.board} · ${chip.ref} pin ${pin.pin} · ${pin.signal ?? pin.name}`, chip);
      return target.expected?.nominal != null ? [target] : [];
    });
  });
}

export function useManual(pins: Pinned[], measurements: Measurement[]) {
  const adjustments = useData<Adjustments>('manual/adjustments');
  const diag = useData<DiagFile & { menus?: FirmwareMenu[] }>('manual/diag');
  const video = useData<Schematic>('manual/schematic-p60');
  const main = useData<Schematic>('manual/schematic-p61');
  const hasIcPins = measurements.some(pinIdentity) || pins.some((p) => pinIdentity(p) || probeSheetId(p));
  const chipsA = useData<Chips>(hasIcPins ? 'manual/ics-a' : null);
  const chipsB = useData<Chips>(hasIcPins ? 'manual/ics-b' : null);
  const chips = [...(chipsA.data?.ics ?? []), ...(chipsB.data?.ics ?? [])];
  const measuredTargets = measurements.flatMap((m) => {
    const hit = pinIdentity(m);
    return hit ? [pinTarget(hit, m.label, chips.find((chip) => chip.id === hit.id))] : [];
  });
  const pinnedTargets = [...measuredTargets, ...icTargets(pins, chips)];

  return {
    idle: idleTargets(adjustments.data?.idlingCurrent?.rows),
    adjustmentData: adjustments.data?.idlingCurrent,
    adjustmentsLoading: adjustments.loading,
    firmware: diag.data?.menus?.find((m) => m.no === 11),
    firmwareLoading: diag.loading,
    rails: railTargets([video.data, main.data]),
    railSource: diag.data?.protection?.displays?.find((display) => display.id === 'PS PRT')?.src,
    railsLoading: video.loading || main.loading,
    pinnedIcTargets: [...new Map(pinnedTargets.map((target) => [target.node, target])).values()],
    pinDataLoading: chipsA.loading || chipsB.loading,
    pinDataMissing: [chipsA, chipsB].flatMap((state, index) =>
      hasIcPins && !state.loading && !state.data ? [`data/manual/ics-${index === 0 ? 'a' : 'b'}.json`] : [],
    ),
  };
}
