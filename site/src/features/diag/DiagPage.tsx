import { Link, useParams, useSearchParams } from 'react-router';
import { ShieldAlert } from 'lucide-react';
import { links } from '../../lib/links.ts';
import { Badge, Button, Callout, EmptyState, Explain, Page, PageHeader, Section, Skeleton, SourceChip, Steps } from '../../ui/index.ts';
import { Decoders } from './Decoders.tsx';
import { EnterDiag } from './EnterDiag.tsx';
import { MenuGuide } from './MenuGuide.tsx';
import { useDiag, prov } from './model.ts';
import { useSim } from './sim.ts';
import { Simulator } from './Simulator.tsx';
import type { DiagData } from './types.ts';
import s from './Diag.module.css';

export function Component() {
  const { menu } = useParams();
  const [sp] = useSearchParams();
  const { data, loading, missing, error } = useDiag();
  const menuNo = menu && /^\d+$/.test(menu) ? Number(menu) : undefined;
  const subName = sp.get('sub') ?? undefined;

  return (
    <Page width="wide">
      <PageHeader
        crumbs={[{ label: 'Diagnose' }, { label: 'DIAG mode' }]}
        title="DIAG mode"
        lede="The amplifier has a built-in self-test. It reroutes the sound through its chips one group at a time, shows its own measurements, and remembers why it last shut itself off. Practise the keys here first, then use the same steps on the real unit."
        actions={
          <>
            <Button to={links.protection()} variant="secondary" icon={<ShieldAlert />}>Protection messages</Button>
            <SourceChip src={{ pdfPage: 11 }} what="DIAG section" >manual pp.9–21</SourceChip>
          </>
        }
      />
      {loading && <Skeleton lines={6} label="Loading the DIAG data" />}
      {missing && <EmptyState title="DIAG data is not available yet" missing={['data/manual/diag.json']} />}
      {error && !missing && <EmptyState title="The DIAG data could not be read" missing={['data/manual/diag.json']} />}
      {data && <Loaded key={`${menuNo ?? ''}|${subName ?? ''}`} diag={data} menuNo={menuNo} subName={subName} />}
    </Page>
  );
}

