"""3D Gauss-Markov mobility (port of generateMobility.m) and run inputs.

Random numbers come from numpy's Generator(PCG64) seeded by cfg.seed.  They are
NOT the MATLAB streams, so equivalence with MATLAB is established by exported
traces, never by seed (supervisor requirement).
"""
import numpy as np
from .config import Config


def _wrap_pi(a):
    return np.mod(a + np.pi, 2 * np.pi) - np.pi


def generate_mobility(cfg: Config, sim_time: float | None = None):
    """Returns trace [nSteps,N,3], speed [nSteps,N], vel [nSteps,N,3].  Steps are 0-based."""
    rng = np.random.default_rng([cfg.seed, 1])      # stream 1 = mobility
    N, dt = cfg.numUAVs, cfg.dt
    T = cfg.simTime if sim_time is None else sim_time
    nSteps = int(round(T / dt)) + 1
    bounds = np.array([cfg.areaX, cfg.areaY, cfg.areaZ])
    a = cfg.gmAlpha ** dt

    pos = rng.random((N, 3)) * bounds
    s = cfg.speedMin + (cfg.speedMax - cfg.speedMin) * rng.random(N)
    theta = 2 * np.pi * rng.random(N)
    phi = cfg.pitchStd * rng.standard_normal(N)
    sMean, thetaMean = s.copy(), theta.copy()
    phiMean = np.full(N, cfg.pitchMean)

    trace = np.zeros((nSteps, N, 3)); speed = np.zeros((nSteps, N)); vel = np.zeros((nSteps, N, 3))

    def vec(s_, th, ph):
        return np.stack([s_ * np.cos(ph) * np.cos(th), s_ * np.cos(ph) * np.sin(th), s_ * np.sin(ph)], axis=1)

    trace[0] = pos; speed[0] = s; vel[0] = vec(s, theta, phi)
    for k in range(1, nSteps):
        s = a * s + (1 - a) * sMean + np.sqrt(1 - a * a) * cfg.speedStd * rng.standard_normal(N)
        below, above = s < cfg.speedMin, s > cfg.speedMax
        s[below] = 2 * cfg.speedMin - s[below]
        s[above] = 2 * cfg.speedMax - s[above]
        dTh = _wrap_pi(theta - thetaMean)
        dTh = a * dTh + np.sqrt(1 - a * a) * cfg.headingStd * rng.standard_normal(N)
        theta = _wrap_pi(thetaMean + dTh)
        phi = a * phi + (1 - a) * phiMean + np.sqrt(1 - a * a) * cfg.pitchStd * rng.standard_normal(N)
        v = vec(s, theta, phi)
        pos = pos + v * dt
        vMean = vec(sMean, thetaMean, phiMean)
        for ax in range(3):
            lo = pos[:, ax] < 0
            hi = pos[:, ax] > bounds[ax]
            pos[lo, ax] = -pos[lo, ax]; v[lo, ax] = -v[lo, ax]; vMean[lo, ax] = -vMean[lo, ax]
            pos[hi, ax] = 2 * bounds[ax] - pos[hi, ax]; v[hi, ax] = -v[hi, ax]; vMean[hi, ax] = -vMean[hi, ax]
        s = np.sqrt((v ** 2).sum(1)); sS = np.maximum(s, 1e-9)
        theta = np.arctan2(v[:, 1], v[:, 0]); phi = np.arcsin(np.clip(v[:, 2] / sS, -1, 1))
        sMean = np.sqrt((vMean ** 2).sum(1)); sMS = np.maximum(sMean, 1e-9)
        thetaMean = np.arctan2(vMean[:, 1], vMean[:, 0]); phiMean = np.arcsin(np.clip(vMean[:, 2] / sMS, -1, 1))
        trace[k] = pos; speed[k] = s; vel[k] = v
    return trace, speed, vel


def generate_messages(cfg: Config):
    """List of dicts id, src, dst, genTime, deadline (ids 1-based, nodes 0-based)."""
    rng = np.random.default_rng([cfg.seed, 2])      # stream 2 = traffic
    n = int(np.floor(cfg.simTime / cfg.messageIntervalSec + 1e-9)) + 1
    cand = [i for i in range(cfg.numUAVs) if i != cfg.dest()]
    msgs = []
    for m in range(1, n + 1):
        msgs.append(dict(id=m, src=int(cand[rng.integers(len(cand))]), dst=cfg.dest(),
                         genTime=(m - 1) * cfg.messageIntervalSec, deadline=cfg.messageDeadline))
    return msgs


def generate_run_inputs(cfg: Config):
    """Extended trace (traffic window + max deadline + slack) and messages."""
    maxDl = max(cfg.messageDeadline, cfg.maxEvalDeadline)
    trace, speed, vel = generate_mobility(cfg, cfg.simTime + maxDl + cfg.traceSlack)
    return trace, vel, generate_messages(cfg)
