#!/usr/bin/env python3
"""Build the publication manuscript from the supplied Markdown and figure metadata.
Usage: build_manuscript.py BODY_MD OUT_TEX [SOURCE_V8_COUNTS_JSON]
Scientific edits are made in the editable source, not silently during conversion.
"""
import re, sys
from pathlib import Path
src, out = sys.argv[1:3]
md = open(src, encoding='utf-8').read()

# ---------------------------------------------------------------- wording changes (logged)
known = set('’“”–öéäü∼çãáŽžć≠')
extra = {c for c in md if ord(c) > 127} - known
assert not extra, extra

# ---------------------------------------------------------------- inline conversion
SECL = lambda k: 'sec:' + k.replace('.', '-')
TABL = lambda k: 'tab:' + k
FIGL = lambda k: 'fig:' + k
KEY = r'(?:\d|[A-I])(?:\.\d)?'

def inline(t):
    stash = []
    def keep(s):
        stash.append(s); return f'\x00{len(stash) - 1}\x00'
    t = re.sub(r'\$[^$]+\$', lambda m: keep(m.group(0)), t)                                   # math untouched
    t = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', lambda m: keep(r'\href{%s}{%s}' % (m.group(2), esc(m.group(1)))), t)
    t = t.replace('(citations 4–16)', keep(r'\cite{' + ','.join(f'r{i}' for i in range(4, 17)) + '}'))
    t = re.sub(r'\[(\d+(?:, \d+)*)\]', lambda m: keep(r'\cite{' + ','.join('r' + x for x in m.group(1).split(', ')) + '}'), t)
    def pair(m):
        word, a, b = m.group(1), m.group(2), m.group(3)
        return keep(f'{word}~\\ref{{{SECL(a)}}} and~\\ref{{{SECL(b)}}}')
    t = re.sub(r'\b(Sections|sections|Appendices) (' + KEY + r') and (' + KEY + r')(?![\w.]*\d)', pair, t)
    t = re.sub(r'\b(Section|section|Appendix) (' + KEY + r')(?!\d)', lambda m: keep(f'{m.group(1)}~\\ref{{{SECL(m.group(2))}}}'), t)
    t = re.sub(r'\b([Tt]ables) (\d+)( and | to )(\d+)', lambda m: keep(f'{m.group(1)}~\\ref{{{TABL(m.group(2))}}}{m.group(3)}\\ref{{{TABL(m.group(4))}}}'), t)
    t = re.sub(r'\bTable (\d+)\b', lambda m: keep(f'Table~\\ref{{{TABL(m.group(1))}}}'), t)
    t = re.sub(r'\bFigure (\d)\b', lambda m: keep(f'Figure~\\ref{{{FIGL(m.group(1))}}}'), t)
    t = esc(t)
    t = re.sub(r'\*\*(.+?)\*\*', r'\\textbf{\1}', t)
    return re.sub('\x00(\\d+)\x00', lambda m: stash[int(m.group(1))], t)

def esc(t):
    t = t.replace('\\', r'\textbackslash{}')
    for a, b in (('%', r'\%'), ('&', r'\&'), ('#', r'\#'), ('_', r'\_')): t = t.replace(a, b)
    t = t.replace('∼', r'$\sim$').replace('–', '--')
    t = re.sub(r"(?<![\w])'([^']+?)'(?![\w])", r"`\1'", t)                    # 'proposer' (before double quotes, so '' is never re-read)
    t = re.sub(r'"([^"]+)"', r"``\1''", t)                                    # straight double quotes, paired
    assert '"' not in t, t
    return t

def first_sentence_bold(text):
    """'Title sentence. Rest' -> \\textbf{Title sentence.} Rest"""
    m = re.match(r'(.+?[.?])(\s+.*)?$', text, re.S)
    return r'\textbf{' + inline(m.group(1)) + '}' + (inline(m.group(2)) if m.group(2) else '')

