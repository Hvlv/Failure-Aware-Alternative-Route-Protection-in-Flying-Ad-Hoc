function [pmiss, x] = e1_predict(model, qRoute, ageRoute, cbRoute, psrcGraph, fD, fRL)
% E1_PREDICT  Miss-probability model E1 (docs/23): standardised logistic regression on 8 features.
% Features: [hops, sum reported q, max reported q, f_D, f_RL, Psrc=='graph', mean report age, max cbr].
% qRoute/ageRoute/cbRoute: values for the route nodes except the destination (own queue exact, age 0).
% model: struct with w (9x1), mu (8x1), sd (8x1) as in docs/23_cal23.json ("logit").
n = numel(qRoute);
if n > 0
    sq = sum(qRoute); mq = max(qRoute); ma = mean(ageRoute); mc = max(cbRoute);
else
    sq = 0; mq = 0; ma = 0; mc = 0;
end
x = [n, sq, mq, fD, fRL, double(psrcGraph), ma, mc];
z = (x(:) - model.mu(:)) ./ model.sd(:);
pmiss = 1 / (1 + exp(-(model.w(1) + model.w(2:end)(:)' * z)));
end
