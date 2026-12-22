function run_golden_tests(ovr)
% RUN_GOLDEN_TESTS  Equivalence test of the MATLAB/Octave decision layer against decisions logged inside ns-3 runs.
%   1. golden/decisions_ns3.json      (seeds 1-3; six strategies; inputs pos, vel, q, P; outputs risk, copy, replace)
%   2. golden/decisions_lt23_ns3.json (seeds 5171-5172; six strategies + LT+E1 + matched random; reported view as input)
% Node ids in the JSON are 0-based; the port uses 1-based ids (converted at this boundary only).
% Tested with GNU Octave 8.4 (MATLAB itself was not available); the code uses no Octave-only syntax.
here = fileparts(mfilename('fullpath'));
addpath(here);
cfg = fanet_config();
if nargin > 0   % sensitivity (mutation) check: deliberately perturbed parameters must make the test FAIL
    f = fieldnames(ovr); for k = 1:numel(f), cfg.(f{k}) = ovr.(f{k}); end
    fprintf('*** MUTATION CHECK with overrides applied ***\n');
end
model = jsondecode(fileread(fullfile(here, 'e1_model.json')));
model = model.logit;
tot = struct('n', 0, 'bad', 0);
fprintf('--- test 1: golden/decisions_ns3.json (six strategies, normal load) ---\n');
G1 = jsondecode(fileread(fullfile(here, '..', 'golden', 'decisions_ns3.json')));
r1 = run_set(G1.decisions, cfg, model, false);
fprintf('decisions %d | decision mismatches %d | route/graph mismatches %d (primary %d, candidates %d)\n', r1.n, r1.decBad, r1.graphBad, r1.primBad, r1.candBad);
fprintf('--- test 2: golden/decisions_lt23_ns3.json (reported view; six strategies + LT+E1 + random) ---\n');
G2 = jsondecode(fileread(fullfile(here, '..', 'golden', 'decisions_lt23_ns3.json')));
r2 = run_set(G2.decisions, cfg, model, true);
fprintf('decisions %d | decision mismatches %d | route/graph mismatches %d (primary %d, candidates %d)\n', r2.n, r2.decBad, r2.graphBad, r2.primBad, r2.candBad);
fprintf('LT+E1/RND rows: %d | E1 pmiss max |diff| %.3g | pmiss mismatches (>1e-9) %d | elig/extra_trig mismatches %d\n', r2.nE, r2.pmaxdiff, r2.pmBad, r2.xtrBad);
fprintf('per-strategy decisions tested:\n');
names = fieldnames(r2.byStrat);
for k = 1:numel(names), fprintf('  %-18s %5d\n', strrep(names{k}, '_', '_'), r2.byStrat.(names{k})); end
total_bad = r1.decBad + r2.decBad + r2.pmBad + r2.xtrBad;
if total_bad == 0
    fprintf('RESULT: PASS (all %d decisions reproduced exactly)\n', r1.n + r2.n);
else
    fprintf('RESULT: FAIL (%d mismatches)\n', total_bad);
end
end

function r = run_set(D, cfg, model, reported)
r = struct('n', 0, 'decBad', 0, 'graphBad', 0, 'primBad', 0, 'candBad', 0, 'nE', 0, 'pmaxdiff', 0, 'pmBad', 0, 'xtrBad', 0, 'byStrat', struct());
nD = numel(D);
shown = 0;
for i = 1:nD
    if iscell(D), d = D{i}; else, d = D(i); end
    strat = d.strategy;
    pos = d.pos; vel = d.vel; q = d.q(:);
    if ~isnumeric(pos), pos = cell2mat(pos); end
    P = d.P(:)' + 1; src = P(1); dst = P(end);
    cands = to_routes(d.candidates);
    A = adjacency_matrix(pos, cfg.communicationRange);
    r.n = r.n + 1;
    key = regexprep(strat, '[^A-Za-z0-9]', '_');
    if isfield(r.byStrat, key), r.byStrat.(key) = r.byStrat.(key) + 1; else, r.byStrat.(key) = 1; end
    % graph layer: candidate generation from the primary; primary from BFS when it came from the graph
    if ~strcmp(strat, 'primary_only') && ~is_lt(strat)
        mine = backup_candidates(A, P, src, dst);
        if ~routes_equal(mine, cands), r.candBad = r.candBad + 1; r.graphBad = r.graphBad + 1; end
    end
    if is_lt(strat) || ~strcmp(strat, 'primary_only')
        % for lt23 rows the logged candidate list is the one choose() saw
        mine = backup_candidates(A, P, src, dst);
        if is_lt(strat) && ~routes_equal(mine, cands), r.candBad = r.candBad + 1; r.graphBad = r.graphBad + 1; end
    end
    if strcmp(d.Psrc, 'graph')
        pb = shortest_path_bfs(A, src, dst);
        if ~isequal(pb, P), r.primBad = r.primBad + 1; r.graphBad = r.graphBad + 1; end
    end
    D_rem = cfg.messageDeadline;
    if reported && isfield(d, 'D') && ~isempty(d.D), D_rem = d.D; end
    expCopy = []; if ~isempty(d.copy), expCopy = d.copy(:)' + 1; end
    if is_lt(strat)
        tok = strsplit(strat(6:end), '@'); mode = tok{1}; par = str2double(tok{2});
        u = 0; if strcmp(mode, 'RND') && ~isempty(d.u_rnd), u = d.u_rnd; end
        m = d.m23;
        out = lt_e1_decision(mode, par, u, P, cands, pos, vel, q, D_rem, cfg, model, m.age, m.cb, strcmp(m.Psrc, 'graph'), m.f_D, m.f_RL);
        ok = isequal(out.copy, expCopy) && (out.risk == d.risk) && (out.elig == d.elig) && (out.extra_trig == d.extra_trig);
        if ~isequal(out.elig, d.elig) || ~isequal(out.extra_trig, d.extra_trig), r.xtrBad = r.xtrBad + 1; end
        r.nE = r.nE + 1;
        dp = abs(out.pmiss - d.pmiss); r.pmaxdiff = max(r.pmaxdiff, dp);
        if dp > 1e-9, r.pmBad = r.pmBad + 1; end
        % reported queues of the route nodes must equal the logged feature vector
        qr = q(P(1:end - 1))'; if max(abs(qr - m.q(:)')) > 1e-12, r.pmBad = r.pmBad + 1; end
    else
        out = choose_strategy(strat, P, cands, pos, vel, q, D_rem, cfg);
        ok = isequal(out.copy, expCopy) && (out.risk == d.risk) && (out.replace == d.replace);
    end
    if ~ok
        r.decBad = r.decBad + 1;
        if shown < 5, fprintf('  MISMATCH #%d: %s msg %d: expected copy [%s] got [%s]\n', i, strat, d.msg, num2str(expCopy), num2str(out.copy)); shown = shown + 1; end
    end
end
end

function t = is_lt(s)
t = strncmp(s, 'lt23:', 5);
end

function c = to_routes(x)
% jsondecode gives [] , an n x k matrix (equal-length routes) or a cell array (unequal lengths)
if isempty(x), c = {}; return; end
if iscell(x)
    c = cellfun(@(v) v(:)' + 1, x, 'UniformOutput', false);
else
    c = cell(1, size(x, 1));
    for k = 1:size(x, 1), c{k} = x(k, :) + 1; end
end
end

function e = routes_equal(a, b)
e = (numel(a) == numel(b));
if ~e, return; end
for k = 1:numel(a), if ~isequal(a{k}, b{k}), e = false; return; end, end
end
