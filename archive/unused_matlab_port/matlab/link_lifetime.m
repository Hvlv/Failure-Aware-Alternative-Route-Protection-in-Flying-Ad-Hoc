function t = link_lifetime(r, u, R)
% LINK_LIFETIME  Time until two nodes with relative position r and relative velocity u
% (3-vectors) leave communication range R (constant-velocity model).  Port of fanet/predict.py.
r = r(:); u = u(:);
a = u' * u;  b = 2.0 * (r' * u);  c = r' * r - R * R;
if c > 0
    t = 0.0; return
end
if a < 1e-12
    t = Inf; return
end
sq = sqrt(b * b - 4 * a * c);
if b >= 0
    q = -0.5 * (b + sq);
    if q == 0, t = 0.0; else, t = c / q; end
else
    t = 0.5 * (sq - b) / a;
end
t = max(t, 0.0);
end
