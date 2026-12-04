/*
 * Static SVG silhouette poster for <PartPreview /> (main chunk, zero three.js).
 * Drawn immediately before 3D loads and kept as the permanent fallback when WebGL is
 * unavailable, blocked by reduced motion / saveData, or not yet activated.
 */
import type { ResolvedPackage } from './types.ts';

function LeadTicks({ xs, labels, yTop, yBot }: { xs: number[]; labels?: string[]; yTop: number; yBot: number }) {
  return (
    <g>
      {xs.map((x, i) => (
        <g key={i}>
          <line x1={x} y1={yTop} x2={x} y2={yBot} stroke="var(--text-3)" strokeWidth="2.4" strokeLinecap="round" />
          {labels?.[i] && (
            <text
              x={x}
              y={yBot + 14}
              textAnchor="middle"
              fill="var(--accent)"
              fontFamily="var(--font-mono)"
              fontSize="10.5"
              fontWeight="600"
            >
              {labels[i]}
            </text>
          )}
        </g>
      ))}
    </g>
  );
}

function SilhouetteShape({ spec }: { spec: ResolvedPackage }) {
  const leads = spec.leads?.map((l) => l.short);
  const label = spec.marking.slice(0, 14);

  switch (spec.packageId) {
    case 'resistor-axial-carbon':
    case 'resistor-axial-fp':
    case 'resistor-axial-fusible':
    case 'resistor-axial-mox':
    case 'resistor-axial-metal-film':
      return (
        <g>
          <path d="M52 98 L52 56 Q52 48 60 48 L72 48" fill="none" stroke="var(--text-3)" strokeWidth="2.4" strokeLinecap="round" />
          <path d="M188 98 L188 56 Q188 48 180 48 L168 48" fill="none" stroke="var(--text-3)" strokeWidth="2.4" strokeLinecap="round" />
          <rect x="72" y="34" width="96" height="28" rx="11" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <rect x="90" y="35" width="7" height="26" fill="var(--accent)" opacity="0.85" />
          <rect x="106" y="35" width="7" height="26" fill="var(--signal)" opacity="0.85" />
          <rect x="122" y="35" width="7" height="26" fill="var(--text-2)" opacity="0.7" />
          <rect x="144" y="35" width="6" height="26" fill="var(--accent)" opacity="0.55" />
          <text x="120" y="84" textAnchor="middle" fill="var(--text-3)" fontFamily="var(--font-mono)" fontSize="11">{label}</text>
        </g>
      );

    case 'resistor-ceramic-ww':
    case 'resistor-ceramic-dual': {
      const dual = spec.packageId === 'resistor-ceramic-dual';
      return (
        <g>
          <rect x="64" y="28" width="112" height="44" rx="4" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <text x="120" y="54" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="11">{label}</text>
          <LeadTicks
            xs={dual ? [84, 120, 156] : [80, 160]}
            labels={dual ? ['E1', 'COM', 'E2'] : undefined}
            yTop={72}
            yBot={102}
          />
        </g>
      );
    }

    case 'resistor-chip':
    case 'cap-mlcc-chip':
      return (
        <g>
          <rect x="72" y="42" width="96" height="44" rx="4" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <rect x="72" y="42" width="16" height="44" rx="3" fill="var(--text-3)" opacity="0.45" />
          <rect x="152" y="42" width="16" height="44" rx="3" fill="var(--text-3)" opacity="0.45" />
          <text x="120" y="68" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="12">{label}</text>
        </g>
      );

    case 'cap-el-radial':
    case 'cap-el-snapin':
    case 'cap-el-bipolar': {
      const bipolar = spec.packageId === 'cap-el-bipolar';
      return (
        <g>
          <rect x="82" y="22" width="76" height="64" rx="8" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <ellipse cx="120" cy="24" rx="38" ry="6" fill="var(--surface)" stroke="var(--line-strong)" strokeWidth="1.4" />
          {!bipolar && <rect x="138" y="24" width="16" height="60" rx="3" fill="var(--accent)" opacity="0.28" />}
          {!bipolar && (
            <text x="146" y="58" textAnchor="middle" fill="var(--accent)" fontFamily="var(--font-mono)" fontSize="13" fontWeight="700">−</text>
          )}
          <text x={bipolar ? 120 : 110} y="58" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10.5">{label}</text>
          <line x1="102" y1="86" x2="102" y2="112" stroke="var(--text-3)" strokeWidth="2.4" strokeLinecap="round" />
          <line x1="138" y1="86" x2="138" y2={bipolar ? 112 : 104} stroke="var(--text-3)" strokeWidth="2.4" strokeLinecap="round" />
          {!bipolar && (
            <>
              <text x="102" y="124" textAnchor="middle" fill="var(--accent)" fontFamily="var(--font-mono)" fontSize="11" fontWeight="600">+</text>
              <text x="138" y="120" textAnchor="middle" fill="var(--signal)" fontFamily="var(--font-mono)" fontSize="11" fontWeight="600">−</text>
            </>
          )}
        </g>
      );
    }

    case 'cap-el-coin':
      return (
        <g>
          <ellipse cx="120" cy="54" rx="46" ry="20" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <text x="120" y="58" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10.5">{label}</text>
          <LeadTicks xs={[96, 144]} labels={['+', '−']} yTop={74} yBot={102} />
        </g>
      );

    case 'cap-film-box':
    case 'cap-film-dipped':
    case 'cap-mica':
      return (
        <g>
          <rect x="80" y="28" width="80" height="52" rx={spec.packageId === 'cap-film-box' ? 4 : 18} fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <text x="120" y="58" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="11">{label}</text>
          <LeadTicks xs={[96, 144]} yTop={80} yBot={108} />
        </g>
      );

    case 'cap-ceramic-disc':
    case 'cap-ceramic-safety':
    case 'posistor-disc':
      return (
        <g>
          <circle cx="120" cy="52" r="28" fill="var(--surface-2)" stroke={spec.packageId === 'cap-ceramic-safety' ? 'var(--signal)' : 'var(--line-strong)'} strokeWidth="1.8" />
          <text x="120" y="56" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10.5">{label}</text>
          <LeadTicks xs={[104, 136]} yTop={79} yBot={108} />
        </g>
      );

    case 'cap-ceramic-tubular':
      return (
        <g>
          <line x1="60" y1="60" x2="180" y2="60" stroke="var(--text-3)" strokeWidth="2.2" />
          <rect x="86" y="48" width="68" height="24" rx="10" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <text x="120" y="64" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10.5">{label}</text>
        </g>
      );

    case 'semi-to92':
    case 'semi-to92-mod':
      return (
        <g>
          <path d="M92 34 Q120 18 148 34 L148 74 L92 74 Z" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <text x="120" y="58" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10">{label}</text>
          <LeadTicks xs={[98, 120, 142]} labels={leads ?? ['E', 'C', 'B']} yTop={74} yBot={106} />
        </g>
      );

    case 'semi-sot23':
      return (
        <g>
          <rect x="84" y="42" width="72" height="40" rx="4" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <rect x="114" y="26" width="12" height="16" fill="var(--text-3)" opacity="0.6" />
          <rect x="92" y="82" width="12" height="16" fill="var(--text-3)" opacity="0.6" />
          <rect x="136" y="82" width="12" height="16" fill="var(--text-3)" opacity="0.6" />
          <text x="120" y="66" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10">{label}</text>
          <text x="120" y="21" textAnchor="middle" fill="var(--accent)" fontFamily="var(--font-mono)" fontSize="10.5" fontWeight="600">{leads?.[2] ?? 'C'}</text>
          <text x="98" y="112" textAnchor="middle" fill="var(--accent)" fontFamily="var(--font-mono)" fontSize="10.5" fontWeight="600">{leads?.[0] ?? 'B'}</text>
          <text x="142" y="112" textAnchor="middle" fill="var(--accent)" fontFamily="var(--font-mono)" fontSize="10.5" fontWeight="600">{leads?.[1] ?? 'E'}</text>
        </g>
      );

    case 'semi-sc71':
    case 'semi-to126':
      return (
        <g>
          <rect x="86" y="22" width="68" height="54" rx="3" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          {spec.packageId === 'semi-to126' && <circle cx="120" cy="36" r="7" fill="var(--surface)" stroke="var(--line-strong)" strokeWidth="1.4" />}
          <text x="120" y="62" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10">{label}</text>
          <LeadTicks xs={[96, 120, 144]} labels={leads ?? ['E', 'C', 'B']} yTop={76} yBot={106} />
        </g>
      );

    case 'semi-to220':
    case 'semi-to220f':
    case 'semi-to220f-4':
    case 'semi-to3p':
    case 'semi-to3pl':
    case 'semi-mt200': {
      const is4 = spec.packageId === 'semi-to220f-4';
      const isWide = spec.packageId === 'semi-mt200' || spec.packageId === 'semi-to3pl' || spec.packageId === 'semi-to3p';
      const bx = isWide ? 74 : 84;
      const bw = isWide ? 92 : 72;
      const xs = is4 ? [87, 109, 131, 153] : [92, 120, 148];
      return (
        <g>
          <rect x={bx} y="16" width={bw} height="22" rx="3" fill={spec.exposedTab ? 'var(--surface-3)' : 'var(--surface-2)'} stroke="var(--line-strong)" strokeWidth="1.5" />
          {spec.packageId === 'semi-mt200' ? (
            <>
              <circle cx="96" cy="27" r="5" fill="var(--surface)" stroke="var(--line-strong)" strokeWidth="1.4" />
              <circle cx="144" cy="27" r="5" fill="var(--surface)" stroke="var(--line-strong)" strokeWidth="1.4" />
            </>
          ) : (
            <circle cx="120" cy="27" r="6" fill="var(--surface)" stroke="var(--line-strong)" strokeWidth="1.4" />
          )}
          <rect x={bx} y="38" width={bw} height="38" rx="3" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <text x="120" y="61" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10">{label}</text>
          <LeadTicks xs={xs} labels={leads ?? (is4 ? ['1', '2', '3', '4'] : ['B', 'C', 'E'])} yTop={76} yBot={104} />
        </g>
      );
    }

    case 'diode-do35':
    case 'diode-do41':
    case 'diode-sod323':
      return (
        <g>
          <line x1="48" y1="60" x2="192" y2="60" stroke="var(--text-3)" strokeWidth="2.4" strokeLinecap="round" />
          <rect x="80" y="44" width="80" height="32" rx="6" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <rect x="138" y="45" width="11" height="30" fill="var(--accent)" />
          <text x="60" y="92" textAnchor="middle" fill="var(--text-3)" fontFamily="var(--font-mono)" fontSize="10.5">A</text>
          <text x="180" y="92" textAnchor="middle" fill="var(--accent)" fontFamily="var(--font-mono)" fontSize="10.5" fontWeight="600">K (band)</text>
          <text x="112" y="64" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="9.5">{label.slice(0, 8)}</text>
        </g>
      );

    case 'diode-bridge-dip4':
      return (
        <g>
          <polygon points="78,34 166,34 166,78 78,78 70,70 70,42" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <text x="120" y="60" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10.5">{label}</text>
          <LeadTicks xs={[88, 152]} labels={['~', '+ / −']} yTop={78} yBot={104} />
        </g>
      );

    case 'diode-bridge-sip4':
      return (
        <g>
          <polygon points="82,24 170,24 170,74 70,74 70,36" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <circle cx="120" cy="38" r="6" fill="var(--surface)" stroke="var(--line-strong)" strokeWidth="1.4" />
          <text x="120" y="62" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10">{label}</text>
          <LeadTicks xs={[84, 108, 132, 156]} labels={['+', '~', '~', '−']} yTop={74} yBot={104} />
        </g>
      );

    case 'ic-sip': {
      const n = Math.min(10, Math.max(4, spec.pinCount ?? 8));
      const xs = Array.from({ length: n }, (_, i) => 66 + (i * 108) / Math.max(1, n - 1));
      return (
        <g>
          <rect x="58" y="30" width="124" height="42" rx="4" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <circle cx="70" cy="60" r="3.5" fill="var(--accent)" />
          <text x="122" y="55" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10.5">{label}</text>
          <LeadTicks xs={xs} yTop={72} yBot={102} />
          <text x="66" y="116" textAnchor="middle" fill="var(--accent)" fontFamily="var(--font-mono)" fontSize="10" fontWeight="600">1</text>
          <text x="174" y="116" textAnchor="middle" fill="var(--text-3)" fontFamily="var(--font-mono)" fontSize="10">{spec.pinCount ?? n}</text>
        </g>
      );
    }

    case 'ic-dip':
    case 'ic-sop': {
      const pins = spec.pinCount ?? 16;
      const shown = Math.min(8, Math.max(4, Math.round(pins / 2)));
      const xs = Array.from({ length: shown }, (_, i) => 66 + (i * 108) / Math.max(1, shown - 1));
      return (
        <g>
          {xs.map((x, i) => (
            <g key={i}>
              <line x1={x} y1="24" x2={x} y2="38" stroke="var(--text-3)" strokeWidth="2.2" />
              <line x1={x} y1="84" x2={x} y2="98" stroke="var(--text-3)" strokeWidth="2.2" />
            </g>
          ))}
          <rect x="56" y="38" width="128" height="46" rx="4" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <path d="M56 54 A7 7 0 0 1 56 68" fill="none" stroke="var(--accent)" strokeWidth="1.8" />
          <circle cx="68" cy="73" r="3.2" fill="var(--accent)" />
          <text x="122" y="65" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10.5">{label}</text>
          <text x="66" y="112" textAnchor="middle" fill="var(--accent)" fontFamily="var(--font-mono)" fontSize="10" fontWeight="600">Pin 1</text>
          <text x="66" y="19" textAnchor="middle" fill="var(--text-3)" fontFamily="var(--font-mono)" fontSize="10">{pins}</text>
        </g>
      );
    }

    case 'ic-qfp': {
      const pins = spec.pinCount ?? 80;
      const ticks = [96, 108, 120, 132, 144];
      return (
        <g>
          {ticks.map((t, i) => (
            <g key={i}>
              <line x1={t} y1="22" x2={t} y2="32" stroke="var(--text-3)" strokeWidth="1.8" />
              <line x1={t} y1="92" x2={t} y2="102" stroke="var(--text-3)" strokeWidth="1.8" />
              <line x1="76" y1={t - 58} x2="86" y2={t - 58} stroke="var(--text-3)" strokeWidth="1.8" />
              <line x1="154" y1={t - 58} x2="164" y2={t - 58} stroke="var(--text-3)" strokeWidth="1.8" />
            </g>
          ))}
          <rect x="86" y="32" width="68" height="60" rx="4" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <circle cx="96" cy="82" r="3.5" fill="var(--accent)" />
          <text x="120" y="65" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="9.5">{label.slice(0, 10)}</text>
          <text x="90" y="116" textAnchor="middle" fill="var(--accent)" fontFamily="var(--font-mono)" fontSize="10" fontWeight="600">Pin 1 ({pins}p)</text>
        </g>
      );
    }

    case 'fuse-glass-5x20':
      return (
        <g>
          <rect x="54" y="44" width="132" height="34" rx="6" fill="var(--surface)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <rect x="54" y="44" width="26" height="34" rx="4" fill="var(--surface-3)" stroke="var(--line-strong)" strokeWidth="1.5" />
          <rect x="160" y="44" width="26" height="34" rx="4" fill="var(--surface-3)" stroke="var(--line-strong)" strokeWidth="1.5" />
          <line x1="80" y1="61" x2="160" y2="61" stroke="var(--accent)" strokeWidth="1.8" strokeDasharray={spec.slowBlow ? '4 2' : undefined} />
          <text x="120" y="96" textAnchor="middle" fill="var(--text-3)" fontFamily="var(--font-mono)" fontSize="10.5">{label}</text>
        </g>
      );

    case 'relay-pcb':
      return (
        <g>
          <rect x="64" y="24" width="112" height="58" rx="5" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <text x="120" y="56" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10.5">{label}</text>
          <LeadTicks xs={[80, 112, 144, 160]} yTop={82} yBot={106} />
        </g>
      );

    case 'crystal-hc49':
      return (
        <g>
          <rect x="78" y="30" width="84" height="44" rx="18" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <rect x="72" y="70" width="96" height="8" rx="3" fill="var(--surface-3)" stroke="var(--line-strong)" strokeWidth="1.4" />
          <text x="120" y="56" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10">{label}</text>
          <LeadTicks xs={[100, 140]} yTop={78} yBot={106} />
        </g>
      );

    case 'resonator-ceramic':
      return (
        <g>
          <rect x="78" y="30" width="84" height="46" rx="14" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <text x="120" y="57" textAnchor="middle" fill="var(--text)" fontFamily="var(--font-mono)" fontSize="10">{label}</text>
          <LeadTicks xs={[96, 120, 144]} labels={['In', 'GND', 'Out']} yTop={76} yBot={104} />
        </g>
      );

    case 'trimmer-pot':
    case 'pot-rotary':
      return (
        <g>
          <circle cx="120" cy="54" r="28" fill="var(--surface-2)" stroke="var(--line-strong)" strokeWidth="1.6" />
          <circle cx="120" cy="54" r="12" fill="var(--surface)" stroke="var(--accent)" strokeWidth="1.6" />
          <line x1="112" y1="54" x2="128" y2="54" stroke="var(--accent)" strokeWidth="2" />
          <LeadTicks xs={[96, 120, 144]} yTop={82} yBot={106} />
        </g>
      );

    case 'coil-air':
    case 'coil-inductor':
      return (
        <g>
          <path d="M66 64 C66 40 84 40 84 64 C84 40 102 40 102 64 C102 40 120 40 120 64 C120 40 138 40 138 64 C138 40 156 40 156 64 C156 40 174 40 174 64" fill="none" stroke="var(--accent)" strokeWidth="2.4" strokeLinecap="round" />
          <LeadTicks xs={[66, 174]} yTop={64} yBot={96} />
          <text x="120" y="106" textAnchor="middle" fill="var(--text-3)" fontFamily="var(--font-mono)" fontSize="10.5">{label}</text>
        </g>
      );
  }
}

export function PartPoster({ spec }: { spec: ResolvedPackage }) {
  return (
    <svg
      viewBox="0 0 240 132"
      width="100%"
      height="100%"
      role="img"
      aria-label={`Outline silhouette of ${spec.caption}`}
      style={{ display: 'block', width: '100%', height: '100%' }}
    >
      <SilhouetteShape spec={spec} />
    </svg>
  );
}
