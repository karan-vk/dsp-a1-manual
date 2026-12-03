"""Rule engine that turns an em dash (U+2014) into the right punctuation, case by case.

Used by emdash-apply.py. Pure function: fix(text, field) -> text without em dashes.
`field` is the last JSON key (or '' for prose) and only picks defaults for label-like fields.
OVERRIDES (exact full-string -> exact result) win over every rule.
"""
import re

ED = '\u2014'
EN = '–'

LABEL_FIELDS = {'label', 'title', 'name', 'group', 'heading', 'caption', 'what', 'describes', 'item',
                'type', 'tier', 'relation', 'usedFor_label', 'pinout_label'}
STRONG_COLON_FIELDS = {'label', 'title', 'name', 'group', 'heading', 'caption', 'what', 'describes', 'item'}

CONJ = {'and', 'but', 'so', 'or', 'which', 'where', 'because', 'then', 'yet', 'while', 'though', 'although',
        'whereas', 'when', 'if', 'until', 'unless', 'since', 'whose', 'who', 'once', 'after', 'before'}
ADV = {'not', 'no', 'never', 'only', 'instead', 'just', 'rather', 'least', 'most', 'probably', 'usually', 'often',
       'also', 'either', 'neither', 'even', 'still', 'again', 'sometimes', 'typically', 'mostly', 'likely',
       'maybe', 'perhaps', 'presumably', 'apparently', 'roughly', 'about', 'almost', 'nearly', 'always',
       'common', 'rare', 'rarely', 'expected', 'normal', 'harmless', 'fine', 'unlikely', 'correct', 'indicative',
       'cheap', 'cheaper', 'safe', 'slow', 'mild', 'minor'}
EG = ('e.g.', 'i.e.', 'for example', 'for instance', 'such as', 'including', 'eg ', 'ie ')
CLAUSE_START = {'it', 'they', 'we', 'you', 'this', 'that', 'these', 'those', 'there', 'he', 'she',
                'check', 'see', 'use', 'replace', 'do', 'don\'t', 'never', 'treat', 'verify', 'read', 'measure',
                'look', 'compare', 'confirm', 'test', 'try', 'make', 'keep', 'fit', 'remove', 'turn', 'press',
                'note', 'expect', 'assume', 'start', 'follow', 'plan', 'allow', 'ask', 'take', 'wait',
                'any', 'every', 'all', 'each', 'both', 'some', 'many', 'most', 'few', 'one', 'two', 'three',
                'is', 'are', 'was', 'were', 'has', 'have', 'had', 'will', 'would', 'can', 'could', 'may',
                'might', 'must', 'should', 'does', 'did', 'cannot', 'needs', 'need'}
IMPERATIVE = {'check', 'see', 'use', 'replace', 'do', 'treat', 'verify', 'read', 'measure', 'look', 'compare',
              'confirm', 'test', 'try', 'make', 'keep', 'fit', 'remove', 'turn', 'press', 'note', 'expect',
              'assume', 'start', 'follow', 'plan', 'allow', 'ask', 'take', 'wait', 'connect', 'disconnect',
              'clip', 'set', 'adjust', 'inspect', 'clean', 'reseat', 'solder', 'desolder', 'lift', 'swap',
              'budget', 'order', 'buy', 'consider', 'prefer', 'avoid', 'ignore', 'trust', 'ensure', 'refit',
              're-check', 'recheck', 'double-check', 'verify'}
STARTERS = {'the', 'this', 'it', 'a', 'an', 'if', 'when', 'then', 'they', 'these', 'those', 'you', 'we', 'there',
            'that', 'in', 'on', 'for', 'with', 'as', 'so', 'but', 'and', 'not', 'no', 'here', 'once', 'after',
            'before', 'some', 'most', 'each', 'all', 'every', 'any', 'to', 'from', 'by', 'at', 'see', 'check',
            'use', 'yamaha', 'note', 'do', 'never', 'expect', 'treat', 'replace', 'unless', 'because', 'while',
            'both', 'either', 'one', 'two', 'three', 'its', 'their', 'his', 'her', 'your', 'our', 'what', 'why',
            'how', 'who', 'whenever', 'where', 'which', 'only', 'also', 'still', 'instead', 'however'}
