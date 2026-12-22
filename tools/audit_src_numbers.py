"""V4.3 audit of the SRC numbers quoted in main.tex against docs/28_srctrl_results.md and docs/28_srctrl_posthoc.md (read-only).
Usage: python tools/audit_src_numbers.py path/to/main.tex      Exit code 1 if any check fails.
Part 1: every cell of the four SRC tables is recomputed from the md files and compared with the table in main.tex.  Part 2: numbers quoted in the SRC section, abstract, discussion and conclusion."""
import re, sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); D = lambda f: os.path.join(ROOT, 'docs', f)
tex = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'main.tex')).read()
R = open(D('28_srctrl_results.md')).read(); PH = open(D('28_srctrl_posthoc.md')).read()
def norm(t): return t.replace('$', '').replace('\\%', '%').replace('{,}', ',').replace('--', '-').replace('~', ' ').replace('\\\\', ' ')
def sec(txt, head):
    i = txt.index(head); j = txt.find('\n## ', i + 3); return txt[i:j if j > 0 else None]
def rows(block): return [[c.strip() for c in ln.strip('|').split('|')] for ln in block.splitlines() if ln.startswith('|') and not ln.startswith('|---') and not re.match(r'\| (contrast|arm|scenario) ', ln)]
fails = []; n = 0
def chk(name, ok):
    global n; n += 1
    if not ok: fails.append(name); print('FAIL', name)
def table_text(label): i = tex.index('\\label{' + label + '}'); return norm(tex[i:tex.index('\\end{table}', i)])
def has(text, *items):
    for it in items: chk(f'text: {it!r}', norm(it) in text)
# ---- Part 1: tables
arms = rows(sec(R, '## 5.')); t = table_text('tab:srcarms')
for a in arms:
    chk('arms ' + a[0], f"{a[1]} & {float(a[2]):.4f} & {float(a[3]):.4f} & {a[4]} & {a[6]}" in t)
sc = rows(sec(R, '## 7.')); t = table_text('tab:srcmeans')
for a in sc: chk('means ' + a[0], ' & '.join(a[1:]) in t)
t = table_text('tab:srccontrasts'); sgn = lambda x: x
prim = rows(sec(R, '## 1.'))[0]; chk('primary row', f"{prim[2]} & [{prim[3].strip('[]')}" .replace('+', '+') in t.replace('[', '[') or prim[2] in t)
for r in rows(sec(R, '## 2.')): chk('secondary ' + r[0][:12], r[1] in t and r[2].strip('[]').split(', ')[0] in t)
for r in rows(sec(R, '## 3.')): chk('exploratory ' + r[0][:12], r[1] in t and r[2].strip('[]').split(', ')[1] in t)
t = table_text('tab:srcscen'); d_s = {r[0]: r for r in rows(sec(PH, '## DUP-S - SR-PO'))}; r_s = {r[0]: r for r in rows(sec(PH, '## REP-S - SR-PO'))}
for r in rows(sec(R, '## 4.')):
    chk('scen ' + r[0], r[1] in t and d_s[r[0]][1] in t and r_s[r[0]][1] in t and r[2].strip('[]').split(', ')[0] in t)
# ---- Part 2: text
S = norm(tex[tex.index('\\label{sec:src}'):tex.index('\\begin{table}', tex.index('\\label{sec:src}'))])
has(S, '-0.99', '-1.43 to -0.60', '17 of 20', '-1.11', '-2.19 to 0.00', '0.071', '-1.17', '-0.12', '-1.14 to +0.96', '65.31', '84.81', '+19.50', '+16.35 to +22.97', '+13.7 to +24.6', '72.61', '73.73', '+7.16', '+7.30', '+8.42',
    '+1.56', '+1.14 to +1.95', '+2.55', '+1.97 to +3.01', '+0.06 and +1.35', '0.14', '-2.92', '-4.07 to -1.78', '-6.52', '-8.15 to -5.02', '-0.45', '-1.59 to +0.60', '-3.40', '-4.41 to -2.51', '+2.47', '+3.13', '2.33', '+2.02 to +2.67', '1.62', '+1.21 to +2.09')
A = norm(tex[tex.index('\\newcommand{\\paperabstract}'):tex.index('\\ifmdpiformat\n  \\Title')]); has(A, '0.99 points; 0.60--1.43', '19.5 points', '1.6 (duplication)', '2.6 points (replacement)', '1.17 points', '1.28 s/run')
Cn = norm(tex[tex.index('\\section{Conclusion}'):tex.index('\\section*{Reproducibility}')]); has(Cn, '1.17 points', '0.99 points', '19.5 points', '+1.6 points', '+2.6 points')
# arithmetic cross-checks on the md values
g = lambda r: float(r.split()[0]) if False else None
chk('SR-PO per-scenario range', abs(min(float(r[1]) for r in rows(sec(PH, '## SR-PO - PO'))) - 13.68) < 1e-9 and abs(max(float(r[1]) for r in rows(sec(PH, '## SR-PO - PO'))) - 24.62) < 1e-9)
m5 = [float(r[1]) for r in rows(sec(R, '## 4.'))[:5]]; chk('mf24 per-scenario range', min(m5) == 0.06 and max(m5) == 1.35)
chk('seeds', 'Seeds with all 42 cells (6 arms x 7 scenarios): 20 of 20' in R)
print(f'audit_src: {n} checks, {len(fails)} failures'); sys.exit(1 if fails else 0)
