import { useEffect, useMemo, useState } from 'react';
import { useNavigate, useParams, useSearchParams } from 'react-router';
import { RotateCcw } from 'lucide-react';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import { Button, EmptyState, Page, PageHeader, Skeleton } from '../../ui/index.ts';
import { resolveSymptom, useGuides, useSymptomMap, useTree, useUnitResearch, type Tree } from '../guides/shared/model.ts';
import type { TreeNode } from '../guides/shared/types.ts';
import { OutcomeView } from './OutcomeView.tsx';
import { QuestionView } from './QuestionView.tsx';
import { answerRun, backToRun, getRun, nodeUrl, startRun, useRun } from './run.ts';
import { StartScreen } from './StartScreen.tsx';
import s from './Troubleshoot.module.css';

/** A readable label for a run started at an arbitrary node (deep link). */
function labelForNode(tree: Tree, n: TreeNode): string {
  return tree.entryByNode.get(n.id)?.label ?? 'Diagnosis';
}

export function Component() {
  const tree = useTree();
  const sym = useSymptomMap();
  const unit = useUnitResearch();
  const guides = useGuides();
  const diag = useData('manual/diag');
  const [params] = useSearchParams();
  const { node: pathNode } = useParams();
  const navigate = useNavigate();
  const run = useRun();
  const [notice, setNotice] = useState<string | null>(null);

  const symptomParam = params.get('symptom');
  const nodeParam = params.get('node') ?? pathNode ?? null;
  const ready = Boolean(tree.data) && !sym.loading && !unit.loading;

  // URL → run. ?symptom= starts (or resumes) a run and becomes ?node=; ?node= follows the trail (browser back
  // = change that answer) or starts a run at a deep-linked node.
  useEffect(() => {
    if (!ready || !tree.data) return;
    const t = tree.data;
    if (symptomParam) {
      const r = resolveSymptom(symptomParam, { tree: t, symptoms: sym.data, unit: unit.data });
      if (!r) {
        setNotice(`We do not have a question path for “${symptomParam}” yet. Pick the closest symptom below, or choose “Something else / not sure”.`);
        navigate('/troubleshoot', { replace: true });
        return;
      }
      setNotice(null);
      const cur = getRun();
      if (!(cur && cur.notes?.start === r.node && !cur.finished && cur.current)) startRun(r.node, r.label, { symptom: r.symptomId, report: r.report?.id });
      navigate(nodeUrl(getRun()?.current ?? r.node), { replace: true });
      return;
    }
    if (nodeParam) {
      const n = t.nodes.get(nodeParam);
      if (!n) {
        setNotice(`There is no step called “${nodeParam}” in the wizard. Start from a symptom below.`);
        navigate('/troubleshoot', { replace: true });
        return;
      }
      const cur = getRun();
      if (cur?.current === nodeParam) return;
      const idx = cur?.answers.findIndex((a) => a.node === nodeParam) ?? -1;
      if (idx >= 0) backToRun(idx);
      else startRun(nodeParam, labelForNode(t, n), { deepLink: !t.entryByNode.has(nodeParam) });
    }
  }, [ready, tree.data, sym.data, unit.data, symptomParam, nodeParam, navigate]);

  const node = nodeParam && run?.current === nodeParam ? tree.data?.nodes.get(nodeParam) : undefined;
  const label = run?.notes?.label ?? (node && tree.data ? labelForNode(tree.data, node) : 'Troubleshooter');

  const restart = () => navigate('/troubleshoot');
  const crumbs = useMemo(() => [{ label: 'Diagnose' }, { label: 'Troubleshooter', to: links.symptom() }], []);

  if (tree.loading || (!tree.data && !tree.missing)) {
    return (
      <Page width="wide">
        <PageHeader crumbs={crumbs} title="Troubleshooter" />
        <Skeleton lines={8} label="Loading the diagnosis wizard" />
      </Page>
    );
  }
  if (!tree.data) {
    return (
      <Page width="wide">
        <PageHeader crumbs={crumbs} title="Troubleshooter" />
        <EmptyState title="The diagnosis wizard is not available yet" missing={['data/synth/troubleshooting.json']} />
      </Page>
    );
  }

  if (!nodeParam || !node) {
    // start screen (also shown for a moment while a ?symptom= link resolves)
    if (symptomParam || nodeParam) {
      return (
        <Page width="wide">
          <PageHeader crumbs={crumbs} title="Troubleshooter" />
          <Skeleton lines={6} label="Opening the question" />
        </Page>
      );
    }
    return <StartScreen tree={tree.data} symptoms={sym.data} run={run} notice={notice} guides={guides.data} />;
  }

  const answered = run?.answers ?? [];
  return (
    <Page width="wide">
      <PageHeader
        crumbs={[...crumbs, { label }]}
        title={label}
        docTitle={`${label} · Troubleshooter`}
        actions={
          <span className={s.headActions} data-print="hide">
            {node.type === 'question' && <span className={s.stepCount}>Question {answered.length + 1}</span>}
            <Button variant="secondary" size="sm" icon={<RotateCcw />} onClick={restart}>
              Start again
            </Button>
          </span>
        }
      />
      {node.type === 'outcome' || node.outcome ? (
        <OutcomeView node={node} tree={tree.data} run={run!} guides={guides.data} diag={diag.data} unit={unit.data} />
      ) : (
        <QuestionView
          node={node}
          tree={tree.data}
          run={run!}
          diag={diag.data}
          onAnswer={(a) => {
            answerRun(node, a);
            if (a.next) navigate(nodeUrl(a.next));
          }}
          onEditTrail={(i) => {
            const target = run?.answers[i]?.node;
            if (!target) return;
            backToRun(i);
            navigate(nodeUrl(target));
          }}
        />
      )}
    </Page>
  );
}
