import sys,time; sys.path.insert(0,'/home/claude/FANET_PY')
from fanet.config import Config
from fanet.runner import prepare, run_strategy
import pandas as pd
pd.set_option('display.width',250)
rows=[]
def go(tag, r=64, seeds=(1,2,3), **kw):
    for sd in seeds:
        cfg=Config(**({**dict(seed=sd, collisions=True, infoModel='rreq_ch', messageDeadline=2.0, tieBreak='random'), **kw}))
        ex=prepare(cfg,2.0,120.0,r=r,spread='burst')
        s,m=run_strategy(ex,'primary_only',True)
        rows.append(dict(tag=tag,seed=sd,r=r,TDR=s['TDR'],noRoute=s['noRouteShare'],disc=s['discStarted'],ok=s['discOK'],fail=s['discFail'],
            lat=s['discLatMean'],rreqTx=s['rreqTx'],rrepTx=s['rrepTx'],rrepLost=s.get('rrepLost'),bcLoss=s['bcLossShare'],airShare=s['ctrlAirShare'],coll=s.get('collisionCount')))
go('base r0', r=0)
go('base r64')
go('replicaTiming=after_discovery', replicaTiming='after_discovery')
go('replicaTiming=at_gen', replicaTiming='at_gen')
go('ctrlPriority=high', ctrlPriority='high')
go('rreqJitter=5ms', rreqJitter=5e-3)
go('rreqJitter=20ms', rreqJitter=20e-3)
go('rreqTimeout=2s', rreqTimeout=2.0)
go('collisions off (replica load only)', collisions=False)
print(pd.DataFrame(rows).round(4).to_string(index=False))
pd.DataFrame(rows).to_csv('/tmp/rreq_diag.csv',index=False)
