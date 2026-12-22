cd /home/claude/FANET_PY
export FANET_WORKERS=2
FANET_TIE=random BURST_ARMS=burst python3 -I experiments/burstiness.py runs/burstiness_tie_random >> logs_burst_random.txt 2>&1
FANET_TIE=fg_first BURST_ARMS=burst python3 -I experiments/burstiness.py runs/burstiness_tie_fg_first >> logs_burst_fg.txt 2>&1
for s in main info policy deadline delay budget theta; do
  FANET_TIE=random python3 -I experiments/strategy_comparison.py $s runs/strategy_$s >> logs_$s.txt 2>&1
done
echo ALLDONE > logs_alldone.txt
