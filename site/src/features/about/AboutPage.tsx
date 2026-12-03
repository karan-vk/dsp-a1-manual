import { Link } from 'react-router';
import { useData } from '../../lib/data.ts';
import { AUTHOR_URL, NEW_ISSUE_CHOOSER_URL, REPO_URL } from '../../lib/links.github.ts';
import { Callout, Page, PageHeader, Section, SourceChip } from '../../ui/index.ts';
import s from './About.module.css';

const EXT_REL = 'noopener noreferrer nofollow';
const VIDEO_URL = 'https://www.youtube.com/watch?v=i4gIRO4OwXs';

interface Resource { title: string; url?: string; type?: string; what?: string; accessed?: string }
interface UnitFile { resources?: Resource[]; searchedOn?: string }

/** External pages the research used, minus the Yamaha documents and the video credited above. */
function communitySources(list: Resource[] | undefined): Resource[] {
  return (list ?? []).filter((r) => r.url && !r.url.includes('yamaha.com') && r.url !== VIDEO_URL);
}

export function Component() {
  const unit = useData<UnitFile>('research/unit');
  const sources = communitySources(unit.data?.resources);

  return (
    <Page>
      <PageHeader
        title="About and credits"
        eyebrow="Unofficial community rebuild"
        lede="This site is an unofficial community rebuild of the Yamaha DSP-A1 service manual. It is not affiliated with, endorsed by or sponsored by Yamaha Corporation. It is a reading and repair aid, not a replacement for the original document or for a qualified technician."
      />

      <Section id="manual" title="The service manual">
        <p className={s.p}>
          The Yamaha DSP-A1 service manual is Yamaha&rsquo;s copyrighted service documentation. Every schematic, board drawing,
          parts list and adjustment table here was transcribed from a 91-page scan of it, and every page of that scan can be
          opened under <Link to="/original">Original manual</Link> so you can check any value against the printed page. Yamaha
          names, model numbers and part numbers are used only to identify the equipment and its parts. No Yamaha logos are used.
        </p>
      </Section>

      <Section id="provenance" title="Where each fact comes from" description="Every value carries a source marker. Tap one to see the page or the reasoning behind it.">
        <ul className={s.kinds}>
          <li className={s.kind}>
            <SourceChip src={{ pdfPage: 61, manualPage: 73 }} what="Example manual source" />
            <p>Read from the service manual. Opens the scanned page with the area highlighted.</p>
          </li>
          <li className={s.kind}>
            <SourceChip kind="derived" of={{ kind: 'derived', basis: 'Worked out from one or more manual pages, with the reasoning shown.', confidence: 'medium' }} />
            <p>Worked out from the manual, for example a signal route traced across sheets or a reading compared with its neighbours. The popover shows the basis and a confidence.</p>
          </li>
          <li className={s.kind}>
            <SourceChip kind="general" of={{ kind: 'general', confidence: 'high' }} />
            <p>Standard electronics practice that is not specific to this amplifier, such as how to discharge a capacitor or use a dim-bulb tester.</p>
          </li>
          <li className={s.kind}>
            <SourceChip kind="external" of={{ kind: 'external', url: VIDEO_URL }} />
            <p>Outside research: owner reports, forum threads, reviews and repair videos. Each opens its source in a new tab. Treat these as one person&rsquo;s account.</p>
          </li>
        </ul>
      </Section>

      <Section id="credits" title="Credits">
        <p className={s.p}>
          Put together by <strong>Karan Vijayakumar</strong> (<a href={AUTHOR_URL} target="_blank" rel={EXT_REL}>@karan-vk</a>). The
          project lives on GitHub at{' '}
          <a href={REPO_URL} target="_blank" rel={EXT_REL}>karan-vk/dsp-a1-manual</a>.
        </p>
        <p className={s.p}>
          <strong>Found a problem?</strong> Please{' '}
          <a href={NEW_ISSUE_CHOOSER_URL} target="_blank" rel={EXT_REL}>open an issue</a>. A good report says which page it is on,
          what the site says, and what the scan shows (the page number and what is printed there).
        </p>
        <p className={s.p}>
          The extraction and the writing were done with AI agents, and independent verification passes then checked them against the
          scans. That catches a lot but not everything, so confirm any safety-critical value against the scan before you rely on it.
        </p>
        <p className={s.p}>
          The guided repair journeys are modelled on{' '}
          <a href={VIDEO_URL} target="_blank" rel={EXT_REL}>Servicing a Yamaha DSP-A1 Integrated Amplifier</a>{' '}
          by Bughunter on YouTube (2014). It walks through three faults on one unit: display joints, the memory back-up capacitor
          and the LC78213 tone and volume IC. Thanks to its author for showing the repair step by step.
        </p>
        <p className={s.p}>Owner reports, fault histories and background facts come from these community sources:</p>
        {sources.length > 0 ? (
          <ul className={s.list}>
            {sources.map((r) => (
              <li key={r.url}>
                <a href={r.url} target="_blank" rel={EXT_REL}>{r.title}</a>
                {r.what && <span className={s.what}>{r.what}</span>}
              </li>
            ))}
          </ul>
        ) : (
          <p className={s.small}>{unit.loading ? 'Loading the source list…' : 'The source list is not available offline yet.'}</p>
        )}
        {unit.data?.searchedOn && <p className={s.small}>Sources last checked {unit.data.searchedOn}.</p>}
      </Section>

      <Section id="verification" title="How it was checked">
        <ol className={s.steps}>
          <li><span><strong>Two-stage extraction.</strong> Each manual page was transcribed into structured data, then read again on its own and compared. Where the two disagreed, the scan was checked and the disagreement was recorded.</span></li>
          <li><span><strong>Overlay checks.</strong> Part markers on the board drawings and schematics were drawn over the scan and checked by eye, so a marker that misses its part shows up.</span></li>
          <li><span><strong>Adversarial review.</strong> Separate reviewers were asked to find mistakes, not confirm the work. The first review raised 33 findings and the second 31; all were applied, one of them in part. Safety findings from the second review are on the <Link to="/safety">Safety first</Link> page.</span></li>
          <li><span><strong>Labelled uncertainty.</strong> Where the manual disagrees with itself, or a value is unclear in the scan, the page says so and shows both readings.</span></li>
        </ol>
      </Section>

      <Section id="limits" title="Known limitations">
        <ul className={s.list}>
          <li>A third review is still being applied. Until it is, some guide and wizard steps may need stricter safety wording than they show.</li>
          <li>The scan is low resolution in places. Some small part numbers and values were read with care but may still be wrong: check the original page before you order a part.</li>
          <li>Market variants (U, C, R, T, A, B and G) differ in fuses, outlets and some parts. The market picker filters what it can, but not every difference is captured.</li>
          <li>Derived routes and measurements are reasoned, not measured on a real unit. Confidence is shown on each one.</li>
          <li>External reports describe individual units and may not apply to yours.</li>
        </ul>
        <Callout tone="danger" title="Mains voltage and stored charge">
          The DSP-A1 holds dangerous voltage inside even after it is unplugged. If you are not trained to work on live equipment,
          stay with the cover-on checks and take the unit to a qualified technician. Read <Link to="/safety">Safety first</Link>{' '}
          before you open it.
        </Callout>
      </Section>
    </Page>
  );
}
