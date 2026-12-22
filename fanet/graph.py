"""Connectivity graph, min-hop routes and backup candidates (ports of
buildConnectivityGraph, selectPrimaryRoute, generateBackupCandidates).

Tie-breaking rule (made explicit for the MATLAB migration): breadth-first search,
neighbours visited in ascending node index, first-discovered parent kept.
MATLAB's shortestpath may break ties differently, so the migration package
exports the routes chosen here and MATLAB must reproduce them from the
exported rule or be given them directly.
"""
import numpy as np
from collections import deque


def adjacency(pos: np.ndarray, R: float) -> np.ndarray:
    d = np.linalg.norm(pos[:, None, :] - pos[None, :, :], axis=2)
    A = (d <= R) & (d > 0)
    return A


def shortest_path(A: np.ndarray, src: int, dst: int):
    """Min-hop path as a list of nodes, [] if none.  Deterministic tie-break (see module doc)."""
    N = A.shape[0]
    if src == dst:
        return [src]
    par = -np.ones(N, dtype=int); par[src] = src
    q = deque([src])
    while q:
        u = q.popleft()
        for v in np.flatnonzero(A[u]):
            if par[v] < 0:
                par[v] = u
                if v == dst:
                    path = [int(dst)]
                    while path[-1] != src:
                        path.append(int(par[path[-1]]))
                    return path[::-1]
                q.append(int(v))
    return []


def select_primary(pos, cfg, src, dst):
    return select_primary_A(adjacency(pos, cfg.communicationRange), src, dst)


def select_primary_A(A, src, dst):
    p = shortest_path(A, src, dst)
    if not p:
        return dict(exists=False, route=[], hopCount=float("nan"))
    return dict(exists=True, route=p, hopCount=len(p) - 1)


def _add(cands, p, primary):
    if p and p != primary and p not in cands:
        cands.append(p)


def backup_candidates(pos, cfg, primary, src, dst):
    """Pool of distinct alternatives by repeated shortest-path with suppression
    ((a) each primary edge, (b) each primary intermediate, (c) all intermediates then each found path's).  [IMPL]"""
    return backup_candidates_A(adjacency(pos, cfg.communicationRange), primary, src, dst)


def backup_candidates_A(A, primary, src, dst):
    inter = primary[1:-1]
    cands = []
    for e in range(len(primary) - 1):
        u, v = primary[e], primary[e + 1]
        A2 = A.copy(); A2[u, v] = A2[v, u] = False
        _add(cands, shortest_path(A2, src, dst), primary)
    for x in inter:
        A2 = A.copy(); A2[x, :] = False; A2[:, x] = False
        _add(cands, shortest_path(A2, src, dst), primary)
    A2 = A.copy(); A2[src, dst] = A2[dst, src] = False
    blocked = list(inter)
    for _ in range(A.shape[0]):
        for b in blocked:
            A2[b, :] = False; A2[:, b] = False
        p = shortest_path(A2, src, dst)
        if not p:
            break
        _add(cands, p, primary)
        blocked = p[1:-1]
        if not blocked:
            break
    out = dict(candidates=cands, count=len(cands),
               hopCounts=[len(c) - 1 for c in cands],
               nodeDisjoint=[not (set(inter) & set(c[1:-1])) for c in cands])
    return out
