function f = route_feasibility(route, pos, vel, R, hopDelays)
% ROUTE_FEASIBILITY  Per-hop survival rule: link i must survive until the cumulative end of hop i.
% route: 1-based node indices (row vector); pos, vel: N x 3.  Port of fanet/predict.py.
nh = numel(route) - 1;
if numel(hopDelays) ~= nh
    error('hopDelays must have one entry per hop');
end
linkL = zeros(1, nh);
for e = 1:nh
    linkL(e) = link_lifetime(pos(route(e), :) - pos(route(e + 1), :), vel(route(e), :) - vel(route(e + 1), :), R);
end
if nh > 0, L = min(linkL); else, L = Inf; end
hopEnd = cumsum(hopDelays(:)');
hopOK = linkL >= hopEnd;
f.L = L; f.linkL = linkL; f.hopEnd = hopEnd; f.hopOK = hopOK;
f.routeOK = all(hopOK);
f.T = hopEnd(end);
f.minSlack = min(linkL - hopEnd);
end
