/* Loading schematic sheets and the compact sheet index; resolving where a connector leads. */
import { useEffect, useState } from 'react';
import { DataMissingError, loadAll, loadData, loadDataIndex } from '../../lib/data.ts';
import { pdfPageForManual, type PageManifest } from '../../lib/pages.ts';
import { boardKey, loadRefs, refKey } from '../../lib/refs.ts';
import type { RefsFile } from '../../lib/types.ts';
import { buildSheet, summarize, type ConnInfo, type SheetModel, type SheetSummary } from './model.ts';

const sheetPath = (pdf: number) => `manual/schematic-p${pdf}`;

const modelCache = new Map<number, Promise<SheetModel | null>>();
/** The normalised model of one sheet, or null when its transcription does not exist yet. */
export function loadSheet(pdf: number): Promise<SheetModel | null> {
  let p = modelCache.get(pdf);
  if (!p) {
    p = loadData(sheetPath(pdf)).then(
      (d) => buildSheet(d, pdf),
      (e: unknown) => {
        if (e instanceof DataMissingError) return null;
        throw e;
      },
    );
    modelCache.set(pdf, p);
    p.catch(() => modelCache.delete(pdf));
  }
  return p;
}

export function useSheet(pdf: number | null): { model: SheetModel | null; loading: boolean; error?: Error } {
  const [st, setSt] = useState<{ pdf: number | null; model: SheetModel | null; loading: boolean; error?: Error }>({ pdf, model: null, loading: pdf != null });
  useEffect(() => {
    if (pdf == null) return;
    let live = true;
    setSt({ pdf, model: null, loading: true });
    loadSheet(pdf).then(
      (model) => live && setSt({ pdf, model, loading: false }),
      (error: Error) => live && setSt({ pdf, model: null, loading: false, error }),
    );
    return () => {
      live = false;
    };
  }, [pdf]);
  return st.pdf === pdf ? st : { model: null, loading: pdf != null };
}

let indexPromise: Promise<SheetSummary[]> | null = null;
/** Summaries of every transcribed sheet: from derived/schematics (built by our transformer) or, failing that, built here. */
export function loadSheetIndex(): Promise<SheetSummary[]> {
  if (!indexPromise) {
    indexPromise = loadData<{ sheets: SheetSummary[] }>('derived/schematics')
      .then((d) => d.sheets)
      .catch(async () => {
        const idx = await loadDataIndex();
        const paths = idx.files.map((f) => f.path).filter((p) => /^manual\/schematic-p\d+$/.test(p));
        const files = await loadAll(paths);
        return files.map((f) => summarize(buildSheet(f.data, Number(/p(\d+)$/.exec(f.path)![1])))).sort((a, b) => a.pdfPage - b.pdfPage);
      });
  }
  return indexPromise;
}

export function useSheetIndex(): SheetSummary[] | null {
  const [s, setS] = useState<SheetSummary[] | null>(null);
  useEffect(() => {
    let live = true;
    loadSheetIndex().then((v) => live && setS(v), () => live && setS([]));
    return () => {
      live = false;
    };
  }, []);
  return s;
}

export function useRefs(): RefsFile | null {
  const [r, setR] = useState<RefsFile | null>(null);
  useEffect(() => {
    let live = true;
    loadRefs().then((v) => live && setR(v));
    return () => {
      live = false;
    };
  }, []);
  return r;
}

/** Which schematic sheet (pdf page) a connector leads to. */
export function targetSheet(conn: ConnInfo | undefined, manifest: PageManifest | null, refs: RefsFile | null, index: SheetSummary[] | null): number | undefined {
  if (!conn) return undefined;
  if (conn.toPdf) return conn.toPdf;
  if (conn.toRef && conn.toBoard) {
    const e = refs?.refs[refKey(conn.toRef, conn.toBoard)];
    const p = e?.sch?.[0]?.pdfPage;
    if (p) return p;
    const hit = index?.find((s) => s.refs.includes(`${boardKey(conn.toBoard)}:${conn.toRef}`));
    if (hit) return hit.pdfPage;
  }
  if (conn.printedPage) {
    const p = pdfPageForManual(manifest, conn.printedPage);
    if (p && p >= 54 && p <= 61) return p;
  }
  if (conn.toBoard && index) {
    const k = boardKey(conn.toBoard);
    const hit = index.find((s) => s.boards.some((b) => boardKey(b) === k));
    if (hit) return hit.pdfPage;
  }
  return undefined;
}

/** The mating connector on the other sheet (by its ref, or the connector on that sheet that points back at us). */
export function mateOn(target: SheetSummary | undefined, conn: ConnInfo | undefined, fromBoard: string, fromRef: string, fromPdf: number) {
  if (!target || !conn) return undefined;
  if (conn.toRef) {
    const c = target.connectors.find((x) => x.ref === conn.toRef && (!conn.toBoard || boardKey(x.board) === boardKey(conn.toBoard)));
    if (c) return c;
  }
  const fromKey = boardKey(fromBoard);
  return target.connectors.find((x) => x.toRef === fromRef && boardKey(x.toBoard) === fromKey) ??
    target.connectors.find((x) => x.toPdf === fromPdf && boardKey(x.toBoard) === fromKey);
}
