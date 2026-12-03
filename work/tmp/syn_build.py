"""Build data/synth/{troubleshooting,journeys,symptoms}.json and validate them."""
import json, os, sys
from collections import deque
sys.path.insert(0, os.path.dirname(__file__))
from syn_common import ROOT, VIDEO_URL
import syn_tree as T
import syn_journeys as JM

OUT = os.path.join(ROOT, 'data', 'synth')
os.makedirs(OUT, exist_ok=True)
TASK = 'SYNTH-diagnosis'

nodes = {n['id']: n for n in T.NODES}
assert len(nodes) == len(T.NODES), 'duplicate node id'
journeys = {j['id']: j for j in JM.JOURNEYS}
assert len(journeys) == len(JM.JOURNEYS), 'duplicate journey id'
for c in T.CAUSES:
    if c.get('journey') is None:
        c.pop('journey', None)
causes = {c['id']: c for c in T.CAUSES}

# ------------------------------------------------------------------ symptoms
EXISTING = [
    dict(id='shuts-off', entryPoint='ep-shuts-off', node='q-off-1', journeys=['j-protect-i', 'j-protect-ps', 'j-protect-dc', 'j-protect-tmp', 'j-diag-mode'],
         note='The manual’s symptom covers all four protection messages; the wizard first asks which message DIAG shows.'),
    dict(id='no-digital', entryPoint='ep-digital', node='q-dig-1', journeys=['j-no-digital']),
    dict(id='no-ac3', entryPoint='ep-digital', node='q-dig-ac3', journeys=['j-no-digital'],
         note='Enters the digital branch at the Dolby Digital (AC-3) question.'),
    dict(id='no-pro-logic', entryPoint='ep-digital', node='q-pl-1', journeys=['j-pro-logic'],
         note='Starts with the source and settings, then DIAG menu 4 tests the Pro Logic decoder on its own (astra-C-022).'),
    dict(id='no-effect', entryPoint='ep-dsp-effects', node='q-fx-1', journeys=['j-effects-wrong']),
    dict(id='other', entryPoint='ep-not-sure', node='q-triage', journeys=[]),
]
NEW = [
    dict(id='wont-turn-on', label='It won’t turn on', entryPoint='ep-wont-turn-on', journeys=['j-wont-turn-on', 'j-fuses']),
    dict(id='i-protection', label='It switches off instantly (I PROTECTION)', entryPoint='ep-i-protection', protection='I PROTECTION', journeys=['j-protect-i']),
    dict(id='ps-prt', label='It switches off after 2 seconds (PS PRT)', entryPoint='ep-ps-prt', protection='PS PRT', journeys=['j-protect-ps', 'j-fuses']),
    dict(id='dc-prt', label='It switches off after about 3 seconds (DC PRT)', entryPoint='ep-dc-prt', protection='DC PRT', journeys=['j-protect-dc']),
    dict(id='tmp-prt', label='It switches off when hot (TMP PRT)', entryPoint='ep-tmp-prt', protection='TMP PRT', journeys=['j-protect-tmp', 'j-fan']),
    dict(id='no-sound', label='No sound from some or all speakers', entryPoint='ep-no-sound', journeys=['j-one-channel-silent', 'j-speaker-relays']),
    dict(id='main-lr-silent', label='Main left and right are silent or weak', entryPoint='ep-main-lr', journeys=['j-main-lr-silent']),
    dict(id='one-channel', label='One speaker or one pair is silent', entryPoint='ep-one-channel', journeys=['j-one-channel-silent', 'j-speaker-relays']),
    dict(id='distortion-hum', label='One channel distorted, or hum', entryPoint='ep-distortion-hum', journeys=['j-hum', 'j-idling-current']),
    dict(id='display', label='Display flickers, has a blank line, or is dim', entryPoint='ep-display', journeys=['j-display-flicker', 'j-display-second-line', 'j-display-dark-dim']),
    dict(id='forgets-settings', label='It forgets my settings', entryPoint='ep-forgets-settings', journeys=['j-settings-forgotten']),
    dict(id='controls', label='Buttons or remote not responding', entryPoint='ep-controls', journeys=['j-buttons-remote']),
    dict(id='noise-controls', label='Crackle when turning the volume or switching', entryPoint='ep-noise-controls', journeys=['j-clean-controls']),
    dict(id='video', label='Picture or on-screen menus missing', entryPoint='ep-video', journeys=['j-video-osd']),
    dict(id='smoke', label='It smells hot or smokes', entryPoint='ep-smoke', urgent=True, journeys=[]),
    dict(id='stored-unit', label='It has been stored for years', entryPoint='ep-stored', journeys=['j-first-power-up']),
    dict(id='after-refurb', label='I have just repaired or refurbished it', entryPoint='ep-after-refurb', journeys=['j-after-refurb']),
]
eps = {e['id']: e for e in T.ENTRY_POINTS}
for s in NEW:
    s['node'] = eps[s['entryPoint']]['node']

