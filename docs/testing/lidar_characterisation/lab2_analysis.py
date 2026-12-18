"""
RPLIDAR A2M12 characterisation - Lab 2 (20 Nov 2026) first-pass analysis.

Input: one CSV per run from `ros2 topic echo /scan --csv --full-length`
(one row per scan: 10 header fields, n ranges, n intensities; n varies per
scan because angle_compensate was off). Board sits at 180 deg in the lidar
frame, so every beam angle is converted to phi = angle measured from the
board line (theta wrapped to [0, 360) minus 180 deg).

Usage: python lab2_analysis.py <folder with csvs> <output folder>
"""
import csv, glob, math, os, sys, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
WIN = 1.5  # default half-window (deg); distance runs use hw(d) instead


def load(path):
    """Return list of (t, phi_deg array, range array, step_deg) per scan.
    NOTE: the rplidar_ros driver (angle_compensate off) trims runs of failed
    readings at the start/end of each scan, which is exactly where our board
    sits (180 deg). Missing beams near 180 deg are therefore failed returns,
    so invalid fractions below are computed against the EXPECTED beam count."""
    scans = []
    with open(path) as f:
        for row in csv.reader(f):
            if not row or not row[0].isdigit():
                continue
            t = int(row[0]) + int(row[1]) * 1e-9
            amin, amax, inc = map(float, row[3:6])
            n = int(round((amax - amin) / inc)) + 1
            rng = np.array([float(x) for x in row[10:10 + n]])
            theta = np.degrees(amin + inc * np.arange(n)) % 360.0
            scans.append((t, theta - 180.0, rng, math.degrees(inc)))
    return scans


def window(scans, lo, hi):
    """Valid readings and counts in a phi window, pooled over scans.
    Returns (perp-distance array, per-scan mean array, invalid fraction)."""
    vals, per_scan, n_all, n_bad = [], [], 0, 0
    for _, phi, r, step in scans:
        m = (phi >= lo) & (phi <= hi)
        rr, pp = r[m], phi[m]
        ok = np.isfinite(rr) & (rr > 0)
        expected = max(m.sum(), (hi - lo) / step)
        n_all += expected; n_bad += expected - ok.sum()
        x = rr[ok] * np.cos(np.radians(pp[ok]))  # perpendicular distance
        vals.append(x)
        if ok.any():
            per_scan.append(x.mean())
    v = np.concatenate(vals) if vals else np.array([])
    return v, np.array(per_scan), (n_bad / n_all if n_all else np.nan)


def hw(d_m, half_width=0.2, cap=5.0):
    """Half-angle (deg) that stays on a board of half-width 0.2 m at distance d."""
    return min(cap, math.degrees(math.atan(half_width / d_m)))


def stats(path, lo=-WIN, hi=WIN):
    s = load(path)
    v, ps, bad = window(s, lo, hi)
    t = np.array([x[0] for x in s])
    return dict(scans=len(s), rate=(len(s) - 1) / (t[-1] - t[0]),
                mean=float(v.mean()) if v.size else np.nan,
                sd=float(v.std(ddof=1)) if v.size > 1 else np.nan,
                n=int(v.size), invalid=float(bad), t0=float(t[0]),
                beams=float(np.mean([360 / x[3] for x in s])))


def f(name):
    return os.path.join(DATA, name)


res = {}

# ---------- Experiment 1: distance ----------
dists = [150, 200, 300, 500, 1000, 2000, 3000, 4000, 6000, 8000]
e1 = []
for d in dists:
    h = hw(d / 1000)
    a = stats(f(f"E1_white_{d}mm_L2_r1.csv"), -h, h)
    r3p = f(f"E1_white_{d}mm_L2_r3.csv")
    b = stats(r3p, -h, h) if os.path.exists(r3p) else None
    e1.append(dict(d=d / 1000, **{k: a[k] for k in ("mean", "sd", "n", "invalid", "rate")},
                   bias=a["mean"] - d / 1000,
                   r3_mean=b["mean"] if b else None, r3_sd=b["sd"] if b else None))
