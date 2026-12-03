import type { Block, CuratedPath, Edge, Graph } from './model.ts';

export const modes = [
  ['bypass', 'Effect off / main bypass'],
  ['effect', 'Analog with a sound field'],
  ['pcm', 'Digital PCM'],
  ['dolby', 'Dolby Digital'],
  ['dts', 'DTS'],
  ['pro-logic', 'Dolby Pro Logic'],
  ['lfe', 'Dolby Digital · LFE / bass'],
  ['external', '6-channel external decoder'],
  ['record', 'Record out'],
  ['phantom', 'Dolby Pro Logic · Center None'],
  ['front-mix', 'Sound field · Front Mix'],
  ['video', 'Video with on-screen display'],
] as const;

export type Mode = (typeof modes)[number][0];
export interface Selection { source: string; output: string; mode: Mode; channel?: string }
export interface Route { nodes: Block[]; edges: Edge[]; curated?: CuratedPath; channel?: string }

const presetModes: Record<string, Mode> = {
  'analog-cd-to-main-bypass': 'bypass',
  'analog-with-dsp-effect': 'effect',
  'digital-pcm-optical': 'pcm',
  'dolby-digital-coax-to-center': 'dolby',
  'dolby-digital-optical-to-rear': 'dolby',
  'ac3-rf-laserdisc-to-center': 'dolby',
  'dts-to-rear': 'dts',
  'pro-logic-analog': 'pro-logic',
  'lfe-subwoofer-output': 'lfe',
  'ext-decoder-6ch': 'external',
  'rec-out': 'record',
  headphones: 'bypass',
  'center-none-phantom': 'phantom',
  'front-mix': 'front-mix',
  'composite-video-osd': 'video',
  's-video-osd': 'video',
};

export const defaultSelection: Selection = { source: 'in-an-cd', output: 'sp-main-l', mode: 'bypass' };
export const stagesFromHome = [
  { id: 'inputs', label: 'Inputs', node: 'in-an-cd' },
  { id: 'dir', label: 'Digital receiver', node: 'dir' },
  { id: 'decoders', label: 'Decoders', node: 'ac3-decoder' },
  { id: 'sound-fields', label: 'Sound fields', node: 'dsp' },
  { id: 'dac', label: 'D/A converters', node: 'dac-main' },
  { id: 'power-amp', label: 'Power amplifiers', node: 'pa-main-l' },
];

export function presetSelection(path: CuratedPath, branch?: string[]): Selection | undefined {
  const mode = presetModes[path.id];
  const ids = branch ?? path.nodes;
  const source = ids[0];
  const output = ids.at(-1);
  if (mode && source && output) return { source, output, mode, channel: branch ? undefined : path.channel };
}

export function compatible(source: Block, mode: Mode) {
  if (source.domain === 'video') return mode === 'video';
  if (source.id.startsWith('in-ext-') || source.group?.includes('MAIN IN') && source.id.includes('-in')) return mode === 'external';
  if (source.id.startsWith('in-rf-')) return mode === 'dolby' || mode === 'lfe' || mode === 'record';
  if (source.domain === 'digital-audio') return ['pcm', 'dolby', 'dts', 'lfe', 'record'].includes(mode);
  return ['bypass', 'effect', 'pro-logic', 'record', 'phantom', 'front-mix'].includes(mode);
}

function channelFor(id: string) {
  if (/^sp-center-|^out-pre-center-/.test(id)) return 'C';
  if (id.startsWith('out-sw-')) return 'LFE';
  for (const [suffix, channels] of [['rear', ['RL', 'RR']], ['front', ['FL', 'FR']], ['main', ['L', 'R']]] as const) {
    if (id.endsWith(`${suffix}-l`)) return channels[0];
    if (id.endsWith(`${suffix}-r`)) return channels[1];
  }
  return 'L';
}

function playbackChannel(selection: Selection) {
  if (selection.channel) return selection.channel;
  if (selection.mode === 'phantom') return 'C';
  if (selection.mode === 'front-mix') return channelFor(selection.output) === 'R' ? 'FR' : 'FL';
  return channelFor(selection.output);
}

function signalOnly(edge: Edge) {
  return edge.domain !== 'control' && edge.domain !== 'power' && !edge.mechanical;
}

function canRename(node: Block) {
  return node.domain === 'video' || node.id.startsWith('sum-');
}

