import { Button, Callout, Card, Explain, Figure, Section, SourceChip, Steps } from '../../ui/index.ts';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import type { Leakage, Notice, OverviewData, RearData } from './data.ts';
import { MeasurementButton } from './Measurement.tsx';
import { AnchorTarget, CheckMark, DataNotice, FactText, PinButton, SpecsPage, electricalSource } from './Shared.tsx';
import s from './Specs.module.css';

export function Component() {
  const state = useData<OverviewData>('manual/overview');
  const rear = useData<RearData>('manual/rear-panels');
  const data = state.data;
  const warning = rear.data?.impedanceSelectorWarning;
  const critical = data?.toServicePersonnel?.find((entry) => entry.n === 1);

  return (
    <SpecsPage title="Safety notices" lede="Read the factory service warnings and the post-repair leakage test for 120 V models.">
      <AnchorTarget ready={Boolean(data)} />
      <Callout tone="danger" title="Mains voltage and stored charge" actions={<Button to={links.safety()}>Safety first</Button>}>
        Unplug the unit before working inside. The power supply can retain charge. Have a qualified technician verify that it is safe to touch.
        {' '}<SourceChip {...electricalSource} sourceTitle="OSHA · Electrical safety-related work practices" />
      </Callout>
      {data ? <>
        {critical && <Section title={critical.title ?? 'Critical components'} id="critical-components">
          <Card><NoticeText notice={critical} /></Card>
          <PinButton label="Critical components notice" target="/specs/notices#critical-components" />
        </Section>}
        {data.leakageTest ? <LeakageTest test={data.leakageTest} /> :
          <DataNotice state={state} file="overview" title="Leakage test procedure" />}
        <Section title="Important notice on the cover" id="important-notice" actions={<SourceChip src={data.importantNoticeSrc} />}>
          {data.importantNotice?.length ? <ol className={s.noticeList}>
            {data.importantNotice.map((notice) => (
              <li key={notice.n ?? notice.text}><Card>
                {notice.heading && <h3>{notice.heading}</h3>}
                <NoticeText notice={notice} />
              </Card></li>
            ))}
          </ol> : <DataNotice state={state} file="overview" title="Cover notices" />}
        </Section>
        {data.chemicalNotice && <Section title="Lead solder and chemical exposure" id="chemical-notice"
          actions={<SourceChip src={data.chemicalNotice.src} />}>
          <div className={s.stack}>{data.chemicalNotice.paragraphs?.map((paragraph) => (
            <Card key={paragraph.text}><FactText fact={paragraph} /></Card>
          ))}</div>
        </Section>}
      </> : <DataNotice state={state} file="overview" title="Service notices" />}
      {warning && <Section title="Impedance selector" id="selector-warning">
        <Callout tone="warn" title="Turn the power off first"><FactText fact={warning} /></Callout>
        <Button to="/specs/rear#impedance">View the rear labels</Button>
      </Section>}
    </SpecsPage>
  );
}

function NoticeText({ notice }: { notice: Notice }) {
  const text = { ...notice, kind: undefined };
  if (notice.n !== 2 || notice.heading !== 'WARNING') return <FactText fact={text} />;
  return <>
    <FactText fact={text} />
    <CheckMark fact={{ uncertain: true, src: { pdfPage: 61 },
      note: 'An earlier project estimate of ±60–70 V has been withdrawn. The schematics print about +47.7/−47.6 V at the main, center and rear output stages and +27.2/−27.3 V for front effect; these are printed operating points, not maximum rail voltages. The maximum rail voltage and the selector’s effect were not verified.' }} />
    <div className={s.actions}><SourceChip src={{ pdfPage: 61 }} what="Main, center and rear amplifier" />
      <SourceChip src={{ pdfPage: 60 }} what="Front-effect amplifier" /></div>
  </>;
}

const leakageSteps: Record<number, string> = {
  1: 'Reassemble the amplifier',
  2: 'Set it on an insulating table',
  3: 'Connect the amplifier to mains',
  4: 'Test exposed metal surfaces',
  5: 'Check the reading against the limit',
  6: 'Repeat with the supply polarity reversed',
  7: 'Decide whether the amplifier can return to service',
};

function LeakageTest({ test }: { test: Leakage }) {
  const max = test.test?.maxLeakage_mA;
  const limit = test.limits?.find((item) => item.what === 'leakage current (maximum)');
  return (
    <Section title="Leakage current test" id="leakage-test" actions={<SourceChip src={test.src} />}>
      <Callout tone="danger" title="Live test · qualified technicians only">
        The factory procedure is for 120 V models. The amplifier is connected to mains during the test.
        Use a suitable AC leakage tester and follow the applicable test method for the unit.
        {' '}<SourceChip src={test.src} />
        {' '}<SourceChip kind="external" url="https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.334"
          sourceTitle="OSHA · Testing equipment and qualification" />
      </Callout>
      {test.appliesTo && <p>{test.appliesTo} <SourceChip of={test.appliesToSrc} /></p>}
      <Explain beginner="After a repair, this test checks whether current can leak from the supply to a metal surface someone could touch."
        technician={test.technician} text={test.text}
        source={{ kind: 'derived', src: test.src, basis: 'Purpose and test setup in the manual’s leakage-current measurement section.', confidence: 'high' }} />
      <div className={s.twoCol}>
        <Card>
          <h3>Factory test limits</h3>
          <dl className={s.facts}>{test.limits?.map((entry) => <div key={entry.what}>
            <dt>{entry.what}</dt><dd className="mono">{entry.plainValue ?? entry.value} <SourceChip src={entry.src} /></dd>
          </div>)}</dl>
          {max != null && <MeasurementButton record={{ node: 'specs:leakage-current', label: 'Leakage current',
            expected: { max, unit: 'mA', text: `≤ ${max} mA` }, unit: 'mA',
            src: limit?.src ?? test.src, url: '/specs/notices#leakage-test' }} />}
          <PinButton label="120 V leakage current test" kind="step" target="/specs/notices#leakage-test" />
        </Card>
        {test.figure && <Figure page={test.src.pdfPage} bbox={test.figure.bbox}
          alt={test.figure.description ?? 'Factory leakage tester setup'} caption="Factory test setup" />}
      </div>
      {test.steps?.length ? <Steps id="specs-leakage" checkable toolbar steps={test.steps.map((step) => ({
        id: `leakage-${step.n}`, title: leakageSteps[step.n] ?? step.plain ?? `Step ${step.n}`, hazard: step.n >= 3 && step.n <= 6,
        body: <>{step.plain} <SourceChip of={{ ...step, src: test.src }} /></>,
      }))} /> : <DataNotice state={{ loading: false, missing: true, data: undefined, error: undefined }}
        file="overview" title="Leakage test steps" />}
    </Section>
  );
}
