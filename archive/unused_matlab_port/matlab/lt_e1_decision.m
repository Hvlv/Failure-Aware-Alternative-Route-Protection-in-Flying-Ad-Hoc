function out = lt_e1_decision(mode, par, u, P, cands, pos, vel, q, dRem, cfg, model, ageRoute, cbRoute, psrcGraph, fD, fRL)
% LT_E1_DECISION  Port of the 'lt23' branch of the ns-3 driver (docs/23-25), LT+E1 or its matched random control.
%   dec = choose('always_copy'); elig = copy exists AND LT did not flag (risk false);
%   E1 : extra trigger iff elig && pmiss >= par (par = tau = 0.5)
%   RND: extra trigger iff elig && u < par  (u = the uniform draw consumed only when elig; supplied by the caller,
%        because numpy's generator cannot be reproduced in MATLAB)
%   a copy is sent iff LT risk OR extra trigger.
dec = choose_strategy('always_copy', P, cands, pos, vel, q, dRem, cfg);
cp = dec.copy;
elig = ~isempty(cp) && ~dec.risk;
P = P(:)';
qRoute = q(P(1:end - 1)); qRoute = qRoute(:)';
pm = e1_predict(model, qRoute, ageRoute(:)', cbRoute(:)', psrcGraph, fD, fRL);
switch mode
    case 'E1'
        xtr = elig && (pm >= par);
    case 'RND'
        if elig, xtr = (u < par); else, xtr = false; end
    otherwise
        error('mode must be E1 or RND');
end
if ~isempty(cp) && ~(dec.risk || xtr), cp = []; end
out.copy = cp; out.risk = dec.risk; out.elig = elig; out.extra_trig = xtr; out.pmiss = pm; out.dec = dec;
end