function modeAllows(edge: Edge, mode: Mode, output: string) {
  if (!signalOnly(edge)) return false;
  if (edge.to === 'dts-decoder' && mode !== 'dts') return false;
  if (edge.to === 'ac3-decoder' && mode === 'dts') return false;
  if (edge.from === 'dir' && edge.to === 'dsp') return false;
  if (edge.to === 'adc' && mode === 'bypass') return false;
  if (edge.from === 'an-buf-ic402' && edge.to.startsWith('sw-dsp-bypass') && mode !== 'bypass') return false;
  if (edge.to === 'pad-3db-center' && mode !== 'phantom') return false;
  if (edge.to === 'sw-front-mix' && mode !== 'front-mix') return false;
  if (edge.from.startsWith('sw-bass') && edge.to.startsWith('sum-sw') && !output.startsWith('out-sw-')) return false;
  // Monitor and record selectors, input switches, and mute stages have separate incoming paths.
  if (mode !== 'record' && edge.to.includes('rec-out-selector')) return false;
  if (edge.signal?.includes('speaker SMALL')) return false;
  return true;
}

function followCurated(graph: Graph, ids: string[], channel?: string) {
  const nodes: Block[] = [];
  const edges: Edge[] = [];
  let carried = channel;
  for (const id of ids) {
    const block = graph.blocks.get(id);
    if (!block) return undefined;
    const last = nodes.at(-1);
    if (last) {
      const candidates = graph.outgoing.get(last.id)?.filter((e) => e.to === id && signalOnly(e)) ?? [];
      const matching = candidates.find((e) => !e.channels?.length || !carried || e.channels.includes(carried));
      const edge = matching ?? candidates[0];
      if (!edge) return undefined;
      carried = edge.channels && !edge.channels.includes(carried ?? '') ? edge.channels[0] : carried;
      edges.push(edge);
    }
    nodes.push(block);
  }
  return { nodes, edges, channel };
}

export function trace(graph: Graph, paths: CuratedPath[], selection: Selection, preset?: CuratedPath, branch?: string[]): Route | undefined {
  const { source, output, mode } = selection;
  const targetChannel = playbackChannel(selection);
  const stereoPassThrough = ['effect', 'pcm', 'front-mix'].includes(mode);
  const stereoBass = stereoPassThrough && output.startsWith('out-sw-');
  const channel = stereoBass ? (output.endsWith('-r') ? 'R' : 'L') : targetChannel;
  const decoded = stereoPassThrough || ['FL', 'FR'].includes(channel)
    ? (channel === 'R' || channel === 'RR' || channel === 'FR' ? 'R' : 'L')
    : channel;
  if (preset) {
    const route = followCurated(graph, branch ?? preset.nodes, channel);
    if (route) return { ...route, curated: preset };
  }

  for (const path of paths) {
    if (presetModes[path.id] !== mode) continue;
    for (const ids of [path.nodes, ...(path.branches ?? [])]) {
      if (ids[0] !== source || ids.at(-1) !== output) continue;
      const route = followCurated(graph, ids, channel);
      if (route) return { ...route, curated: path };
    }
  }

  const first = graph.blocks.get(source);
  if (!first || !graph.blocks.has(output) || !compatible(first, mode)) return undefined;
  if (mode === 'bypass' && ['C', 'FL', 'FR', 'RL', 'RR', 'LFE'].includes(channel)) return undefined;
  if (output.endsWith('-rec') !== (mode === 'record')) return undefined;

  const required = mode === 'front-mix' ? 'sw-front-mix' : mode === 'phantom' ? 'pad-3db-center' : undefined;
  type Visit = { block: Block; carried: string; crossed: boolean; prev?: Visit; edge?: Edge };
  let initial = mode === 'external' && source.startsWith('in-ext-') ? graph.outgoing.get(source)?.[0]?.channels?.[0] : undefined;
  if (!initial && first.domain === 'analog-audio' && !['L', 'R'].includes(channel) && !source.includes('main-in')) initial = 'L';
  const todo: Visit[] = [{ block: first, carried: initial ?? channel, crossed: !required }];
  const seen = new Set<string>();

  for (let index = 0; index < todo.length; index += 1) {
    const visit = todo[index]!;
    const { block, carried, crossed } = visit;
    const key = `${block.id}|${carried}|${crossed}`;
    if (seen.has(key)) continue;
    seen.add(key);
    if (block.id === output && crossed) {
      const nodes: Block[] = [];
      const edges: Edge[] = [];
      for (let step: Visit | undefined = visit; step; step = step.prev) {
        nodes.unshift(step.block);
        if (step.edge) edges.unshift(step.edge);
      }
      return { nodes, edges, channel };
    }
    if (block.direction === 'out' && !block.group?.includes('MAIN IN')) continue;
    const choices = graph.outgoing.get(block.id) ?? [];
    for (const edge of [...choices].sort((a, b) => Number(a.certain === false) - Number(b.certain === false))) {
      if (!modeAllows(edge, mode, output)) continue;
      const next = graph.blocks.get(edge.to);
      if (!next) continue;
      const desired = block.id === 'dsp' ? channel
        : block.id === 'ac3-decoder' || block.id === 'dts-decoder' ? decoded : carried;
      const wanted = edge.channels?.includes(desired) ? [desired] : edge.channels;
      if (wanted?.length && !wanted.includes(desired) && !canRename(block)) continue;
      // An open-ended alternative on the block diagram cannot switch channels inside a shared block.
      for (const nextChannel of wanted?.length ? wanted : [desired]) {
        todo.push({ block: next, carried: nextChannel, crossed: crossed || edge.to === required, prev: visit, edge });
      }
    }
  }
}

