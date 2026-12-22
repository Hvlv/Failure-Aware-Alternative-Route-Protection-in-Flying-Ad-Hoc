function e = route_eval(route, pos, vel, cfg, dRem, q)
% ROUTE_EVAL  Port of fanet.strategies.RouteEval (delayModel 'backlog' or 'unloaded').
% q: N x 1 reported queue length (packets) of every node.
route = route(:)';
h = cfg.hopMean;
nh = numel(route) - 1;
hd = zeros(1, nh);
for i = 1:nh
    if strcmp(cfg.delayModel, 'backlog'), qq = q(route(i)); else, qq = 0; end
    hd(i) = h * (1 + cfg.serviceScale * qq);
end
f = route_feasibility(route, pos, vel, cfg.communicationRange, hd);
e.route = route; e.hops = nh; e.L = f.L; e.Lcap = min(f.L, cfg.linkCap);
e.T = f.T; e.slack = f.minSlack; e.ok = f.routeOK;
e.feasible = f.routeOK && (f.T <= dRem + 1e-12);
end