res["E1"] = e1

# log-log fit of sd against d (exclude 0.15 m: below datasheet minimum)
UNRELIABLE = {4.0, 8.0}   # board mostly not seen (88% / 68% dropouts) - check setup before using
fit_pts = [(r["d"], r["sd"]) for r in e1 if 0.2 <= r["d"] <= 6 and r["d"] not in UNRELIABLE]
x, y = np.log([p[0] for p in fit_pts]), np.log([p[1] for p in fit_pts])
A = np.vstack([x, np.ones_like(x)]).T
coef, resid, *_ = np.linalg.lstsq(A, y, rcond=None)
yhat = A @ coef
s2 = ((y - yhat) ** 2).sum() / (len(y) - 2)
se_slope = math.sqrt(s2 / ((x - x.mean()) ** 2).sum())
from math import isfinite
tcrit = {5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306}.get(len(x) - 2, 2.0)
res["E1_fit"] = dict(slope=coef[0], se=se_slope, ci95=(coef[0] - tcrit * se_slope, coef[0] + tcrit * se_slope),
                     intercept=coef[1], n=len(x))

# ---------- Experiment 2: black vs white ----------
e2 = []
for d in [1000, 2000, 4000, 6000, 8000]:
    h = hw(d / 1000)
    w = stats(f(f"E1_white_{d}mm_L2_r3.csv"), -h, h)
    k = stats(f(f"E2_black_{d}mm_L2.csv"), -h, h)
    e2.append(dict(d=d / 1000, w_mean=w["mean"], w_sd=w["sd"], w_inv=w["invalid"],
                   k_mean=k["mean"], k_sd=k["sd"], k_inv=k["invalid"]))
res["E2"] = e2

# ---------- Experiment 3: incidence angle ----------
def board_points(path, rmin, rmax, phiwin=12):
    """Cartesian points (lidar at origin, board line along +x) near 2 m."""
    pts = []
    s = load(path)
    for _, phi, r, _ in s:
        m = np.abs(phi) <= phiwin
        rr, pp = r[m], np.radians(phi[m])
        ok = np.isfinite(rr) & (rr > 0)
        sel = ok & (rr >= rmin) & (rr <= rmax)
        pts.append(np.c_[rr[sel] * np.cos(pp[sel]), rr[sel] * np.sin(pp[sel])])
    return np.vstack(pts), len(s), float(np.mean([x[3] for x in s]))


def line_fit(P, tol=0.05, iters=5):
    """Total-least-squares line with iterative outlier rejection."""
    keep = np.ones(len(P), bool)
    for _ in range(iters):
        c = P[keep].mean(axis=0)
        _, _, vt = np.linalg.svd(P[keep] - c, full_matrices=False)
        d = (P - c) @ vt[1]
        keep = np.abs(d) < max(tol, 3 * d[keep].std())
    c = P[keep].mean(axis=0)
    _, _, vt = np.linalg.svd(P[keep] - c, full_matrices=False)
    return c, vt[0], vt[1], keep


e3 = []
for col in ("white", "black"):
    for a in [0, 15, 30, 45, 60, 75]:
        p = f(f"E3_{col}_2000mm_{a}deg_L2.csv")
        if not os.path.exists(p):
            continue
        P, ns, step = board_points(p, 1.7, 2.6)
        c, direction, normal, keep = line_fit(P)
        resid = (P[keep] - c) @ normal
        ang = abs(math.degrees(math.atan2(direction[0], direction[1])))
        ang = min(ang, 180 - ang)
        e3.append(dict(colour=col, set_angle=a, fit_angle=ang, centre_x=c[0],
                       resid_sd=float(resid.std(ddof=1)), returns_per_scan=keep.sum() / ns, step=step))
res["E3"] = e3

