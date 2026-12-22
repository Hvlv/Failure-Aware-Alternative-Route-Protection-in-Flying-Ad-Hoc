"""Runs every environment-validation script with fresh processes and builds the report.  ~5 min on 2 cores."""
import subprocess, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); OUTD = os.path.join(HERE, "..", "runs", "ns3_validation"); os.makedirs(OUTD, exist_ok=True)
env = dict(os.environ, PYTHONPATH=HERE)
def run(script, extra=(), **e):
    print("running", script, *extra, flush=True)
    subprocess.run([sys.executable, os.path.join(HERE, script), *extra], cwd=OUTD, env=dict(env, **e), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
run("val_range.py"); run("val_mac.py"); run("val_chain.py"); run("val_phytrace.py")
run("val_aodv.py", VAL_OUT="val_aodv.json"); run("val_aodv.py", VAL_OUT="val_aodv_rts.json", VAL_RTS="1")
subprocess.run([sys.executable, os.path.join(HERE, "make_val_report.py"), OUTD, os.path.join(HERE, "..", "docs", "13_ns3_validation.md")], check=True)
