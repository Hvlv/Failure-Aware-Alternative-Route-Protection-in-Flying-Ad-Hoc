function cfg = fanet_config()
% FANET_CONFIG  Decision-layer parameters, identical to the validated Python/ns-3 configuration
% (fanet/config.py defaults used in docs/20-25).  Nothing here is tuned.
cfg.numUAVs            = 15;
cfg.communicationRange = 300.0;   % m   [LIT] Pu 2018 (JarmRout) 300 m; ns-3 TX range set to match
cfg.txTime             = 0.00281; % s   [CAL] measured unloaded per-hop time in ns-3 (docs/13)
cfg.macAccessMax       = 0.0;     % s   [IMPL]
cfg.delayModel         = 'backlog';
cfg.serviceScale       = 1.0;
cfg.mobilityThreshold  = 1.0;     % s   theta_M  [CAL]
cfg.linkCap            = 30.0;    % s   cap on predicted lifetimes  [LIT] Dong 2026 (read via a fetch-tool account)
cfg.messageDeadline    = 2.0;     % s   [CAL] pre-declared deadline
cfg.tauE1              = 0.5;     % E1 trigger threshold [CAL, docs/23]
cfg.forceTrigger       = false;   % diagnostic switch of the Python code, always false
cfg.hopMean            = cfg.txTime + cfg.macAccessMax / 2.0;
end
