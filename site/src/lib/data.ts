/*
 * Data access. Every file under site/public/data/ is addressed by its path without extension:
 *   loadData<DiagFile>('manual/diag')        -> Promise (cached)
 *   const q = useData<DiagFile>('manual/diag')  -> { data, loading, missing, error }
 *   const files = useDataFiles(/^manual\/schematic-p\d+$/)  -> paths that exist right now
 *
 * The extraction is still running, so files may be missing or partial. `loadData` consults
 * data/index.json (written by `npm run data`) first and rejects with a DataMissingError for files
 * that do not exist, without making a 404 request, so feature code can render an honest empty state.
 */
import { useEffect, useState } from 'react';
import { asset } from './base.ts';
import type {
  AdjustmentsFile, BlockDiagramFile, DataIndex, DataIndexEntry, DiagFile, OverviewFile, PartsFile,
  ModernPartsFile, RefsFile, ResearchUnitFile, SpecsFile,
} from './types.ts';

/** Known paths and their types. Paths not listed here still work with an explicit generic. */
export interface KnownData {
  'manual/diag': DiagFile;
  'manual/adjustments': AdjustmentsFile;
  'manual/specs': SpecsFile;
  'manual/overview': OverviewFile;
  'manual/block-diagram': BlockDiagramFile;
  'research/unit': ResearchUnitFile;
  'research/modern-parts': ModernPartsFile;
  'derived/parts': PartsFile;
  refs: RefsFile;
}

export class DataMissingError extends Error {
  readonly path: string;
  constructor(path: string) {
    super(`Data file not available yet: data/${path}.json`);
    this.name = 'DataMissingError';
    this.path = path;
  }
}

const cache = new Map<string, Promise<unknown>>();
let indexPromise: Promise<DataIndex> | null = null;

/** The data index (list of files that exist, with sizes, counts and validation notes). */
export function loadDataIndex(): Promise<DataIndex> {
  if (!indexPromise) {
    indexPromise = fetch(asset('data/index.json'))
      .then((r) => (r.ok ? (r.json() as Promise<DataIndex>) : { generated: '', files: [] }))
      .catch(() => ({ generated: '', files: [] }));
  }
  return indexPromise;
}

export async function hasData(path: string): Promise<boolean> {
  const idx = await loadDataIndex();
  return idx.files.some((f) => f.path === path);
}

export function loadData<K extends keyof KnownData>(path: K): Promise<KnownData[K]>;
export function loadData<T = unknown>(path: string): Promise<T>;
export function loadData(path: string): Promise<unknown> {
  const key = path.replace(/^\/?(data\/)?/, '').replace(/\.json$/, '');
  let p = cache.get(key);
  if (!p) {
    p = (async () => {
      const idx = await loadDataIndex();
      // Generated files (refs, search-index) are listed too; an empty index means `npm run data` never ran.
      if (idx.files.length > 0 && !idx.files.some((f) => f.path === key)) throw new DataMissingError(key);
      const r = await fetch(asset(`data/${key}.json`));
      if (r.status === 404) throw new DataMissingError(key);
      if (!r.ok) throw new Error(`Failed to load data/${key}.json (${r.status})`);
      return r.json();
    })();
    cache.set(key, p);
    p.catch(() => cache.delete(key));
  }
  return p;
}

export interface DataState<T> {
  data: T | undefined;
  loading: boolean;
  /** true when the file does not exist yet (extraction pending) */
  missing: boolean;
  error: Error | undefined;
}

export function useData<K extends keyof KnownData>(path: K | null): DataState<KnownData[K]>;
export function useData<T = unknown>(path: string | null): DataState<T>;
export function useData(path: string | null): DataState<unknown> {
  const [state, setState] = useState<DataState<unknown>>({ data: undefined, loading: Boolean(path), missing: false, error: undefined });
  useEffect(() => {
    if (!path) {
      setState({ data: undefined, loading: false, missing: false, error: undefined });
      return;
    }
    let live = true;
    setState((s) => ({ ...s, loading: true }));
    loadData(path).then(
      (data) => live && setState({ data, loading: false, missing: false, error: undefined }),
      (error: Error) => live && setState({ data: undefined, loading: false, missing: error instanceof DataMissingError, error }),
    );
    return () => {
      live = false;
    };
  }, [path]);
  return state;
}

/** Index entries (optionally filtered by a path regex). Re-renders when the index has loaded. */
export function useDataFiles(filter?: RegExp): { files: DataIndexEntry[]; loading: boolean } {
  const [files, setFiles] = useState<DataIndexEntry[] | null>(null);
  useEffect(() => {
    let live = true;
    loadDataIndex().then((idx) => live && setFiles(idx.files));
    return () => {
      live = false;
    };
  }, []);
  const list = (files ?? []).filter((f) => !filter || filter.test(f.path));
  return { files: list, loading: files === null };
}

/** Load several files at once, skipping the ones that do not exist. */
export async function loadAll<T = unknown>(paths: string[]): Promise<{ path: string; data: T }[]> {
  const out = await Promise.all(paths.map((p) => loadData<T>(p).then((data) => ({ path: p, data }), () => null)));
  return out.filter((x): x is { path: string; data: T } => x !== null);
}