# ---------- Experiment 4: translucent sheets ----------
e4 = []
for mat in ("clearlid", "paper"):
    for tag in ("alone", "board2000", "30deg_board2000", "60deg_board2000"):
        p = f(f"E4_{mat}_1000mm_{tag}_L2.csv")
        s = load(p)
        cnt = dict(sheet=0, board=0, beyond=0, other=0, invalid=0)
        for _, phi, r, step in s:
            m = np.abs(phi) <= 4.0
            cnt["invalid"] += max(0, 8.0 / step - m.sum())  # trimmed (missing) beams = failed returns
            for v in r[m]:
                if not np.isfinite(v) or v <= 0:
                    cnt["invalid"] += 1
                elif 0.85 <= v <= 1.15:
                    cnt["sheet"] += 1
                elif 1.85 <= v <= 2.2:
                    cnt["board"] += 1
                elif v > 2.2:
                    cnt["beyond"] += 1
                else:
                    cnt["other"] += 1
        tot = max(1, sum(cnt.values()))
        e4.append(dict(material=mat, setup=tag, **{k: v / tot for k, v in cnt.items()}))
res["E4"] = e4

# ---------- Baselines and drift ----------
b0, b1 = stats(f("E0_baseline_start_L2.csv"), -5, 5), stats(f("E0_baseline_end_L2.csv"), -5, 5)
res["baseline"] = dict(start_mean=b0["mean"], end_mean=b1["mean"], start_rate=b0["rate"], end_rate=b1["rate"],
                       start_sd=b0["sd"], end_sd=b1["sd"])
drift = []
for name in ["E1_white_2000mm_L2_r1.csv", "E1_white_2000mm_L2_r3.csv", "E3_white_2000mm_0deg_L2.csv"]:
    s = stats(f(name), -hw(2), hw(2)); drift.append(dict(file=name, t0=s["t0"], mean=s["mean"], rate=s["rate"]))
res["drift_2m"] = drift
res["beams_per_scan"] = stats(f("E1_white_2000mm_L2_r1.csv"))["beams"]

json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1, default=float)

# ---------- Figures ----------
d = np.array([r["d"] for r in e1]); bias = np.array([r["bias"] for r in e1]) * 1000
sd = np.array([r["sd"] for r in e1]) * 1000
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ok = np.array([x not in UNRELIABLE for x in d])
ax[0].errorbar(d[ok], bias[ok], yerr=sd[ok], fmt="o", capsize=3, color="#2a6fbb", label="board seen")
ax[0].plot(d[~ok], bias[~ok], "x", color="#d1495b", ms=9, label="board mostly not seen")
ax[0].legend(fontsize=8); ax[0].set_ylim(-50, 300)
ax[0].axhline(0, color="grey", lw=0.8); ax[0].set_xscale("log")
ax[0].set_xlabel("distance (m)"); ax[0].set_ylabel("bias ± σ (mm)")
ax[0].set_title("Exp 1: bias vs distance (white board)")
ax[1].loglog(d[ok], sd[ok], "o", color="#2a6fbb", label="measured σ")
ax[1].loglog(d[~ok], sd[~ok], "x", color="#d1495b", ms=9, label="unreliable (excluded)")
xx = np.linspace(0.2, 8, 50)
ax[1].loglog(xx, 1000 * np.exp(coef[1]) * xx ** coef[0], "-", color="#d1495b",
             label=f"fit 0.2–6 m: σ ∝ d^{coef[0]:.2f} ± {tcrit*se_slope:.2f}")
ax[1].loglog(xx, 1000 * np.exp(coef[1]) * xx ** 2, ":", color="grey", label="d² (triangulation model, same scale at 1 m)")
ax[1].set_xlabel("distance (m)"); ax[1].set_ylabel("σ single return (mm)")
ax[1].set_title("Exp 1: precision vs distance"); ax[1].legend()
from matplotlib.ticker import FixedLocator, NullLocator, FixedFormatter
for a_ in ax:
    a_.grid(alpha=.3, which="major")
    a_.xaxis.set_major_locator(FixedLocator([0.15, 0.3, 0.5, 1, 2, 4, 8]))
    a_.xaxis.set_major_formatter(FixedFormatter(["0.15", "0.3", "0.5", "1", "2", "4", "8"]))
    a_.xaxis.set_minor_locator(NullLocator())