# ---------------------------------------------------------------- figures (redrawn in the paper's style, same wording)
TIKZ = {
'figure-1-what-actually-gets-better.png': r'''\begin{tikzpicture}[x=1cm,y=1cm]
\node[lab] at (0,0.95) {1. Revise the answer};
\node[box] (a1) at (-3.1,0) {\textbf{Current answer}\\ Feedback on this task};
\node[box] (a2) at (3.1,0) {\textbf{Better answer}\\ This output improves};
\draw[arr] (a1) -- (a2);
\node[lab] at (0,-1.25) {2. Improve the system};
\node[box] (b1) at (-3.1,-2.2) {\textbf{Current system}\\ Change tools or memory};
\node[box] (b2) at (3.1,-2.2) {\textbf{Revised system}\\ Future work can benefit};
\draw[arr] (b1) -- (b2);
\node[lab] at (0,-3.45) {3. Close the recursive loop};
\node[box] (c1) at (-3.1,-4.4) {\textbf{Revised system}\\ Proposes its next change};
\node[box] (c2) at (3.1,-4.4) {\textbf{Further revision}\\ Becomes a future improver};
\draw[arr] (c1) -- (c2);
\draw[arr] (c2.south) -- ++(0,-0.45) -| (c1.south);
\node[note] at (0,-5.85) {A recursive loop still needs evidence of improvement.};
\end{tikzpicture}''',
'figure-2-protect-the-reference-test-the-change.png': r'''\begin{tikzpicture}[x=1cm,y=1cm]
\node[box, text width=12.2cm] (p) at (0,0) {\textbf{Protected during each trial}\\ Requirements and independent measurements\\ Adoption permissions and a recoverable version};
\node[font=\small] at (0,-1.25) {Changes must be judged against this stable reference.};
\node[box, text width=3.3cm] (a) at (-4.45,-2.55) {\textbf{Propose}\\ Edit permitted\\ parts of the system};
\node[box, text width=3.3cm] (b) at (0,-2.55) {\textbf{Evaluate}\\ Test benefits\\ and regressions};
\node[box, text width=3.3cm] (c) at (4.45,-2.55) {\textbf{Authorize}\\ Apply the agreed\\ adoption policy};
\draw[arr] (a) -- (b); \draw[arr] (b) -- (c);
\node[box, text width=7.2cm] (d) at (0,-4.85) {\textbf{Adopt the accepted revision}\\ Record the version and its evidence};
\draw[arr] (c.south) -- ++(0,-0.5) -| (d.north);
\node[note] at (0,-6.0) {Insufficient evidence or permission? Keep the baseline.};
\end{tikzpicture}''',
'figure-3-can-it-get-better-at-getting-better.png': r'''\begin{tikzpicture}[x=1cm,y=1cm]
\node[box] (a1) at (-3.1,0) {\textbf{Original system}\\ Comparison baseline};
\node[box] (a2) at (3.1,0) {\textbf{Revised system}\\ Candidate improvement};
\node[box] (b1) at (-3.1,-1.95) {\textbf{Improvement rounds}\\ Same resource budget\\ and trial conditions};
\node[box] (b2) at (3.1,-1.95) {\textbf{Improvement rounds}\\ Same resource budget\\ and trial conditions};
\draw[arr] (a1) -- (b1); \draw[arr] (a2) -- (b2);
\node[box, text width=8.0cm] (c) at (0,-4.35) {\textbf{Evaluate the resulting descendants}\\ Fresh tasks and repeated trials\\ Check gains, costs and regressions};
\draw[arr] (b1.south) -- ++(0,-0.45) -| ([xshift=-0.7cm]c.north);
\draw[arr] (b2.south) -- ++(0,-0.45) -| ([xshift=0.7cm]c.north);
\node[note] (q) at (0,-6.0) {Do the revised system's descendants improve more reliably?};
\draw[arr] (c) -- (q);
\node[font=\small] at (0,-6.5) {That is evidence about future improvement capacity.};
\end{tikzpicture}''',
'figure-4-search-flow.png': r'''\begin{tikzpicture}[x=1cm,y=1cm]
\node[box, text width=6.4cm] (l0) at (-3.9,0) {\textbf{arXiv listing search}\\ 26 queries, 655 hits};
\node[box, text width=6.4cm] (l1) at (-3.9,-1.75) {377 records\\ after removing duplicates};
\node[box, text width=6.4cm] (l2) at (-3.9,-3.5) {197 abstracts screened};
\node[box, text width=6.4cm] (l3) at (-3.9,-5.25) {61 full texts assessed};
\node[box, text width=6.4cm] (l4) at (-3.9,-7.0) {31 included};
\draw[arr] (l0) -- (l1);
\draw[arr] (l1) -- node[right, font=\footnotesize] {180 excluded on title} (l2);
\draw[arr] (l2) -- node[right, font=\footnotesize] {136 excluded} (l3);
\draw[arr] (l3) -- node[right, font=\footnotesize] {30 excluded} (l4);
\node[box, text width=6.4cm] (r0) at (3.9,0) {\textbf{Reference lists}\\ 4 surveys and 35 included papers, 1,083 arXiv identifiers};
\node[box, text width=6.4cm] (r1) at (3.9,-1.75) {276 records\\ matching the title filter, not already found};
\node[box, text width=6.4cm] (r2) at (3.9,-3.5) {68 abstracts screened};
\node[box, text width=6.4cm] (r3) at (3.9,-5.25) {24 full texts assessed};
\node[box, text width=6.4cm] (r4) at (3.9,-7.0) {9 included};
\draw[arr] (r0) -- (r1);
\draw[arr] (r1) -- node[right, font=\footnotesize] {205 excluded on title} (r2);
\draw[arr] (r2) -- node[right, font=\footnotesize, align=left] {47 excluded;\\ 3 sent directly} (r3);
\draw[arr] (r3) -- node[right, font=\footnotesize] {15 excluded} (r4);
\node[box, text width=8.4cm] (z) at (0,-9.0) {\textbf{41 systems}, with 1 added by hand\\ 28 recursively self-improving, 13 partial};
\draw[arr] (l4.south) -- ++(0,-0.45) -| ([xshift=-0.7cm]z.north);
\draw[arr] (r4.south) -- ++(0,-0.45) -| ([xshift=0.7cm]z.north);
\end{tikzpicture}''',
}
import json, os
if os.path.exists(src + '.figs.json'): TIKZ.update(json.load(open(src + '.figs.json')))
LAYOUT = json.load(open(src + '.layout.json'))          # table number in this Markdown -> layout key