NP_START = {'its', 'their', 'your', 'our', 'the', 'a', 'an', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten',
            'about', 'roughly', 'some', 'several', 'another', 'each', 'every', 'both', 'all'}


def first_word(t):
    m = re.match(r"\s*([A-Za-z][A-Za-z'\-\.]*)", t)
    return m.group(1).lower() if m else ''


def starts_upper(t):
    t = t.lstrip()
    return bool(t) and (t[0].isupper() or t[0].isdigit() or t[0] in '‘“"\'[(')


NUMTOK = r"[+\-–−]?\d[\d.,]*\s?[A-Za-zµΩ%°/]*"


def num_range(left, right):
    a = re.search(r'(?:^|[\s(])(' + NUMTOK + r')\s*$', left)
    b = re.match(r'\s*(' + NUMTOK + r')(?=$|[\s,;)\.:\'])', right)
    return bool(a and b)


def paren_depth(t):
    return t.count('(') - t.count(')')


def sentence_end(text, pos):
    """index of end of the sentence that contains pos (start of next sentence or len)."""
    m = re.compile(r'[.!?](?=\s+[A-Z‘“"\'(\[])').search(text, pos)
    return m.end() if m else len(text)


def split_aside_ok(aside):
    return 0 < len(aside) <= 220


def classify_single(left, after, field, first, in_paren):
    """Return the replacement for one lone dash between `left` and `after` (both stripped)."""
    L = len(left)
    fw = first_word(after)
    if left.endswith(('.', '!', '?')):
        return ' '
    if num_range(left, after):
        return ' to '
    if in_paren:
        return ', ' if (fw in CONJ or after.lower().startswith(EG)) else '; '
    if field in STRONG_COLON_FIELDS:
        if ': ' in after or ': ' in left:
            return ', '
        return ': ' if first else ', '
    if after.lower().startswith(EG):
        return ', '
    if fw in CONJ or fw in ADV:
        return ', '
    if re.match(r'(the|a|an|its|their|this|that)\s+(\S+\s+){0,4}?(is|are|was|were|has|have|does|do|will|can|then|may|might|should|must|keeps|gets|lets|makes|takes)\b', after.lower()):
        return '; '
    if starts_upper(after) and after[:1] not in '([':
        return '. ' if (fw in STARTERS and L > 25) else ': '
    if fw in IMPERATIVE or (fw in CLAUSE_START and fw not in NP_START):
        return '; '
    if fw in NP_START:
        return ': ' if L <= 45 else ', '
    if re.match(r'[a-z\-]+(ed|ing)$', fw or ''):
        return ', '
    return ': ' if (L <= 70 and '. ' not in left) else ', '


# exact substring replacements, applied before any rule (context specific wording)
SUBST = [
    ("'" + ED + "' is the manual's long dash in ranges and '" + EN + "' its minus sign.",
     "Ranges are written with 'to' (for example '0.0 to 1.0') and '" + EN + "' is the minus sign."),
    ("label is given as 'Sub-heading " + ED + " line'", "label is given as 'Sub-heading: line'"),
    ("'" + ED + "' is the manual's long dash in ranges (20Hz" + ED + "20kHz), '" + EN + "' its minus sign (" + EN + "20dB)",
     "'" + EN + "' (en dash) marks both ranges (20Hz" + EN + "20kHz) and the minus sign (" + EN + "20dB)"),
    ("In ranges the manual's long dash is kept as \"" + ED + "\" and its minus sign as \"" + EN + "\".",
     "In ranges an en dash is used (\"" + EN + "\", as in 20Hz" + EN + "20kHz); the minus sign is the same character."),
    ("may not release the relays " + ED + " expected.", "may not release the relays (expected)."),
]
OVERRIDES = {
    "None " + ED + " solder only": "None (solder only)",
    "none " + ED + " front panel only": "none (front panel only)",
}
PATTERNS = [
    # adjustment procedures: items separated by dashes -> semicolons
    (re.compile(r'^Before this adjustment'), lambda t: t.replace(' ' + ED + ' ', '; ')),
]