fig.tight_layout(); fig.savefig(os.path.join(OUT, "exp1_distance.png"), dpi=150)

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
e2 = [r for r in e2 if r["d"] not in UNRELIABLE]   # 4 m and 8 m: board mostly not seen
dd = [r["d"] for r in e2]
ax[0].plot(dd, [r["w_sd"] * 1000 for r in e2], "o-", label="white", color="#888")
ax[0].plot(dd, [r["k_sd"] * 1000 for r in e2], "s-", label="dark navy", color="#1d3557")
ax[0].set_xlabel("distance (m)"); ax[0].set_ylabel("σ (mm)"); ax[0].set_title("Exp 2: noise (4 m, 8 m excluded)"); ax[0].legend()
ax[1].plot(dd, [100 * r["w_inv"] for r in e2], "o-", label="white", color="#888")
ax[1].plot(dd, [100 * r["k_inv"] for r in e2], "s-", label="dark navy", color="#1d3557")
ax[1].set_xlabel("distance (m)"); ax[1].set_ylabel("invalid returns (%)"); ax[1].set_title("Exp 2: dropouts (4 m, 8 m excluded)"); ax[1].legend()
for a_ in ax: a_.grid(alpha=.3)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "exp2_material.png"), dpi=150)

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for col, mk, c in (("white", "o", "#888"), ("black", "s", "#1d3557")):
    rows = [r for r in e3 if r["colour"] == col]
    rr = [r for r in rows if r["resid_sd"] < 0.05]
    ax[0].plot([r["fit_angle"] for r in rr], [r["resid_sd"] * 1000 for r in rr], mk + "-", color=c, label=col)
    ax[1].plot([r["fit_angle"] for r in rows], [r["returns_per_scan"] for r in rows], mk + "-", color=c, label=col)
ang = np.array([0, 15, 30, 45, 60, 75])
ang = np.linspace(0, 75, 50)
ax[1].plot(ang, ax[1].get_lines()[0].get_ydata()[0] * np.cos(np.radians(ang)), ":", color="#d1495b", label="geometry only (∝ cos α)")
ax[0].set_xlabel("measured board angle α (deg, from line fit)"); ax[0].set_ylabel("scatter about fitted line (mm)"); ax[0].set_title("Exp 3: precision vs angle")
ax[1].set_xlabel("measured board angle α (deg, from line fit)"); ax[1].set_ylabel("board returns per scan"); ax[1].set_title("Exp 3: returns vs angle")
for a_ in ax: a_.grid(alpha=.3); a_.legend()
fig.tight_layout(); fig.savefig(os.path.join(OUT, "exp3_angle.png"), dpi=150)

fig, ax = plt.subplots(figsize=(10, 4.2))
labels = [f"{r['material']}\n{r['setup'].replace('_board2000', '+board')}" for r in e4]
bottom = np.zeros(len(e4))
for k, c in (("sheet", "#2a6fbb"), ("board", "#f4a261"), ("beyond", "#8ab17d"), ("other", "#bbb"), ("invalid", "#d1495b")):
    vals = np.array([r[k] for r in e4]) * 100
    ax.bar(labels, vals, bottom=bottom, color=c, label={"sheet": "at sheet (~1 m)", "board": "at board (~2 m)",
           "beyond": "beyond 2.2 m", "other": "other", "invalid": "invalid"}[k]); bottom += vals
ax.set_ylabel("% of returns within ±4°"); ax.set_title("Exp 4: what the lidar sees through translucent sheets")
ax.legend(fontsize=8, ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.25)); plt.xticks(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "exp4_translucent.png"), dpi=150)
print(json.dumps(res, indent=1, default=float))