function Loaded({ diag, menuNo, subName }: { diag: DiagData; menuNo?: number; subName?: string }) {
  const startMenu = menuNo && diag.menus?.some((m) => m.no === menuNo) ? menuNo : undefined;
  const startSubIdx = startMenu ? Math.max(0, diag.menus?.find((m) => m.no === startMenu)?.subMenus?.findIndex((x) => x.name.toLowerCase() === (subName ?? '').toLowerCase()) ?? 0) : 0;
  const sim = useSim(diag, { menu: startMenu, sub: startSubIdx, inDiag: !!startMenu });
  const guideMenu = sim.menu ?? diag.menus?.[0];
  const cautions = diag.cautions ?? [];
  const usage = diag.usage;

  return (
    <>
      <nav className={s.jump} aria-label="On this page">
        <a href="#enter">Get in</a>
        <a href="#simulator">Simulator</a>
        <a href="#guide">Menu guide</a>
        <a href="#decoders">Decoders</a>
        <a href="#narrow">Narrow it down</a>
        <a href="#doubts">Doubts</a>
      </nav>

      <Section id="enter" title="1 · How to enter DIAG" aside={<SourceChip of={diag.start} what="starting DIAG" />}>
        <EnterDiag diag={diag} />
      </Section>

      <Section id="simulator" title="2 · Practise it" description="The display text is copied from the manual’s drawings. Only the keys the manual names are used. Where the manual is silent, the simulator says so instead of guessing.">
        <Simulator diag={diag} sim={sim} />
        {diag.cancel && diag.cancel.length > 1 && (
          <div className={s.cancel}>
            <h3>Leaving DIAG</h3>
            <ol>
              {diag.cancel.filter((c) => c.no).map((c) => (
                <li key={c.no}>{c.plain ?? c.text} <SourceChip of={c} /></li>
              ))}
            </ol>
            {cautions[0] && (
              <Callout tone="warn" title="Before you leave: check menu 8 (PRESET)">
                {cautions[0].plain ?? cautions[0].text} <SourceChip of={cautions[0]} />
              </Callout>
            )}
          </div>
        )}
      </Section>

      {guideMenu && (
        <Section id="guide" title={`3 · About menu ${guideMenu.no}`} description="Follows the menu you are on in the simulator. Pick another menu there, or here:">
          <nav className={s.menuChips} aria-label="Choose a menu to read about">
            {(diag.menus ?? []).map((m) => (
              <button key={m.no} type="button" className={m.no === guideMenu.no ? s.chipOn : s.chip} aria-pressed={m.no === guideMenu.no} onClick={() => sim.goto(m.no, 0)}>
                {m.no}. {m.name}
              </button>
            ))}
          </nav>
          <MenuGuide diag={diag} menu={guideMenu} activeSub={sim.s.menu === guideMenu.no ? sim.s.sub : 0} />
        </Section>
      )}

      <Section id="decoders" title="4 · Decoders" description="Type in what the display shows. Nothing is sent anywhere; this runs in your browser.">
        <Decoders diag={diag} />
      </Section>

      {usage && (
        <Section id="narrow" title="5 · Using DIAG to narrow down a fault" aside={<SourceChip of={usage} what="fault-splitting guide" />}>
          {usage.principle && <p className={s.lead}>{usage.principle}</p>}
          {usage.steps && (
            <Steps
              id="diag-narrow"
              steps={usage.steps.map((st) => ({
                id: `s${st.step}`,
                title: st.title,
                body: (
                  <div className={s.stepBody}>
                    {st.do && <p><strong>Do:</strong> {st.do}</p>}
                    {st.result && <p><strong>Then:</strong> {st.result}</p>}
                    {st.menus && st.menus.length > 0 && (
                      <p className={s.dim}>Menus: {st.menus.map((n) => <Link key={n} to={links.diagMenu(n)} className="mono">{n} </Link>)}</p>
                    )}
                    {st.points && st.points.length > 0 && <p className={s.dim}>Points to: {st.points.join('; ')}.</p>}
                  </div>
                ),
              }))}
            />
          )}
          {usage.undetectable?.text && (
            <Callout tone="info" title="What DIAG cannot test">
              {usage.undetectable.text} <SourceChip of={usage.undetectable} />
            </Callout>
          )}
          {diag.troubleCauses && (
            <div className={s.guideBlock}>
              <h3>The manual’s own trouble table</h3>
              <ul className={s.troubleList}>
                {diag.troubleCauses.map((t) => (
                  <li key={t.symptom}>
                    <strong>{t.plainSymptom ?? t.symptom}</strong> <SourceChip of={t} />
                    <ul>
                      {(t.causes ?? []).map((c) => (
                        <li key={c.title}>
                          {c.title}: {c.plain ?? c.check}{' '}
                          {c.menus?.map((n) => <Link key={n} to={links.diagMenu(n)} className={s.menuTag}>menu {n}</Link>)}
                        </li>
                      ))}
                    </ul>
                  </li>
                ))}
              </ul>
            </div>
          )}
          <Explain plain={diag.generalConditions?.plain} text={diag.generalConditions?.text} source={prov(diag.generalConditions, diag.generalConditions?.explainKind)} />
        </Section>
      )}

      {(diag.openDoubts?.length ?? 0) > 0 && (
        <Section id="doubts" title="6 · Where the manual is unclear" description="Read these before you trust a detail. Each one is a place the printed manual is ambiguous or inconsistent.">
          <ul className={s.doubts}>
            {diag.openDoubts?.map((d) => (
              <li key={d.where + d.doubt.slice(0, 20)}>
                <Badge tone="warn">check</Badge> <strong>{d.where}.</strong> {d.doubt} <SourceChip of={d} />
              </li>
            ))}
          </ul>
          {(diag.manualTypos?.length ?? 0) > 0 && (
            <details className={s.hexDetails}>
              <summary>Misprints in the manual and how they were read</summary>
              <ul className={s.plainList}>
                {diag.manualTypos?.map((t) => (
                  <li key={t.printed}>
                    printed <code className={s.chipCode}>{t.printed}</code> → read <code className={s.chipCode}>{t.read}</code> {t.where && <span className={s.dim}>({t.where})</span>} <SourceChip of={t} />
                  </li>
                ))}
              </ul>
            </details>
          )}
        </Section>
      )}
    </>
  );
}