# ---------------------------------------------------------------- tables
TABSPEC = {
    '1': (r'\footnotesize\setlength{\tabcolsep}{3pt}', r'@{}L{2.55cm}L{0.95cm}L{3.0cm}L{0.9cm}L{1.05cm}L{1.2cm}L{1.0cm}L{2.0cm}L{1.05cm}@{}', False, True),
    '2': (r'\footnotesize\setlength{\tabcolsep}{3pt}', r'@{}L{2.9cm}L{5.0cm}L{1.25cm}L{1.3cm}L{1.15cm}L{1.9cm}L{1.2cm}@{}', False, False),
    '3': (r'\footnotesize\setlength{\tabcolsep}{3pt}', r'@{}L{3.3cm}L{1.35cm}L{3.5cm}L{0.95cm}L{1.15cm}L{1.3cm}L{1.05cm}L{2.2cm}@{}', False, True),
    '4': (r'\small', r'@{}L{7.0cm}L{2.5cm}L{2.7cm}L{2.7cm}@{}', False, False),
    '5': (r'\footnotesize', r'@{}L{2.0cm}L{3.6cm}L{5.2cm}L{4.4cm}@{}', True, True),
    '6': (r'\footnotesize', r'@{}L{2.5cm}L{6.5cm}L{6.2cm}@{}', True, True),
    '7': (r'\footnotesize\setlength{\tabcolsep}{3pt}', r'@{}L{2.3cm}L{3.9cm}L{0.95cm}L{1.25cm}L{0.9cm}L{0.85cm}L{1.05cm}L{3.2cm}@{}', False, False),
    '8': (r'\small', r'@{}L{12.3cm}L{2.8cm}@{}', False, False),
    '9': (r'\footnotesize\setlength{\tabcolsep}{3pt}', r'@{}L{4.9cm}L{2.6cm}L{2.6cm}L{2.6cm}L{2.6cm}@{}', True, False),
    '10': (r'\footnotesize\setlength{\tabcolsep}{3pt}', r'@{}L{2.6cm}L{1.7cm}L{1.9cm}L{1.0cm}L{3.5cm}L{1.3cm}L{1.3cm}L{1.2cm}@{}', False, False),
    '11': (r'\footnotesize\setlength{\tabcolsep}{3pt}', r'@{}L{6.0cm}L{3.2cm}L{3.2cm}L{3.2cm}@{}', True, False),
    '12': (r'\footnotesize\setlength{\tabcolsep}{3pt}', r'@{}L{2.9cm}L{3.9cm}L{4.3cm}L{4.5cm}@{}', True, False),
    'G': (r'\footnotesize\setlength{\tabcolsep}{4pt}', r'@{}L{3.6cm}L{7.6cm}L{4.4cm}@{}', True, False),
    'D': (r'\footnotesize\setlength{\tabcolsep}{3pt}', r'@{}L{2.6cm}L{3.7cm}L{4.3cm}L{5.0cm}@{}', True, False),
    'E': (r'\footnotesize\setlength{\tabcolsep}{3pt}', r'@{}L{2.9cm}L{3.9cm}L{4.3cm}L{4.5cm}@{}', True, False),
    'P': (r'\footnotesize\setlength{\tabcolsep}{3pt}', r'@{}L{1.6cm}L{4.2cm}L{3.2cm}L{4.4cm}L{2.1cm}@{}', True, True),
    'C': (r'\footnotesize\setlength{\tabcolsep}{3pt}', r'@{}L{3.0cm}L{4.0cm}L{4.3cm}L{4.6cm}@{}', True, True),
}
def table(rows, num, caption):
    size, spec, spaced, long = TABSPEC[LAYOUT[num]]
    # Keep supplement tables in source order without float overtaking.
    if int(num) >= 8:
        long = True
    spec = spec.replace('L{4.6cm}', 'L{4.56cm}')
    cells = [[inline(c.strip()) for c in r.strip().strip('|').split('|')] for r in rows if not re.match(r'^\|[-|\s]+\|$', r.strip())]
    head = ' & '.join(r'\textbf{' + h.replace('Lineages', r'Line\-ages').replace('Sandbox', r'Sand\-box').replace('Evaluator', r'Eval\-uator').replace('Tampering', r'Tam\-pering').replace('Independent', r'Inde\-pendent') + '}' for h in cells[0]) + r' \\'
    body_rows = []
    for i, r in enumerate(cells[1:]):
        if spaced and i: body_rows.append(r'\addlinespace')
        body_rows.append(' & '.join(r) + r' \\')
    if long:
        L = [r'\begingroup', size, r'\begin{longtable}{' + spec + '}', r'\caption{' + first_sentence_bold(caption) + r'}\label{' + TABL(num) + r'}\\',
             r'\toprule', head, r'\midrule', r'\endfirsthead', r'\toprule', head, r'\midrule', r'\endhead', r'\bottomrule', r'\endfoot'] + body_rows + [r'\end{longtable}', r'\endgroup']
    else:
        L = [r'\begin{table}[htbp]', r'\centering', r'\caption{' + first_sentence_bold(caption) + '}', r'\label{' + TABL(num) + '}', size,
             r'\begin{tabular}{' + spec + '}', r'\toprule', head, r'\midrule'] + body_rows + [r'\bottomrule', r'\end{tabular}', r'\end{table}']
    return '\n'.join(L)

