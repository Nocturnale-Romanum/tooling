"""Ex officio corrections of guidelines/fusion-repons (NR), made on the _dcrochu text before the signs:
R2 syllabation exceptions (imposed by R23), R13 first case (// -> / after a single punctum, R23),
R5 ter (verse tenor on i or j: ta -> tahh, vi -> vihh, with the ob/cb height of R17).
R14 (shorthands developed) is in writer.py."""
import collections, re, unicodedata

V = 'aeiouyáéíóúýæœǽ'
# (syllable before the cut, start of the next syllable, letters moved, direction, word-initial only, label)
# '>' moves the last letters of the syllable to the next one, '<' the first letters of the next one back
SYL = [
    (r'qu[oó]n', r'i', 1, '>', True, 'quó/ni/am'),
    (r'p[oó]t', rf'[{V}]', 1, '>', True, 'po/te…'),
    (r'[ií]d', r'e', 1, '>', True, 'í/de/o'),
    (r'di', r'sp[eé]r', 1, '<', True, 'dis/per…'),
    (r'si', r'cut\W*$', 1, '<', True, 'sic/ut'),
    (r'd[ií]g', r'n', 1, '>', False, 'di/gnis…'),
    (r'[aá]g', r'n', 1, '>', True, 'a/gnus…'),
    (r's[aá]n', r'ct', 1, '<', False, 'sanc/tus…'),
    (r'tr[aá]n', rf's[{V}]', 1, '<', True, 'trans-'),
]
PUNCTUM_SEUL = re.compile(r'(?<![^/\s])((?:[a-np][xy#])?[a-np](?:_\d?)*)//(?!/)')
TENOR = re.compile(r'^([/`]*)(ob)?(ta|vi)([-SGM>~]*)((?:l[a-z]+\d*)*)(cb)?$')


def plain(t):
    return unicodedata.normalize('NFC', re.sub(r'<[^>]*>', '', t).replace('{', '').replace('}', '')).lower()


def syllabation(T, out):
    for k in range(len(T) - 1):
        a, b = T[k], T[k + 1]
        pa, pb = plain(a), plain(b)
        if not pb[:1].isalpha():
            continue  # the next syllable starts a new word
        start = bool(re.search(r'\s', a))
        s = pa.split()[-1] if pa.split() else ''
        for x, y, n, d, initial, lab in SYL:
            if (initial and not start) or not re.fullmatch(x, s) or not re.match(y, pb):
                continue
            if d == '>' and a[-n:].isalpha():
                T[k], T[k + 1] = a[:-n], a[-n:] + b
            elif d == '<' and b[:n].isalpha():
                T[k], T[k + 1] = a + b[:n], b[n:]
            else:
                out.append(f'R2 {lab} : {s}/{pb} NON corrigé (balisage)')
                continue
            out.append(f'R2 {lab} : {s}/{pb} -> {plain(T[k]).split()[-1]}/{plain(T[k + 1])}')


def spacing(T, G, out):
    for k, g in enumerate(G):
        sn = g.split('|')
        for j in range(0, len(sn), 2):
            new = PUNCTUM_SEUL.sub(r'\1/', sn[j])
            if new != sn[j]:
                out.append(f'R13 {plain(T[k]).strip()} : {sn[j]} -> {new}')
                sn[j] = new
        G[k] = '|'.join(sn)


def tenor(T, G, out):
    verses, cur = [], None
    for k, (t, g) in enumerate(zip(T, G)):
        if '<sp>V/</sp>' in t:
            cur = []
            verses.append(cur)
        if cur is not None and '|' in g:
            cur.append(k)
        if '::' in g.split('|')[0] and not re.search(r'[a-np]', g.split('|')[0].replace('::', '')):
            cur = None
    for ks in verses:
        single = {k: m.group(1) for k in ks for m in [re.fullmatch(r'([a-np])v?', G[k].split('|')[0])] if m}
        if not single:
            continue
        p, _ = collections.Counter(single.values()).most_common(1)[0]
        if p not in 'ij':
            continue
        n = 0
        for k, q in single.items():
            sn = G[k].split('|')
            m = TENOR.fullmatch(sn[1]) if q == p and len(sn) == 2 else None
            if m:
                sp, ob, gl, mod, ls, cb = m.groups()
                sn[1] = sp + ('obhh' if ob else '') + gl + mod + 'hh' + ls + ('cbhh' if cb else '')
                G[k] = '|'.join(sn)
                n += 1
        if n:
            out.append(f'R5 ter teneur {p} : hh ajouté sur {n} syllabes ({plain(T[ks[0]]).strip()}…)')


def office(text):
    """The text of a .gabc with the ex officio corrections, and the list of what was changed."""
    head, sep, body = text.rpartition('%%')
    parts = re.split(r'\(([^()]*)\)', body)
    T, G = parts[0:-1:2], parts[1::2]
    out = []
    syllabation(T, out)
    spacing(T, G, out)
    tenor(T, G, out)
    body = ''.join(t + '(' + g + ')' for t, g in zip(T, G)) + parts[-1]
    return head + sep + body, out
