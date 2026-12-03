import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import { Badge, Button, Callout, EmptyState, Ref, Section, SourceChip } from '../../ui/index.ts';
import { displayBoard, videoFile, type DisplayData, type VideoData } from './displayData.ts';
import s from './Display.module.css';

const groups = [
  { id: 'flicker', title: 'The display flickers', video: 'display-flicker-cracked-joints', faultRows: [],
    tip: 'Compare both lines in the built-in display check.' },
  { id: 'blank-line', title: 'One line is blank or garbled', video: 'second-display-line-blank-ic5', faultRows: [7],
    tip: 'Compare the two lines during the all-on pattern. If the dots light during the test but normal text is missing, the issue can extend beyond the tube and its driver.' },
  { id: 'dim', title: 'The display looks dim', faultRows: [1, 8],
    tip: 'Compare the full- and half-brightness patterns. Check whether the whole display is dim or the brightness varies across the glass.' },
  { id: 'missing-segments', title: 'Dots, a character, or indicators are missing', faultRows: [2, 3, 4, 5, 6],
    tip: 'Use the all-on pattern to spot what is absent. A whole character points to its grid. The same dot missing in every character on a line points to a shared anode.' },
  { id: 'dark', title: 'Both lines are dark', faultRows: [0],
    tip: 'If the amplifier otherwise works, check whether the display responds to the all-on pattern.' },
] as const;

export function DisplayFaults({ data }: { data: DisplayData }) {
  const { data: video, loading } = useData<VideoData>(videoFile);
  const guideData = useData<{ journeys?: { id: string; title?: string }[] }>('synth/journeys');
  const guideList = guideData.data?.journeys ?? [];
  return (
    <Section id="faults" title="What do you see?" description="Compare the built-in test with what you see in normal use.">
      <Callout tone="danger" title="Unplug before opening the amplifier" actions={<Button to={links.safety()}>Safety first</Button>}>
        The chassis contains mains circuitry and power-supply capacitors that can stay charged after unplugging.
      </Callout>
      <div className={s.faults}>
        {groups.map((group) => {
          const videoId = 'video' in group ? group.video : undefined;
          const repair = video?.repairs?.find((item) => item.id === videoId);
          const time = repair?.timestamps?.[0]?.t;
          const videoUrl = video?.source?.url;
          const guideTerms: Record<string, RegExp> = {
            flicker: /flicker/i,
            'blank-line': /(?:second|bottom|lower|one).*?(?:line|row)|(?:line|row).*?blank/i,
            dim: /dim.*display|display.*dim/i,
            'missing-segments': /miss.*segment|segment.*miss/i,
            dark: /dark.*display|display.*dark/i,
          };
          const guide = guideList.find((item) => item.id === videoId || guideTerms[group.id]?.test(`${item.id} ${item.title ?? ''}`));
          return (
            <details className={s.disclosure} key={group.id} id={group.id}>
              <summary>{group.title}</summary>
              <div className={s.disclosureBody}>
                <p>{group.tip}{' '}
                  <SourceChip kind="derived" src={{ pdfPage: 20, manualPage: 18, bbox: [565, 1652, 1725, 185] }}
                    basis="Menu 6 describes what all-on, dimmer and lattice patterns reveal. Grid and anode connections come from the display tables on PDF pages 23–24." />
                </p>
                {repair && videoUrl && (
                  <div className={s.repair}>
                    <Badge tone="signal">Documented repair</Badge>
                    {group.id === 'blank-line' ? (
                      <p>In one DSP-A1, a damaged <Ref designator="IC5" board="FUNCTION" /> (<span className="mono">LC78213</span>) disturbed the shared serial bus. The lower line came back after the chip was removed. The repairer traced a shared chip-enable line to IC5 and the lower-line display driver.</p>
                    ) : <p>{repair.cause} Reflowing the joints stopped the flicker on the upper line. The blank lower line had a separate cause.</p>}
                    <SourceChip kind="external" url={time == null ? videoUrl : `${videoUrl}&t=${time}s`}
                      sourceTitle={video?.source?.title} basis={repair.corroboration} confidence={repair.confidence} />
                  </div>
                )}
                {videoId && !repair && !loading && <EmptyState compact title="The documented repair is unavailable" missing={[videoFile + '.json']} />}
                {group.faultRows.map((index) => {
                  const fault = data.faultGuide?.[index];
                  if (!fault) return null;
                  return (
                    <div key={fault.symptom} className={s.faultFinding}>
                      <strong>{fault.symptom}</strong> <SourceChip of={fault} />
                      {fault.likely?.length ? <ul>{fault.likely.map((cause) => <li key={cause}>{cause}</li>)}</ul> : null}
                    </div>
                  );
                })}
                <div className={s.toolbar}>
                  <Button to={links.diagMenu(6)}>DIAG display check</Button>
                  <Button to={links.guide(guide?.id)}>{guide ? 'Open repair guide' : 'Browse repair guides'}</Button>
                  {group.id === 'flicker' && <Button to={links.board(42, { board: displayBoard, ref: 'V901' })}>Find the tube on the board</Button>}
                  {group.id === 'blank-line' && <Button to={links.schematic(57, { board: 'FUNCTION', ref: 'IC5' })}>Find IC5 on the schematic</Button>}
                </div>
              </div>
            </details>
          );
        })}
      </div>
    </Section>
  );
}
