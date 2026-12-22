function A = adjacency_matrix(pos, R)
% ADJACENCY_MATRIX  Connectivity graph: nodes within range R (d > 0).  Port of fanet/graph.py.
n = size(pos, 1);
A = false(n, n);
for i = 1:n
    for j = 1:n
        d = norm(pos(i, :) - pos(j, :));
        A(i, j) = (d <= R) && (d > 0);
    end
end
end
