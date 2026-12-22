"""Builds docs/16_novelty_matrix.csv and docs/16_novelty_assessment.md from the template + saved PoC outputs (no numbers typed twice)."""
import csv, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, 'docs')
H = ['paper', 'setting', 'decision', 'a_deadline_and_p_primary_fail', 'b_conditional_backup_success', 'c_correlated_failure', 'd_airtime_or_tx_cost', 'e_externality_other_traffic', 'f_explicit_budget', 'closed_loop_wireless_validation', 'read', 'evidence']
M = [
 ['Dong 2026 Predictive-Q Dual-Path (doi 10.32604/cmc.2026.084301)', 'UAV swarm, MATLAB, SINR link model', 'split when link PDR < 0.75 and Q2 >= 0.5 Q1 (Eq. 20); kill backup (Eq. 21)', 'P (link PDR proxy; no deadline)', 'N', 'N (backup = 2nd-best neighbour, no disjointness)', 'P (Eq. 23 bound reported, not used to decide)', 'N (interference from external emitters only)', 'N', 'N (MATLAB)', 'full text via fetch account; tables not visible', 'Eqs. 18, 20, 21, 23'],
 ['RAPID: Balasubramanian 2010 (doi 10.1109/tnet.2009.2036365)', 'bus DTN, trace-driven', 'replicate by marginal utility per byte', 'Y (U_i = P(a(i) < L(i)-T(i)))', 'N (replica delays independent, Assumption 2)', 'N (stated limitation)', 'Y (bytes per transfer opportunity, storage)', 'P (utility ranking across packets, no MAC)', 'Y (transfer-opportunity size)', 'N (DTN testbed)', 'full text via fetch account', 'Eqs. 2, 5, 7-9'],
 ['R3: Tie 2011 (doi 10.1145/2030613.2030634)', 'mesh and bus testbeds, QualNet', 'replicate if D_1,i < 0.9 E[X_1], max 2 paths', 'P (delay distributions, no deadline)', 'N (independent paths)', 'N (states model ignores load and interference)', 'P (reactive load switch at 2x estimate)', 'P (reactive; queues 3x with SWITCH)', 'N', 'P (testbed and emulation)', 'full text via fetch account', 'Eqs. 1-3, 7'],
 ['Chuat 2017 (doi 10.1109/dsn.2017.32)', 'two-path ns-3', 'LP over first path i / retransmit path j', 'Y (p_l, Eq. 12, delta)', 'P (1 - tau_i tau_j, independent)', 'N (stated limitation)', 'Y (per-bit cost, budget mu, Eq. 7)', 'N (per-path bandwidth caps only)', 'Y (bandwidth, cost)', 'P (ns-3, 2 paths)', 'arXiv 1706.05867 via fetch account', 'Eqs. 2-3, 7, 10, 12'],
 ['RATIO: Lei 2026 (arXiv 2606.17481)', 'vehicular, SUMO + ns-3 802.11p, preprint', 'min load s.t. PDR >= tau per flow, capacity (Eq. 8); H-RATIO heuristic', 'Y (Cantelli bound on delay)', 'N (independence across paths)', 'N', 'Y (total transmission load)', 'P (via link load only)', 'P (capacity, utilisation cap)', 'Y (ns-3)', 'full text via fetch account (about 97 %)', 'Eq. 8; Pi +0.2 / -; 0.9 utilisation'],
 ['Segura 2022 (doi 10.3390/s22020587)', '5G NR factory, ns-3 5G-LENA', 'duplicate when RF-predicted latency > 2 ms', 'P (predicted latency threshold)', 'N', 'N (notes duplication needs uncorrelated links)', 'P (count of duplicates)', 'N (motivated, not measured)', 'N', 'Y (ns-3)', 'full text via fetch account', 'no equations'],
 ['Alvarez-Merino 2026 (arXiv 2604.24352; IEEE OJ-COMS per arXiv record)', 'rural 5G multi-connectivity, offline replay', 'duplicate when RSRP/power/latency thresholds are crossed', 'P (thresholds)', 'N', 'P (indirect evidence only)', 'Y (overhead fraction)', 'N', 'N', 'N (trace replay)', 'first about 80 % read (not read in full)', 'thresholds -100 dBm, 21 dBm, 150 ms'],
 ['Wang 2026 Feedback-Guided Frame Replication (doi 10.20944/preprints202611.2003.v1)', 'two Wi-Fi paths, openwifi testbed, preprint (not peer reviewed)', 'ledger admission, backup release with budget', 'Y (10 ms deadline, remaining lifetime)', 'N', 'N', 'P (AP submissions per original)', 'P (measured empirically)', 'Y (B_backup, Eq. 6)', 'Y (hardware testbed)', 'first about 70 % read (not read in full)', 'Eqs. 4-8'],
 ['JarmRout: Pu 2018 (doi 10.1109/ACCESS.2018.2879758)', 'FANET, OMNeT++ 802.11p', 'always two node-disjoint paths', 'N', 'N', 'P (spatial separation proxy for regional jamming)', 'N (no overhead model)', 'P (traffic-load term in path priority)', 'N', 'P (OMNeT++)', 'full text via fetch account', 'Eqs. 5-12'],
 ['CCAT: Wu 2021 (doi 10.1155/2021/8580795)', 'FANET multi-copy routing', 'copy count controlled by transmit prediction and connectivity', 'not assessed (abstract only)', 'not assessed', 'not assessed', 'not assessed', 'not assessed', 'not assessed', 'not assessed', 'abstract and record only (not read in full)', 'abstract'],
 ['QTAR: Arafat 2022 (doi 10.1109/jiot.2021.3089759)', 'FANET Q-learning routing, two-hop info', 'next-hop selection (no duplication per abstract)', 'N', 'N', 'N', 'N', 'N', 'N', 'P (simulation)', 'abstract and record only (not read in full)', 'abstract'],
 ['Cui 2002 (doi 10.1109/icnp.2002.1181411)', 'wired overlay networks', 'choose backup path minimising joint failure probability', 'N', 'Y (joint failure of primary and backup)', 'Y (correlated link failure model)', 'N', 'N', 'N', 'N', 'abstract only (not read in full)', 'abstract'],
]
with open(os.path.join(D, '16_novelty_matrix.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(H); w.writerows(M)
def short(x): return 'n/a' if x.startswith('not assessed') else x.split(' ')[0]
def link(name):
    nm = name.split(' (')[0]; m = re.search(r'doi (\S+?)\)', name); a = re.search(r'arXiv (\d{4}\.\d{5})', name)
    url = ('https://doi.org/' + m.group(1)) if m else ('https://arxiv.org/abs/' + a.group(1)) if a else None
    return f'[{nm}]({url})' if url else nm
tab = ['| Work | Domain | (a) deadline, P(primary fails) | (b) P(backup ok given primary failed) | (c) correlated failure | (d) airtime/cost | (e) externality | (f) budget | Read |', '|---|---|---|---|---|---|---|---|---|']
for r in M:
    rd = '(not read in full)' if 'not read in full' in r[10] else 'read (fetch account)'
    tab.append('| ' + ' | '.join([link(r[0]), r[1].split(',')[0], short(r[3]), short(r[4]), short(r[5]), short(r[6]), short(r[7]), short(r[8]), rd]) + ' |')
s = open(os.path.join(D, '16_novelty_assessment.template.md')).read()
s = s.replace('<!--MATRIX-->', '\n'.join(tab))
def body(fn, start):
    t = open(os.path.join(D, fn)).read(); i = t.index(start); return t[i:]
s = s.replace('<!--POC12-->', body('16_poc12_offline_output.md', '### PoC1. ').replace('### ', '#### ').replace('\nCAVEAT:', '\nCaveat:'))
s = s.replace('<!--POC3-->', open(os.path.join(D, '16_poc3_closed_loop_output.md')).read().strip().replace('**r=', '#### r=').replace('**  (paired', '  (paired'))
open(os.path.join(D, '16_novelty_assessment.md'), 'w').write(s); print('wrote docs/16_novelty_assessment.md and 16_novelty_matrix.csv', len(s), 'chars')