# journeys' symptom lists come from the symptom table, so both files agree
for j in JM.JOURNEYS:
    j['symptoms'] = [s['id'] for s in EXISTING + NEW if j['id'] in s['journeys']]

# ------------------------------------------------------------------ provenance walk / page list
def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


def pages(obj):
    ps = set()
    for d in walk(obj):
        if isinstance(d.get('pdfPage'), int):
            ps.add(d['pdfPage'])
        s = d.get('src')
        if isinstance(s, dict) and isinstance(s.get('pdfPage'), int):
            ps.add(s['pdfPage'])
    return sorted(ps)


SOURCES = [
    {'id': 'manual', 'kind': 'manual', 'title': 'Yamaha DSP-A1 service manual'},
    {'id': 'video-bughunter', 'kind': 'external', 'url': VIDEO_URL, 'title': 'Servicing a Yamaha DSP-A1 Integrated Amplifier (Bughunter, 2014)',
     'corroboration': 'single first-hand source; every part ref it names was cross-checked against the manual data'},
]
TIERS = [
    {'id': 'no-tools', 'label': 'Look and listen', 'plain': 'No tools, cover on.'},
    {'id': 'diag', 'label': 'Built-in self-test', 'plain': 'Uses the hidden DIAG mode from the front panel. No tools, cover on.'},
    {'id': 'basic-tools', 'label': 'Simple tools', 'plain': 'A spare lead, a CD player, a screwdriver. Cover may come off with the plug pulled.'},
    {'id': 'meter', 'label': 'Meter', 'plain': 'A multimeter, usually with the cover off and power on. For people used to live mains work.'},
    {'id': 'technician', 'label': 'Technician', 'plain': 'Scope, soldering and live measurements on the boards.'},
]

trouble = {
    '_doc': ('Diagnosis wizard for the DSP-A1 as a decision graph. Start at entryPoints[].node. A question node has 2–4 plain answers plus a '
             '“Not sure” answer (notSure: true, with `how` to find out); reading questions that list the display’s possible messages '
             '(readingList: true) may have more, matching the Troubleshoot artboard. answers[].next is a node id; raises/lowers name causes[] '
             'whose likelihood the answer changes (for the re-ranking list, qualitative only, no percentages). An outcome node has outcome '
             '= journey | info | stop | measure | technician | diag, an optional journey id (data/synth/journeys.json), alsoSee journey ids, '
             'ifNotFixed (node or journey id) and confidence in words. tier says what the check needs (tiers[]). Every node and cause carries '
             'provenance: kind manual (src = {pdfPage, manualPage, bbox [x,y,w,h] in 300-dpi page pixels}), derived (basis + confidence), '
             'general (basis + confidence) or external (url with &t= seconds; the Bughunter video, a single first-hand source). Board-scoped '
             'refs are written with their board (“FUNCTION · IC5” is the LC78213; DSP · IC5 is a different chip, the YSS249). '
             'Reasoning and open doubts: data/notes/SYNTH-diagnosis.md.'),
    '_task': TASK,
    '_pages': None,
    'sources': SOURCES,
    'tiers': TIERS,
    'entryPoints': T.ENTRY_POINTS,
    'causes': T.CAUSES,
    'nodes': T.NODES,
}
trouble['_pages'] = pages(trouble)