# ---------------------------------------------------------------- block walk
lines = md.split('\n')
assert lines[0].startswith('# ')
body, refs, i, in_refs = [], [], 1, False
open_list = None; app_start = None
def close_list():
    global open_list
    if open_list: body.append(r'\end{' + open_list + '}'); open_list = None
def nxt(j):
    while j < len(lines) and not lines[j].strip(): j += 1
    return j
eqn = 0
while i < len(lines):
    s = lines[i].strip()
    if not s: i += 1; continue
    islist = re.match(r'^(\d+)\. |^- ', s)
    if not islist: close_list()
    if s.startswith('## References'): in_refs = True; i += 1; continue
    if in_refs:
        m = re.match(r'^(\d+)\. (.*)$', s); assert m, s
        refs.append((m.group(1), inline(m.group(2)))); i += 1; continue
    m = re.match(r'^(#{2,3}) ((?:\d|[A-I])(?:\.\d)?) (.*)$', s)
    if m:
        cmd = 'section' if len(m.group(1)) == 2 else 'subsection'
        if m.group(2)[0].isalpha() and app_start is None: app_start = len(body)
        body.append(f'\n\\{cmd}{{{inline(m.group(3))}}}\n\\label{{{SECL(m.group(2))}}}'); i += 1; continue
    if s == '```':
        j = i + 1; code = []
        while lines[j].strip() != '```': code.append(lines[j]); j += 1
        body.append('{\\footnotesize\n\\begin{verbatim}\n' + '\n'.join(code) + '\n\\end{verbatim}\n}'); i = j + 1; continue
    if s.startswith('!['):
        f = re.match(r'!\[[^\]]*\]\(([^)]+)\)', s).group(1)
        j = nxt(i + 1); c = re.match(r'^\*\*Figure (\d):\*\* (.*)$', lines[j].strip()); assert c, lines[j]
        body.append('\n'.join([r'\begin{figure}[htbp]', r'\centering', TIKZ[Path(f).name], r'\caption{' + first_sentence_bold(c.group(2)) + '}', r'\label{' + FIGL(c.group(1)) + '}', r'\end{figure}']))
        i = j + 1; continue
    if s.startswith('|'):
        rows = []
        while i < len(lines) and lines[i].strip().startswith('|'): rows.append(lines[i]); i += 1
        j = nxt(i); c = re.match(r'^\*\*Table (\d+):\*\* (.*)$', lines[j].strip()); assert c, lines[j]
        body.append(table(rows, c.group(1), c.group(2))); i = j + 1; continue
    if s.startswith('$$'):
        eqn += 1
        body.append(r'\begin{equation}' + '\n' + s.strip('$').strip().replace('E[', r'\E[') + '\n' + r'\label{eq:%s}' % ('A' if eqn == 1 else 'G') + '\n' + r'\end{equation}'); i += 1; continue
    if islist:
        kind = 'enumerate' if islist.group(1) else 'itemize'
        if open_list != kind: close_list(); body.append(r'\begin{' + kind + '}'); open_list = kind
        body.append(r'\item ' + inline(re.sub(r'^(\d+\. |- )', '', s))); i += 1; continue
    m = re.match(r'^\*\*([^*]+\.)\*\* (.*)$', s)
    if m: body.append(r'\paragraph{' + inline(m.group(1)) + '}\n' + inline(m.group(2))); i += 1; continue
    m = re.match(r'^(Separation of propose, evaluate, and authorize\.) (.*)$', s)
    if m: body.append(r'\paragraph{' + m.group(1) + '}\n' + inline(m.group(2))); i += 1; continue
    body.append('\n' + inline(s)); i += 1
