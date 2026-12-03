import { OctagonAlert } from 'lucide-react';
import { Badge, SourceChip, Button } from '../../ui/index.ts';
import { Check } from './shared.tsx';
import { clean, hoursRange, usdRange, TIER_ORDER } from './model.ts';
import type { RawTier, RefurbData, TierId } from './types.ts';
import s from './Refurbish.module.css';

/*
 * The plain-words side of each tier. The goal, cost, time, skill and risk come from the data; the
 * "fixes / prevents" lines restate faults owners report (data/research/unit.json) and the ageing
 * mechanisms in refurbishment.json, so they carry the dashed "derived" chip.
 */
const COPY: Record<TierId, { short: string; fixes: string[]; prevents: string[]; verdict: string }> = {
  essential: {
    short: 'Essential',
    fixes: [
      'Settings forgotten overnight, volume wandering by itself, bubbling noises (a leaking back-up capacitor)',
      'A flickering display or missing characters (cracked solder joints)',
      'Dropouts and crackle from dirty jacks, switches and pots',
    ],
    prevents: [
      'The back-up capacitor eating the chip beside it (IC5), which killed the main left and right channels on one DSP-A1',
      'Damage on the first switch-on after years in storage',
      'An output stage running hot or distorting because the idling current drifted',
    ],
    verdict: 'Do this one always.',
  },
  recommended: {
    short: 'Recommended',
    fixes: ['Hum, noise or sagging supplies from electrolytics that have dried out, starting where heat is worst', 'Speaker-relay dropouts, if cleaning did not cure them (optional extra)'],
    prevents: ['The capacitors most likely to fail next: the whole hot power-amplifier board and every supply-size capacitor elsewhere', 'A shorted capacitor stressing regulators or blowing fuses'],
    verdict: 'For an amplifier you will use every day.',
  },
  full: {
    short: 'Full',
    fixes: ['Anything the remaining small electrolytics are causing, such as faults that change as the unit warms up'],
    prevents: ['Opening it again for the same job: every electrolytic renewed in one long session', 'The big reservoir capacitors failing, if they already test badly'],
    verdict: 'Only if the unit shows wider capacitor trouble, or you want one long session.',
  },
};

/** "beginner-to-intermediate: careful disassembly…" → head before the colon. */
function splitColon(t: string): [string, string] {
  const i = t.indexOf(':');
  return i > 0 ? [t.slice(0, i), t.slice(i + 1).trim()] : [t, ''];
}
/** "Low. Main hazards: mains…" → head is the first sentence. */
function splitSentence(t: string): [string, string] {
  const m = /^(.+?)\.\s+(.*)$/.exec(t);
  return m ? [m[1] ?? t, m[2] ?? ''] : [t, ''];
}

export function TierCards({
  data,
  active,
  onChoose,
}: {
  data: RefurbData;
  active: TierId | 'custom';
  onChoose: (t: TierId) => void;
}) {
  const tiers = TIER_ORDER.map((id) => data.tiers.find((t) => t.id === id)).filter((t): t is RawTier => Boolean(t));
  return (
    <div className={s.tierGrid}>
      {tiers.map((t, i) => {
        const copy = COPY[t.id];
        const selected = active === t.id;
        const [skillHead, skillRest] = splitColon(t.skill ?? '');
        const [riskHead, riskRest] = splitSentence(t.risk ?? '');
        const withCond = t.partsCostUSD && t.partsCostUSD.withConditionalLow != null && t.partsCostUSD.withConditionalHigh != null ? { low: t.partsCostUSD.withConditionalLow, high: t.partsCostUSD.withConditionalHigh } : null;
        return (
          <article key={t.id} className={`${s.tier} ${selected ? s.tierSel : ''}`} aria-labelledby={`tier-${t.id}`}>
            <span className={`label ${selected ? s.accentText : ''}`}>
              Plan {i + 1}
              {selected ? ' · selected' : ''}
            </span>
            <h3 id={`tier-${t.id}`} className={s.tierTitle}>
              {copy.short}
            </h3>
            <p className={s.tierGoal}>{clean(t.goal)}</p>
            <div className={s.fixes}>
              <h4 className={s.miniHead}>What it fixes</h4>
              <ul>
                {copy.fixes.map((f) => (
                  <li key={f}>{f}</li>
                ))}
              </ul>
              <h4 className={s.miniHead}>What it prevents</h4>
              <ul>
                {copy.prevents.map((f) => (
                  <li key={f}>{f}</li>
                ))}
              </ul>
              <p className={s.chipLine}>
                <SourceChip kind="derived" confidence="medium" basis="Restated from owner fault reports and the ageing mechanisms in the refurbishment research." />
              </p>
            </div>
            <p className={s.verdict}>{copy.verdict}</p>
            <dl className={s.tierDl}>
              <dt>Parts</dt>
              <dd>
                <strong className={selected ? s.accentText : undefined}>{usdRange(t.partsCostUSD)}</strong>
                {withCond && <span className={s.sub}> · {usdRange(withCond)} with relays and fan</span>}
                <SourceChip kind="derived" confidence="medium" basis={`Counted from the factory parts lists × price classes anchored on dated retailer prices (searched ${data.searchedOn ?? 'date not recorded'}). ${t.partsCostUSD?.note ?? ''}`} />
              </dd>
              <dt>Tools</dt>
              <dd>
                <strong>{usdRange(t.toolsCostUSD)}</strong>
                <span className={s.sub}> if you own none</span>
              </dd>
              <dt>Time</dt>
              <dd>
                <strong>{hoursRange(t.hours)}</strong>
                <SourceChip kind="general" confidence="low" basis="No sourced time figures were found for comparable amplifiers. These hours are the researcher’s general estimate." />
              </dd>
              <dt>Skill</dt>
              <dd>
                <strong>{skillHead}</strong>
                {skillRest && <span className={s.sub}>{clean(skillRest)}</span>}
              </dd>
              <dt>Risk</dt>
              <dd>
                <strong>{riskHead}</strong>
                {riskRest && <span className={s.sub}>{clean(riskRest)}</span>}
              </dd>
            </dl>
            {((t.ownerSafeWork?.length ?? 0) > 0 || (t.qualifiedOnlyWork?.length ?? 0) > 0) && (
              <div className={s.who}>
                {t.ownerSafeWork && t.ownerSafeWork.length > 0 && (
                  <div className={s.whoOwner}>
                    <h4 className={s.miniHead}>An owner can do, unplugged and discharged</h4>
                    <ul>
                      {t.ownerSafeWork.map((w) => (
                        <li key={w}>{clean(w)}</li>
                      ))}
                    </ul>
                  </div>
                )}
                {t.qualifiedOnlyWork && t.qualifiedOnlyWork.length > 0 && (
                  <div className={s.whoQualified}>
                    <h4 className={s.miniHead}>
                      <Badge tone="danger" solid icon={<OctagonAlert />}>Qualified person only</Badge>
                    </h4>
                    <ul>
                      {t.qualifiedOnlyWork.map((w) => (
                        <li key={w}>{clean(w)}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
            {t.id === 'full' && <Check tone="info">Excludes the power relay RY101 (not priced) and solder.</Check>}
            <Button variant={selected ? 'primary' : 'secondary'} pressed={selected} aria-pressed={selected} full onClick={() => onChoose(t.id)}>
              {selected ? 'Selected' : `Choose ${copy.short}`}
            </Button>
          </article>
        );
      })}
      <span className="visually-hidden" aria-live="polite">
        {active === 'custom' ? 'Custom selection' : `${COPY[active].short} plan selected`}
      </span>
    </div>
  );
}
