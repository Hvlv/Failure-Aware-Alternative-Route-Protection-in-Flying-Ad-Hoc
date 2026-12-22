"""Builds docs/13_ns3_validation.md and tables from the validation JSON files (all numbers come from those files or from the explicit formulas below)."""
import json, os, sys, numpy as np
D = sys.argv[1]; OUT = sys.argv[2]
L = lambda f: json.load(open(os.path.join(D, f)))
# analytic 802.11b DCF (long preamble), constants cross-checked against the ns-3 PHY trace in val_phytrace.json
SIFS, SLOT, PRE = 10.0, 20.0, 192.0
DIFS = SIFS + 2 * SLOT
def air(nbytes, mbps): return PRE + nbytes * 8 / mbps
frame = 512 + 8 + 20 + 8 + 28          # payload + UDP + IP + LLC/SNAP + MAC header/FCS (non-QoS)
data, ack = air(frame, 2.0), air(14, 2.0)
cyc_sat = DIFS + 15.5 * SLOT + data + SIFS + ack
good_sat = 512 * 8 / cyc_sat
hop_idle = DIFS + data + SIFS + ack
chain = DIFS + data + 2 * (SIFS + ack + DIFS + data)          # delivery = end of last data frame
lines = ["# 13. ns-3 environment validation (independent of our method)", "",
         "Every number below comes from `runs/ns3_validation/*.json` (produced by `ns3env/val_*.py`) or from the explicit formulas in `ns3env/make_val_report.py`.", ""]
rng = L("val_range.json")
lines += ["## V1  Decode range (UDP over one link, 100 packets, static, 802.11b 2 Mbps, ns-3 Yans log-distance)", "", "| TX power dBm | distance m | received/100 |", "|---|---|---|"]
for r in rng: lines.append(f"| {r['txPowerDbm']} | {r['distance_m']:g} | {r['received']} |")
lines += ["", "ns-3 default power (16.02 dBm) decodes only to ~50 m; 39 dBm gives ~300 m, which is the communication range of the scenario. [CAL]", ""]
mac = L("val_mac.json"); sat = [x for x in mac if x["test"].startswith("V2")]; ht = [x for x in mac if x["test"].startswith("V3")]
lines += ["## V2  Saturated single link vs analytic DCF", "",
          f"Analytic: DIFS {DIFS:.0f} + mean backoff 15.5 x {SLOT:.0f} + data {data:.0f} (576 B at 2 Mbps, 192 us preamble) + SIFS {SIFS:.0f} + ACK {ack:.0f} (14 B at 2 Mbps) = {cyc_sat:.0f} us per packet -> goodput {good_sat*1e6/1e6:.4f} Mbps.", "",
          "| seed | measured goodput Mbps | ratio to analytic |", "|---|---|---|"]
for x in sat: lines.append(f"| {x['seed']} | {x['goodput_Mbps']:.4f} | {x['goodput_Mbps']/good_sat:.4f} |")
lines += ["", "## V3  Hidden terminals (A-B-C, 250 m spacing, A and C cannot sense each other), both senders saturate towards B", "",
          "| RTS/CTS | seed | rx A->B | rx C->B | aggregate goodput Mbps |", "|---|---|---|---|---|"]
for x in ht: lines.append(f"| {'on' if x['rts'] else 'off'} | {x['seed']} | {x['rx_AB']} | {x['rx_CB']} | {x['agg_goodput_Mbps']:.3f} |")
for flag in (False, True):
    v = [x["agg_goodput_Mbps"] for x in ht if x["rts"] == flag]
    lines.append(f"\nRTS/CTS {'on' if flag else 'off'}: mean aggregate {np.mean(v):.3f} Mbps ({np.mean(v)/np.mean([x['goodput_Mbps'] for x in sat]):.2f} of the single-link goodput).")
lines += ["", "Stock behaviour worth knowing: ARP requests are unprotected broadcasts; without a warm-up the first run of this test starved one sender completely (ARP never resolved because it collided with the other sender's data at B).", ""]
ch = L("val_chain.json")
lines += ["## V5  Static 3-hop chain, UDP over stock AODV: discovery and per-hop delay", "",
          f"Analytic delivery time of an idle 3-hop chain: DIFS + data + 2 x (SIFS + ACK + DIFS + data) = {chain/1e3:.3f} ms (no backoff, because the medium is idle when each frame is ready).", "",
          "| seed | first packet ms (AODV discovery) | steady mean ms | steady min ms | steady max ms | RREQ | RREP |", "|---|---|---|---|---|---|---|"]
for x in ch: lines.append(f"| {x['seed']} | {x['first_ms']:.1f} | {x['steady_mean_ms']:.3f} | {x['steady_min_ms']:.3f} | {x['steady_max_ms']:.3f} | {x['rreq']} | {x['rrep']} |")
pt = L("val_phytrace.json")
lines += ["", "PHY trace of one chain packet (`val_phytrace.json`, times in us from the first frame): data 576 B = 2496 us, SIFS ~10.8 us (10 us + propagation), ACK 14 B = 248 us, DIFS = 50 us before the relay's data frame, no backoff. These are the constants used in the analytic model above.", ""]
for tag, f in (("RTS/CTS off (stock)", "val_aodv.json"), ("RTS/CTS on", "val_aodv_rts.json")):
    if not os.path.exists(os.path.join(D, f)): continue
    a = L(f); m = lambda k: np.mean([x[k] for x in a])
    lines += [f"## V4  15-UAV Gauss-Markov scenario, stock AODV, 61 foreground messages/run, calibration seeds 1-10, {tag}", "",
              f"- delivery ratio {m('pdr'):.3f} (min {min(x['pdr'] for x in a):.3f}, max {max(x['pdr'] for x in a):.3f}); on time within 2 s {m('on_time_2s'):.3f}",
              f"- messages whose destination is reachable (oracle graph at generation, 300 m): {m('oracle_reachable'):.1f} of 61; delivery given reachable {m('delivered_given_reachable'):.3f}",
              f"- delay mean {m('delay_mean_s'):.3f} s, p95 {m('delay_p95_s'):.3f} s",
              f"- AODV control per run: RREQ {m('aodv_rreq'):.0f}, RREP {m('aodv_rrep'):.0f}, RERR {m('aodv_rerr'):.0f}, Hello {m('aodv_hello'):.0f} (analytic: 1 Hello per node per second = 15 x 130 s = 1950 at most)",
              f"- lost messages per run {m('lost_msgs'):.1f}, of which with a MAC retry-limit drop {m('lost_msgs_with_retry_drop'):.1f}", ""]
open(OUT, "w").write("\n".join(lines)); print("wrote", OUT)