jdoc = {
    '_doc': ('Guided repair journeys (Journey artboard). Each journey: title in the owner’s words; summary {plain, skill, time, cost, boards, '
             'keyCount?} where time and cost are words, never invented figures (the only money figures come from the video and carry its '
             'provenance); safetyLevel none | unplugged | live with safety[] lines; tools[]; parts[] from the parts lists (board + ref, partNo, '
             'description, src with pdfPage/manualPage/bbox, or variants[] per market); steps[] {n, title, plain, technician?, warning?, '
             'figures[] {pdfPage, manualPage?, bbox, caption}, tips[] {t, label, text, url} from the video, test {plain, diag {menu, subMenu}}, '
             'provenance}; ifNotFixed[] {label, journey | node}; why {beginner, technician, provenance}; evidence {strength: strong | moderate | thin, '
             'note}; sources[]; wizardEntry (the troubleshooting node that leads here); symptoms (ids in symptoms.json); explore[] (links into '
             'the board / schematic / part viewers); seenItDone (the video, where it applies). Refs are board-scoped: “FUNCTION · C21”.'),
    '_task': TASK,
    '_pages': None,
    'sources': SOURCES,
    'journeys': JM.JOURNEYS,
}
jdoc['_pages'] = pages(jdoc)

sdoc = {
    '_doc': ('Maps symptom ids to the diagnosis wizard. `existing` = the ids in site/src/lib/symptoms.ts (not edited; URL contract), each with '
             'the entry point and node to start at and the journeys it usually ends in. `new` = ids proposed for the Bench, one per wizard entry '
             'point, with label and (for protection messages) the protection display id from diag.json. The site owner decides whether to add '
             'them to symptoms.ts.'),
    '_task': TASK,
    '_pages': [],
    'existing': EXISTING,
    'new': NEW,
}

# ------------------------------------------------------------------ validation
errs, warns = [], []
nid, jid = set(nodes), set(journeys)

for e in T.ENTRY_POINTS:
    if e['node'] not in nid:
        errs.append(f"entry {e['id']} -> missing node {e['node']}")

for n in T.NODES:
    if n['type'] == 'question':
        real = [a for a in n['answers'] if not a.get('notSure')]
        ns = [a for a in n['answers'] if a.get('notSure')]
        if not n.get('readingList') and not (2 <= len(real) <= 4):
            warns.append(f"{n['id']}: {len(real)} answers (not marked readingList)")
        if not ns:
            warns.append(f"{n['id']}: no not-sure answer")
        ids = [a['id'] for a in n['answers']]
        if len(ids) != len(set(ids)):
            errs.append(f"{n['id']}: duplicate answer ids {ids}")
        for a in n['answers']:
            if a['next'] not in nid:
                errs.append(f"{n['id']}/{a['id']} -> missing node {a['next']}")
            for c in a.get('raises', []) + a.get('lowers', []):
                if c not in causes:
                    errs.append(f"{n['id']}/{a['id']} cause {c} missing")
    else:
        if n.get('journey') and n['journey'] not in jid:
            errs.append(f"{n['id']} journey {n['journey']} missing")
        for x in n.get('alsoSee') or []:
            if x not in jid:
                errs.append(f"{n['id']} alsoSee {x} missing")
        inf = n.get('ifNotFixed')
        if inf and inf not in nid and inf not in jid:
            errs.append(f"{n['id']} ifNotFixed {inf} missing")
    if n.get('kind') not in ('manual', 'derived', 'general', 'external'):
        errs.append(f"{n['id']} has no provenance kind")

for c in T.CAUSES:
    if c.get('journey') and c['journey'] not in jid:
        errs.append(f"cause {c['id']} journey missing")

