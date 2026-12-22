function path = shortest_path_bfs(A, src, dst)
% SHORTEST_PATH_BFS  Min-hop path ([] if none).  Tie-break rule shared with Python/ns-3 side:
% breadth-first search, neighbours visited in ascending node index, first-discovered parent kept.
% (MATLAB's shortestpath may break ties differently, therefore it is NOT used.)
N = size(A, 1);
if src == dst, path = src; return; end
par = zeros(1, N); par(src) = src;
queue = src; head = 1;
path = [];
while head <= numel(queue)
    u = queue(head); head = head + 1;
    nb = find(A(u, :));              % ascending order
    for v = nb
        if par(v) == 0
            par(v) = u;
            if v == dst
                path = dst;
                while path(1) ~= src
                    path = [par(path(1)), path];
                end
                return
            end
            queue(end + 1) = v; %#ok<AGROW>
        end
    end
end
end