close_list()
assert len(refs) == 101 and eqn == 2 and app_start is not None

PRE = Path(__file__).resolve().parents[1].joinpath('paper/preamble.tex').read_text()
metadata = json.loads(Path(__file__).resolve().parents[1].joinpath('paper/metadata.json').read_text())
abstract = Path(__file__).resolve().parents[1].joinpath('paper/abstract.txt').read_text().strip()
PRE += '\n' + inline(abstract) + r'\end{minipage}\end{center}' + '\n' + r'\vspace{0.6em}' + '\n'
POST = r'''
\section*{References}
\begingroup
\renewcommand{\section}[2]{}
\fontsize{8.8}{10.25}\selectfont
\setlength{\parskip}{0pt}
\begin{thebibliography}{101}
\setlength{\itemsep}{2pt}
\setlength{\parsep}{0pt}
''' + '\n'.join(f'\\bibitem{{r{n}}} {t}' for n, t in refs) + r'''
\end{thebibliography}
\endgroup

\end{document}
'''
if len(sys.argv) > 3:
    c = json.load(open(sys.argv[3])); gr = c['g']['r']; PRc = c['PR']
    assert (PRc['screened'], c['nR'], c['nc'], c['nPall'], c['nC'], gr['full'], gr['none'], gr['tam'], gr['cd'], gr['n'] - gr['rep'], PRc['ft_e4_db'], PRc['db_ft']) == (653, 28, 22, 13, 28, 10, 8, 7, 7, 18, 20, 61), 'abstract numbers out of date'
    r2, pl, p3 = c['round2'], c['pilot'], c['pilots']
    assert (r2['gF'], r2['ncc'], r2['allfive'], r2['tS_rep'], r2['tamper_check'][0], pl['planted_self_gate']) == (1, 11, ['Hyperagents'], 6, 10, 40), (r2, pl)
    assert (p3['p2_start'], p3['p2_opus_cert'], p3['p3_beat'], p3['p3_beat_conf'], p3['p3_selected'], p3['p3_random'], p3['planted']) == (0.29, 0.79, [7, 20], [5, 14], [0.075, 0.015, 0.12], 0.026, 40), p3
    assert p3['p3_A'][1] < 0 < p3['p3_A'][2], 'abstract says the average lineage does not differ detectably'
END = '\n\\end{document}\n'; assert POST.rstrip().endswith('\\end{document}'); POST = POST.rstrip()[:-len('\\end{document}')]
open(out, 'w', encoding='utf-8').write(PRE + '\n'.join(body[:app_start]) + '\n' + POST + '\n\\clearpage\n\\appendix\n' + '\n'.join(body[app_start:]) + END)
print('blocks', len(body), 'refs', len(refs))

# Synchronize the reading copy and export the retained figure sources.
root = Path(__file__).resolve().parents[1]
figdir = root / 'paper/figures'
figdir.mkdir(exist_ok=True)
(figdir/'tikz.json').write_text(json.dumps(TIKZ,indent=2)+'\n')
heading, rest = md.split('\n',1)
main_part, appendices = rest.split('## A ',1)
appendices, reftext = appendices.split('## References',1)
reading = heading + '\n\n## Abstract\n\n' + abstract + '\n\n' + main_part.strip() + '\n\n## References' + reftext + '\n\n## Technical Supplement\n\n## A ' + appendices
reading = re.sub(r'(!\[[^\]]*\]\()([^/)]+\.png)(\))',r'\1figures/\2\3',reading)
(root/'paper/manuscript.md').write_text(reading.strip()+'\n')
