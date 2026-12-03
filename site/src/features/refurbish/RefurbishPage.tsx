import { useMemo } from 'react';
import { Link } from 'react-router';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import { useMarket } from '../../lib/settings.ts';
import { Callout, EmptyState, Page, PageHeader, Section, Skeleton, SourceChip } from '../../ui/index.ts';
import { BestValue, WhySection } from './Evidence.tsx';
import { CapacitorTables } from './Capacitors.tsx';
import { OrderOfWork } from './Order.tsx';
import { Planner } from './Planner.tsx';
import { Cleaning, Gaps, NotWorth, WearParts } from './Reference.tsx';
import { TierCards } from './Tiers.tsx';
import { activeTier, buildPlan, presetIds } from './model.ts';
import { useRefurbish } from './store.ts';
import type { RefurbData, UnitData, VideoData, TierId } from './types.ts';
import s from './Refurbish.module.css';

const JUMP: [string, string][] = [
  ['best-value', 'Best value'],
  ['why', 'Why it matters'],
  ['plans', 'Three plans'],
  ['planner', 'Plan and shopping list'],
  ['order', 'Order of work'],
  ['capacitors', 'Capacitors by board'],
  ['wear', 'Parts that wear'],
  ['cleaning', 'Cleaning'],
  ['not-worth', 'Not worth doing'],
  ['gaps', 'What we could not check'],
];

export function Component() {
  const res = useData<RefurbData>('research/refurbishment');
  const unit = useData<UnitData>('research/unit');
  const video = useData<VideoData>('research/video-bughunter');
  const market = useMarket();
  const rt = market === 'R' || market === 'T';
  const data = res.data;
  const model = useMemo(() => (data ? buildPlan(data, rt) : null), [data, rt]);
  const stored = useRefurbish((st) => st.selected);
  const owned = useRefurbish((st) => st.owned);
  const setSelected = useRefurbish((st) => st.setSelected);
  const toggleOwned = useRefurbish((st) => st.toggleOwned);

  const header = (
    <PageHeader
      crumbs={[{ label: 'Procedures' }, { label: 'Refurbish' }]}
      title="Refurbish it without overspending"
      lede="This amplifier is about 28 years old. Most of what it needs is cleaning, checking and a short list of parts that age badly. Pick how far you want to go; the task list, shopping list and time follow your choice."
    />
  );

  if (res.loading) {
    return (
      <Page width="wide">
        {header}
        <Skeleton lines={6} label="Loading the refurbishment research" />
      </Page>
    );
  }
  if (!data || !model) {
    return (
      <Page width="wide">
        {header}
        <EmptyState title="The refurbishment research is not available" missing={['data/research/refurbishment.json']}>
          Run <span className="mono">npm run data</span> once the research file exists. Nothing is shown in its place: no counts, prices or plans are guessed.
        </EmptyState>
      </Page>
    );
  }

  const known = new Set(model.tasks.map((t) => t.id));
  const selected = (stored ?? presetIds(model, 'essential')).filter((id) => known.has(id));
  const tier = activeTier(model, selected);
  const choose = (t: TierId) => setSelected(presetIds(model, t));
  const countMismatch = model.recommendedExpected != null && model.recommendedExpected !== model.recommendedCount;

  return (
    <Page width="wide">
      {header}
      <nav aria-label="On this page" className={s.jump} data-print="hide">
        {JUMP.map(([id, label]) => (
          <a key={id} href={`#${id}`}>
            {label}
          </a>
        ))}
      </nav>

      <Callout tone="info" title="About the prices.">
        Every price on this page is a snapshot from a US online retailer, in US dollars, for one-off quantities, without shipping, read on {data.searchedOn ?? 'a date the data does not record'}. Prices move, so each figure has a chip with the retailer and the date: open it, and check again before you order. Ranges that say “derived” are counted from the amplifier’s own parts list multiplied by those snapshot prices.
      </Callout>

      <Section id="best-value" title="Best value first">
        <BestValue data={data} model={model} video={video.data} />
      </Section>

      <Section id="why" title="Why this matters">
        <WhySection data={data} unit={unit.data} unitState={{ loading: unit.loading, missing: unit.missing }} />
      </Section>

      <Section id="plans" title="Three plans" aside="choose one, then adjust it below">
        <p className={s.lede}>
          Do <strong>Essential</strong> always. Do <strong>Recommended</strong> for a unit you will use every day. Do <strong>Full</strong> only if it shows wider capacitor trouble or you want one long session.{' '}
          <SourceChip kind="derived" confidence="medium" basis="The researcher’s reading of the arguments for and against a full recap (see “The argument” under Not worth doing)." />
        </p>
        <TierCards data={data} active={tier} onChoose={choose} />
      </Section>

      <Section id="planner" title="Plan your refurbishment" aside="saved in this browser">
        <Planner data={data} model={model} selected={selected} setSelected={setSelected} owned={owned} toggleOwned={toggleOwned} />
      </Section>

      <Section id="order" title="Order of work" description="Safe first power-up, then the work you ticked, then the idling-current re-set.">
        <OrderOfWork data={data} model={model} selected={selected} />
      </Section>

      <Section id="capacitors" title="Electrolytic capacitors, board by board" aside={`${model.totalFitted} fitted${rt ? ' (R/T unit)' : ''}`}>
        {countMismatch && (
          <Callout tone="warn" title="Check.">
            Counting by this page’s rule gives {model.recommendedCount} capacitors for the Recommended plan; the research says {model.recommendedExpected}. Trust the research figure until this is resolved.
          </Callout>
        )}
        <CapacitorTables data={data} model={model} />
      </Section>

      <Section id="wear" title="Other parts that wear">
        <WearParts data={data} />
      </Section>

      <Section id="cleaning" title="Cleaning">
        <Cleaning data={data} model={model} />
      </Section>

      <Section id="not-worth" title="What not to bother with">
        <NotWorth data={data} />
      </Section>

      <Section id="gaps" title="What we could not check">
        <Gaps data={data} model={model} />
      </Section>

      <p className={s.small}>
        Unofficial community rebuild. Not affiliated with Yamaha. For measurements and adjustments see <Link to={links.adjustments()}>Adjustments</Link>; for mains and stored-charge rules see <Link to={links.safety()}>Safety first</Link>.
      </p>
    </Page>
  );
}
