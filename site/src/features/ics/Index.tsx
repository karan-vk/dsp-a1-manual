import { ArrowRight, Package } from 'lucide-react';
import { Link } from 'react-router';
import { links } from '../../lib/links.ts';
import { Button, EmptyState, Page, PageHeader, Section, Skeleton, SourceChip } from '../../ui/index.ts';
import { shortRoles, useChips } from './data.ts';
import s from './Ics.module.css';

export function Component() {
  const { chips, loading, unavailable, signalChain } = useChips();
  return (
    <Page>
      <PageHeader
        crumbs={[{ label: 'Reference' }, { label: 'IC pinouts' }]}
        title="IC pinouts"
        lede="Find a chip by its number or its job. Open it to identify pins, compare voltages, and trace connections."
        actions={<Button to={links.ic('semiconductors')} icon={<Package />}>Semiconductor outlines</Button>}
      />
      {loading && <Skeleton lines={4} label="Loading IC pinouts" />}
      {!loading && unavailable.length > 0 && (
        <EmptyState compact title={chips.length ? 'Part of the IC index is unavailable' : 'IC data is unavailable'} missing={unavailable.map((name) => `data/${name}.json`)} />
      )}
      {chips.length > 0 && (
        <Section title="Chips with pin tables" aside={`${chips.length} ICs`}>
          <ul className={s.chipGrid}>
            {chips.map((chip) => (
              <li key={chip.id} className={s.indexCard}>
                <div className={s.indexMeta}>
                  <span className="label">{chip.board} · {chip.ref}</span>
                  {chip.package?.type && <span className="mono">{chip.package.type}{chip.package.pinCount ? ` · ${chip.package.pinCount}` : ''}</span>}
                </div>
                <h3><Link to={links.ic(chip.id)} className={s.indexLink}>{chip.partNumber}<ArrowRight size={17} aria-hidden="true" /></Link></h3>
                <p>{shortRoles[chip.id] ?? chip.role?.beginner ?? chip.title}</p>
                <div className={s.actions}>
                  <SourceChip of={{ ...chip.role, src: chip.headingSrc }} />
                  <SourceChip src={chip.headingSrc ?? chip.src} what={chip.partNumber} />
                </div>
              </li>
            ))}
          </ul>
        </Section>
      )}
      {!!signalChain?.audio?.length && (
        <Section title="How the digital sound chips fit together" aside={<SourceChip of={signalChain} />}>
          <ol className={s.chain}>
            {signalChain.audio.map((stage) => {
              const chip = chips.find((item) => item.id === stage.ic);
              return (
                <li key={stage.step}>
                  {chip && <Link className={s.circuitLink} to={links.ic(chip.id)}>{chip.partNumber}</Link>}
                  <p>{stage.text}</p>
                </li>
              );
            })}
          </ol>
        </Section>
      )}
    </Page>
  );
}