def fix(s, field='', overrides=None):
    if s in OVERRIDES:
        return OVERRIDES[s]
    if overrides and s in overrides:
        return overrides[s]
    for a, b in SUBST:
        if a in s:
            s = s.replace(a, b)
    if ED not in s:
        return s
    for rx, fn in PATTERNS:
        if rx.search(s):
            return fn(s)
    if ED not in s:
        return s
    if s.strip() == ED:
        return s.replace(ED, '-')
    # the symbol itself mentioned in prose or legends -> plain hyphen-minus
    s = re.sub(r"(?<=['\"(])" + ED + r"(?=['\")])", '-', s)
    s = re.sub(r"(?<=, )" + ED + r"(?= =)", '-', s)
    s = re.sub(r"(?<=\()" + ED + r"(?=,)", '-', s)
    s = re.sub(r"^" + ED + r"(?=\s*[:=])", '-', s)
    s = re.sub(r"(?<=[,(]\s)" + ED + r"(?=\))", '-', s)
    if ED not in s:
        return s
    # compact: no spaces around the dash
    def compact_all(t):
        res = ''
        last = 0
        for m in re.finditer(r'(?<=\S)' + ED + r'(?=\S)', t):
            l, r = t[:m.start()], t[m.end():]
            if re.search(r'\d\S{0,4}$', l) and re.match(r'[\d+\-\u2212\u2013]', r):
                rep = EN
            else:
                rep = ' ' + ED + ' '
            res += t[last:m.start()] + rep
            last = m.end()
        return res + t[last:]
    s = compact_all(s)
    s = re.sub(r'(\S)' + ED + r'(?=\s)', lambda m: m.group(1) + ' ' + ED, s)
    s = re.sub(r'(?<=\s)' + ED + r'(?=\S)', ED + ' ', s)
    s = re.sub(r'\s+' + ED + r'\s+', ' ' + ED + ' ', s)
    s = re.sub(r'^' + ED + r'\s+', ED + ' ', s)
    parts = s.split(' ' + ED + ' ')
    if len(parts) == 1:   # dash at very start/end without spaces handled above
        return s.replace(ED, '-')
    n = len(parts) - 1
    seps = [None] * n
    label = field in STRONG_COLON_FIELDS
    i = 0
    first = True
    acc = parts[0]
    while i < n:
        left = acc
        after = parts[i + 1]
        paired = False
        if i + 1 < n and not label and not num_range(left.rstrip(), parts[i + 1].lstrip()):
            aside = parts[i + 1]
            if split_aside_ok(aside) and not re.search(r'[.!?]\s+[A-Z]', aside) and ';' not in aside and not re.search(r'\(\d\)', aside):
                nxt = parts[i + 2]
                in_paren = paren_depth(left) > 0
                if ('(' not in aside and (',' in aside or len(aside) > 70)) and not in_paren:
                    seps[i] = ' ('
                    close = ')' + ('' if re.match(r'[.,;:)\]]', nxt) else ' ')
                else:
                    seps[i] = ', '
                    close = '' if re.match(r'[.,;:)\]]', nxt) else ','
                    close += '' if re.match(r'[.,;:)\]]', nxt) else ' '
                seps[i + 1] = close
                acc = acc + seps[i] + aside + close + nxt
                i += 2
                first = False
                paired = True
        if paired:
            continue
        rep = classify_single(left.rstrip(), after.lstrip(), field, first, paren_depth(left) > 0)
        seps[i] = rep
        if rep == '. ':
            after = after[:1].upper() + after[1:]
        acc = acc + rep + after
        i += 1
        first = False
    return acc