for j in JM.JOURNEYS:
    if j.get('wizardEntry') and j['wizardEntry'] not in nid:
        errs.append(f"{j['id']} wizardEntry missing")
    for x in j['ifNotFixed']:
        t = x.get('journey') or x.get('node')
        if t not in jid and t not in nid:
            errs.append(f"{j['id']} ifNotFixed -> {t} missing")
    for s in j['steps']:
        if s.get('kind') not in ('manual', 'derived', 'general', 'external'):
            errs.append(f"{j['id']} step {s['n']} no provenance")
    if not j['symptoms']:
        pass  # reference journeys (idling, opening, DIAG, fan, fuses) need not hang off a symptom

for s in EXISTING + NEW:
    if s['node'] not in nid:
        errs.append(f"symptom {s['id']} node missing")
    for x in s['journeys']:
        if x not in jid:
            errs.append(f"symptom {s['id']} journey {x} missing")

# provenance completeness, everywhere
for name, doc in (('troubleshooting', trouble), ('journeys', jdoc)):
    for d in walk(doc):
        k = d.get('kind')
        if k == 'derived' and ('basis' not in d or 'confidence' not in d):
            errs.append(f"{name}: derived without basis/confidence: {str(d)[:100]}")
        if k == 'general' and 'confidence' not in d:
            errs.append(f"{name}: general without confidence: {str(d)[:100]}")
        if k == 'external' and 'url' not in d:
            errs.append(f"{name}: external without url: {str(d)[:100]}")
        if k == 'manual' and d.get('id') != 'manual' and 'src' not in d and 'pdfPage' not in d and 'variants' not in d:
            errs.append(f"{name}: manual without src: {str(d)[:100]}")

# reachability
seen, q = set(), deque(e['node'] for e in T.ENTRY_POINTS)
while q:
    x = q.popleft()
    if x in seen or x not in nodes:
        continue
    seen.add(x)
    n = nodes[x]
    for a in n.get('answers', []):
        q.append(a['next'])
    if n.get('ifNotFixed') in nodes:
        q.append(n['ifNotFixed'])
for j in JM.JOURNEYS:
    for x in j['ifNotFixed']:
        if x.get('node'):
            q.append(x['node'])
while q:
    x = q.popleft()
    if x in seen or x not in nodes:
        continue
    seen.add(x)
    for a in nodes[x].get('answers', []):
        q.append(a['next'])
unreach = sorted(nid - seen)
if unreach:
    warns.append(f"unreachable nodes: {unreach}")
used_j = {n.get('journey') for n in T.NODES} | {x for n in T.NODES for x in (n.get('alsoSee') or [])}
orphan_j = sorted(jid - used_j)
if orphan_j:
    warns.append(f"journeys not reached from the wizard: {orphan_j}")

# no stray None values
for name, doc in (('troubleshooting', trouble), ('journeys', jdoc), ('symptoms', sdoc)):
    for d in walk(doc):
        for k, v in d.items():
            if v is None:
                errs.append(f"{name}: None at key {k} in {str(d)[:80]}")

if errs:
    print('ERRORS'); print('\n'.join(errs[:80])); sys.exit(1)

for fn, doc in (('troubleshooting.json', trouble), ('journeys.json', jdoc), ('symptoms.json', sdoc)):
    p = os.path.join(OUT, fn)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write('\n')
    json.load(open(p, encoding='utf-8'))

q_n = sum(1 for n in T.NODES if n['type'] == 'question')
print(f"nodes {len(T.NODES)} (questions {q_n}, outcomes {len(T.NODES) - q_n}), causes {len(T.CAUSES)}, entry points {len(T.ENTRY_POINTS)}, "
      f"journeys {len(JM.JOURNEYS)}, steps {sum(len(j['steps']) for j in JM.JOURNEYS)}, symptoms existing {len(EXISTING)} new {len(NEW)}")
print('pages troubleshooting', trouble['_pages']); print('pages journeys', jdoc['_pages'])
print('WARNINGS'); print('\n'.join(warns) or '(none)')
