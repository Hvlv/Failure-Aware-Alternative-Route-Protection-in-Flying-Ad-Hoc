function cands = backup_candidates(A, primary, src, dst)
% BACKUP_CANDIDATES  Pool of distinct alternative routes by repeated shortest-path with suppression:
% (a) each primary edge removed, (b) each primary intermediate removed, (c) iterative node-disjoint paths.
% Port of fanet/graph.py::backup_candidates_A.  Returns a cell array of row vectors (1-based nodes).
primary = primary(:)';
inter = primary(2:end - 1);
cands = {};
for e = 1:numel(primary) - 1
    u = primary(e); v = primary(e + 1);
    A2 = A; A2(u, v) = false; A2(v, u) = false;
    cands = cand_add(cands, shortest_path_bfs(A2, src, dst), primary);
end
for k = 1:numel(inter)
    x = inter(k);
    A2 = A; A2(x, :) = false; A2(:, x) = false;
    cands = cand_add(cands, shortest_path_bfs(A2, src, dst), primary);
end
A2 = A; A2(src, dst) = false; A2(dst, src) = false;
blocked = inter;
for it = 1:size(A, 1)
    for k = 1:numel(blocked)
        b = blocked(k); A2(b, :) = false; A2(:, b) = false;
    end
    p = shortest_path_bfs(A2, src, dst);
    if isempty(p), break; end
    cands = cand_add(cands, p, primary);
    blocked = p(2:end - 1);
    if isempty(blocked), break; end
end
end

function cands = cand_add(cands, p, primary)
if isempty(p) || isequal(p, primary), return; end
for k = 1:numel(cands)
    if isequal(cands{k}, p), return; end
end
cands{end + 1} = p;
end