export interface Stage {
  id: string;
  title: string;
  nodes: Block[];
  edge?: Edge;
  incoming?: Edge;
}

function stageName(block: Block): string {
  const region = block.layout?.region;
  const id = block.id;
  if (id === 'dir') return 'Digital receiver';
  if (id === 'rf-demod') return 'RF demodulator';
  if (id === 'adc') return 'Analog to digital';
  if (id.endsWith('-decoder') || id === 'sw-ic36' || id.startsWith('sw-ic30')) return 'Decode audio';
  if (id === 'dsp') return 'Sound fields';
  if (id.startsWith('dac-')) return 'Digital to analog';
  if (region === 'digital-in') return 'Digital input switching';
  if (/rec-out|inhibit/.test(id)) return 'Record switching';
  if (region === 'analog-in' || id.startsWith('in-an-')) return 'Analog input switching';
  if (region === 'ext-in') return 'External input buffer';
  if (block.direction === 'in') return id.includes('main-in') ? 'Power amplifier' : 'Input jack';
  if (block.direction === 'out') return id.startsWith('sp-') ? 'Speaker output'
    : ['out-pre-main-l', 'out-pre-main-r', 'out-pre-center-1'].includes(id) ? 'Power amplifier' : 'Output jack';
  if (id.startsWith('sw-dsp') || id.startsWith('sw-ext') || /^buf-ic1[123]/.test(id)) return 'Select signal path';
  if (id === 'master-volume' || /^buf-ic1[4567]/.test(id)) return 'Master volume';
  if (id.startsWith('hp-')) return 'Headphone circuit';
  if (region === 'bass' || /hpf|sum-main|mute-main|sum-frontmix|buf-ic22/.test(id)) return 'Bass and channel routing';
  if (region === 'channels') return 'Tone and balance';
  if (id === 'speaker-relay' || id === 'center-speaker-sw') return 'Speaker output';
  if (block.kind === 'power-amp') return 'Power amplifier';
  if (region === 'output') return 'Output level and muting';
  if (block.domain === 'video') return /osd|superimpose/.test(id) ? 'On-screen display' : 'Video switching';
  return block.label;
}

export function groupStages(route: Route): Stage[] {
  const stages: Stage[] = [];
  for (const [index, block] of route.nodes.entries()) {
    const title = stageName(block);
    const previous = stages.at(-1);
    if (previous?.title === title) {
      previous.nodes.push(block);
      previous.edge = route.edges[index];
      previous.incoming = route.edges[index - 1];
    } else {
      stages.push({ id: block.id, title, nodes: [block], edge: route.edges[index], incoming: route.edges[index - 1] });
    }
  }
  return stages;
}

export function narrowStages(stages: Stage[], answers: { node: string; value: string }[]) {
  let start = 0;
  let end = stages.length - 1;
  const skipped = new Set<string>();
  const answered = new Set<string>();
  for (const answer of answers) {
    const index = stages.findIndex((stage) => stage.id === answer.node);
    if (index < start || index > end) continue;
    answered.add(answer.node);
    if (answer.value === 'present') start = index + 1;
    if (answer.value === 'absent') end = index;
    if (answer.value === 'skip') skipped.add(answer.node);
  }
  const available = stages.map((stage, index) => ({ stage, index })).filter(({ stage, index }) =>
    index >= start && index <= end && !answered.has(stage.id));
  const middle = (start + end - 1) / 2;
  const closest = available.reduce<(typeof available)[number] | undefined>((best, point) =>
    !best || Math.abs(point.index - middle) < Math.abs(best.index - middle) ? point : best, undefined);
  return { start, end, skipped, next: start === end ? undefined : closest?.stage, count: Math.max(0, end - start + 1) };
}
