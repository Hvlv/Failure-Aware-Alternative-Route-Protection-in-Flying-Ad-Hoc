function out = choose_strategy(strategy, P, cands, pos, vel, q, dRem, cfg)
% CHOOSE_STRATEGY  Port of fanet.strategies.choose: the six strategies on one shared decision context.
%   strategy: primary_only | lifetime_rule | always_copy | no_shared_relays | spatial_sep | better_single
%   P: primary route (1-based row vector); cands: cell array of candidate routes;
%   pos, vel: N x 3 (reported view); q: N x 1 reported queues; dRem: remaining deadline (s).
% Returns struct: copy (route or []), replace, risk, nFeasible, why, plus Pe / Ce (route evaluations).
Pe = route_eval(P, pos, vel, cfg, dRem, q);
nC = numel(cands);
Ce = cell(1, nC);
for k = 1:nC, Ce{k} = route_eval(cands{k}, pos, vel, cfg, dRem, q); end
risk = ~Pe.ok;
trig = risk || cfg.forceTrigger;
feas = false(1, nC);
for k = 1:nC, feas(k) = Ce{k}.feasible; end
out = struct('copy', [], 'replace', false, 'risk', risk, 'nFeasible', sum(feas), 'why', '', 'Pe', Pe, 'Ce', {Ce});
th = cfg.mobilityThreshold;
if strcmp(strategy, 'primary_only')
    out.why = 'never copies'; return
end
idx = find(feas);
AM = @(k) Ce{k}.Lcap - Pe.Lcap;
switch strategy
    case {'lifetime_rule', 'always_copy'}
        if strcmp(strategy, 'lifetime_rule') && ~trig
            out.why = 'primary not at risk'; return
        end
        pool = idx(arrayfun(@(k) AM(k) >= th - 1e-12, idx));
        if isempty(pool)
            if ~isempty(idx), out.why = 'no feasible backup with A_M>=theta'; else, out.why = 'no feasible backup'; end
            return
        end
        keys = zeros(numel(pool), 2);
        for i = 1:numel(pool), keys(i, :) = [-AM(pool(i)), Ce{pool(i)}.T]; end
        best = pool(lex_argmin(keys));
        out.copy = Ce{best}.route; out.why = 'max A_M';
    case {'no_shared_relays', 'spatial_sep'}
        if ~trig, out.why = 'primary not at risk'; return; end
        pool = idx(arrayfun(@(k) node_disjoint(Pe.route, Ce{k}.route), idx));
        if isempty(pool), out.why = 'no feasible node-disjoint backup'; return; end
        keys = zeros(numel(pool), 2);
        for i = 1:numel(pool)
            c = Ce{pool(i)};
            if strcmp(strategy, 'no_shared_relays')
                keys(i, :) = [c.T, c.hops];
            else
                keys(i, :) = [-spatial_separation(Pe.route, c.route, pos), c.T];
            end
        end
        best = pool(lex_argmin(keys));
        out.copy = Ce{best}.route; out.why = 'node-disjoint';
    case 'better_single'
        if ~trig, out.why = 'primary not at risk'; return; end
        pool = idx(arrayfun(@(k) AM(k) > 0, idx));
        if isempty(pool), out.why = 'no feasible better route'; return; end
        keys = zeros(numel(pool), 2);
        for i = 1:numel(pool), keys(i, :) = [-AM(pool(i)), Ce{pool(i)}.T]; end
        best = pool(lex_argmin(keys));
        out.copy = Ce{best}.route; out.replace = true; out.why = 'replace primary';
    otherwise
        error('unknown strategy %s', strategy);
end
end

function k = lex_argmin(keys)
% first row that is lexicographically smallest (same as Python min() over tuples, first wins ties)
k = 1;
for i = 2:size(keys, 1)
    a = keys(i, :); b = keys(k, :);
    d = find(a ~= b, 1);
    if ~isempty(d) && a(d) < b(d), k = i; end
end
end

function ok = node_disjoint(P, B)
ok = isempty(intersect(P(2:end - 1), B(2:end - 1)));
end

function s = spatial_separation(P, B, pos)
% JarmRout symmetric 3-D path separation; direct route -> link midpoint [IMPL]
rp = refpoints(P, pos); rb = refpoints(B, pos);
d = zeros(size(rp, 1), size(rb, 1));
for i = 1:size(rp, 1)
    for j = 1:size(rb, 1), d(i, j) = norm(rp(i, :) - rb(j, :)); end
end
s = 0.5 * (mean(min(d, [], 2)) + mean(min(d, [], 1)));
end

function r = refpoints(route, pos)
inter = route(2:end - 1);
if ~isempty(inter), r = pos(inter, :); else, r = (pos(route(1), :) + pos(route(end), :)) / 2.0; end
end
