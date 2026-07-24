"""
04_irf_resilience.py  –  Lemur Bond
======================================
Stochastic Impulse Response Function (IRF), AR(1) dynamics,
resilience metrics T_R(τ) and π_τ, distribution at t=10.

Outputs
-------
fig_04a_irf_main.png              – Stochastic IRF (main figure)
fig_04b_resilience_metrics.png    – T_R(τ) and π_τ vs. rho and sigma
fig_04c_distribution_horizons.png – ΔI distribution at multiple horizons
table_04_resilience.csv           – T_R and π_τ by scenario
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from scipy.stats import gaussian_kde
from config import set_style, PARAMS, irf_mean

set_style()
OUT  = os.path.dirname(__file__)
p    = PARAMS
np.random.seed(42)

# ── IRF parameters ─────────────────────────────────────────────────────────
T_IRF   = 20
N_SIM   = 1_000
delta_0 = -0.15     # initial shock (eq. ar1 / irfmean)
t_irf   = np.arange(T_IRF + 1, dtype=float)

def simulate_ar1(rho, sigma, delta_0, T, N):
    """Simulate N AR(1) paths over T periods. Eq. (ar1)."""
    paths = np.zeros((N, T + 1))
    paths[:, 0] = delta_0
    for s in range(1, T + 1):
        paths[:, s] = rho * paths[:, s - 1] + sigma * np.random.randn(N)
    return paths

paths = simulate_ar1(p['rho'], p['sigma'], delta_0, T_IRF, N_SIM)

# ── Empirical statistics ────────────────────────────────────────────────────
mean_p   = paths.mean(axis=0)
median_p = np.median(paths, axis=0)
ci90_lo  = np.percentile(paths, 5,    axis=0)
ci90_hi  = np.percentile(paths, 95,   axis=0)
ci75_lo  = np.percentile(paths, 12.5, axis=0)
ci75_hi  = np.percentile(paths, 87.5, axis=0)
irf_th   = irf_mean(t_irf, delta_0, p['rho'])

# ── Resilience metrics Eq. (reversion) and (probcrit) ──────────────────────
tau = -0.05   # normality threshold

def time_to_recovery(irf_arr, tau):
    """T_R(τ) = min{t : E[ΔI_t] ≥ τ}. Eq. (reversion)."""
    above = np.where(irf_arr >= tau)[0]
    return int(above[0]) if len(above) > 0 else len(irf_arr) - 1

def prob_critical(paths, tau, T):
    """π_τ = P(min_{0≤s≤T} ΔI_s < τ). Eq. (probcrit)."""
    return np.mean(paths[:, :T+1].min(axis=1) < tau)

T_R  = time_to_recovery(mean_p, tau)
pi_t = prob_critical(paths, tau, T_IRF)

print(f"Recovery time T_R(τ={tau}) = {T_R} years")
print(f"Critical probability π_τ   = {pi_t*100:.1f}%")

# ═══════════════════════════════════════════════════════════════════════════
# Fig 04a – Main IRF figure
# ═══════════════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(11, 6.2))
ax  = fig.add_axes([0.09, 0.12, 0.52, 0.80])

# Individual trajectories
subset = np.random.choice(N_SIM, 300, replace=False)
for i in subset:
    ax.plot(t_irf, paths[i], color='#999999', lw=0.22, alpha=0.30, zorder=1)

# Confidence intervals
ax.fill_between(t_irf, ci90_lo, ci90_hi, color='lightsteelblue',
                alpha=0.45, label='90% CI', zorder=2)
ax.fill_between(t_irf, ci75_lo, ci75_hi, color='slateblue',
                alpha=0.45, label='75% CI', zorder=3)

# Reference lines
ax.axhline(0, color='black', lw=0.9, zorder=4)
ax.axhline(tau, color='steelblue', lw=0.7, ls=':', alpha=0.6,
           label=fr'Threshold $\tau={tau}$', zorder=4)
ax.axvline(T_R, color='#264653', lw=0.8, ls='--', alpha=0.7,
           label=fr'$T_R = {T_R}$ years', zorder=4)

# Theoretical IRF (eq. irfmean)
ax.plot(t_irf, irf_th, color='#264653', lw=1.5, ls='-.',
        label=r'$\mathbb{E}[\Delta I_t]=\rho^t\Delta I_0$', zorder=5)

# Empirical mean and median
ax.plot(t_irf, mean_p,   color='red',   lw=1.8,         label='Mean',   zorder=6)
ax.plot(t_irf, median_p, color='green', lw=1.5, ls='--', label='Median', zorder=6)

# Shock annotation
ax.annotate('Environmental shock\n(cyclone / wildfire)',
            xy=(0, delta_0), xytext=(1.5, -0.23),
            fontsize=8.5, color='dimgray',
            arrowprops=dict(arrowstyle='->', color='dimgray', lw=0.9))

ax.set_xlim(0, T_IRF)
ax.set_ylim(-0.30, 0.22)
ax.set_xlabel('Time (years)', fontsize=11)
ax.set_ylabel(r'$\Delta I(t)$ (ecological deviation)', fontsize=11)
ax.set_title('Stochastic Impulse Response Function (IRF) — Lemur Bond',
             fontsize=12, pad=8)
ax.legend(loc='lower right', fontsize=8.5, ncol=2, framealpha=0.9)

# Inset: PDF at t = 10 (no theoretical normal curve)
t_snap    = 10
vals_snap = paths[:, t_snap]
ax_ins = fig.add_axes([0.67, 0.55, 0.28, 0.38])
ax_ins.hist(vals_snap, bins=40, density=True,
            color='lightgray', edgecolor='none', alpha=0.85, zorder=2)
kde_ins = gaussian_kde(vals_snap, bw_method='silverman')
xkde    = np.linspace(vals_snap.min()-0.01, vals_snap.max()+0.01, 300)
ax_ins.plot(xkde, kde_ins(xkde), color='black', lw=1.6, zorder=3)
ax_ins.axvline(0, color='red', lw=0.8, ls='--', alpha=0.7)
ax_ins.spines['top'].set_visible(False)
ax_ins.spines['right'].set_visible(False)
ax_ins.spines['left'].set_visible(False)
ax_ins.yaxis.set_visible(False)
ax_ins.set_xlabel(r'$\Delta I$', fontsize=9)
ax_ins.set_title(fr'PDF at $t={t_snap}$', fontsize=9.5)
ax_ins.set_xlim(-0.12, 0.12)
ax_ins.tick_params(labelsize=7.5)

# Inset: cumulative critical probability π_τ by horizon
ax_pi = fig.add_axes([0.67, 0.10, 0.28, 0.35])
horizons  = np.arange(1, T_IRF + 1)
pi_by_hor = [prob_critical(paths, tau, h) * 100 for h in horizons]
ax_pi.bar(horizons, pi_by_hor, color='#e76f51', alpha=0.75, width=0.8)
ax_pi.set_xlabel('Horizon (years)', fontsize=9)
ax_pi.set_ylabel(r'$\pi_\tau$ (%)', fontsize=9)
ax_pi.set_title(fr'Cumulative $\pi_\tau$ ($\tau={tau}$)', fontsize=9.5)
ax_pi.spines['top'].set_visible(False)
ax_pi.spines['right'].set_visible(False)
ax_pi.tick_params(labelsize=7.5)

fig.savefig(os.path.join(OUT, 'fig_04a_irf_main.png'), dpi=180)
plt.close(fig)
print("✓ fig_04a_irf_main.png")

# ═══════════════════════════════════════════════════════════════════════════
# Fig 04b – T_R and π_τ as a function of ρ and σ
# ═══════════════════════════════════════════════════════════════════════════
rho_vals   = np.linspace(0.30, 0.95, 40)
sigma_vals = [0.02, 0.045, 0.08, 0.12]
s_colors   = ['#264653', '#2a9d8f', '#e9c46a', '#e76f51']

fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))

ax = axes[0]
for sv, col in zip(sigma_vals, s_colors):
    TR_arr = []
    for rho_ in rho_vals:
        irf_arr = irf_mean(t_irf, delta_0, rho_)
        TR_arr.append(time_to_recovery(irf_arr, tau))
    ax.plot(rho_vals, TR_arr, lw=1.8, color=col, label=fr'$\sigma={sv}$')
ax.axvline(p['rho'], ls='--', lw=0.9, color='dimgray', label='Ref. ρ')
ax.set_xlabel(r'Persistence $\rho$', fontsize=11)
ax.set_ylabel(r'$T_R(\tau)$ (years)', fontsize=11)
ax.set_title(r'Recovery time $T_R(\tau)$ vs. $\rho$', fontsize=12)
ax.legend(fontsize=9)

ax = axes[1]
for sv, col in zip(sigma_vals, s_colors):
    pi_arr = []
    for rho_ in rho_vals:
        np.random.seed(42)
        paths_r = simulate_ar1(rho_, sv, delta_0, T_IRF, 500)
        pi_arr.append(prob_critical(paths_r, tau, T_IRF) * 100)
    ax.plot(rho_vals, pi_arr, lw=1.8, color=col, label=fr'$\sigma={sv}$')
ax.axvline(p['rho'], ls='--', lw=0.9, color='dimgray', label='Ref. ρ')
ax.set_xlabel(r'Persistence $\rho$', fontsize=11)
ax.set_ylabel(r'$\pi_\tau$ (%)', fontsize=11)
ax.set_title(r'Critical probability $\pi_\tau$ vs. $\rho$', fontsize=12)
ax.legend(fontsize=9)

fig.tight_layout(pad=2.5)
fig.savefig(os.path.join(OUT, 'fig_04b_resilience_metrics.png'))
plt.close(fig)
print("✓ fig_04b_resilience_metrics.png")

# ═══════════════════════════════════════════════════════════════════════════
# Fig 04c – ΔI distribution at multiple horizons (t = 2, 5, 10, 15, 20)
# ═══════════════════════════════════════════════════════════════════════════
snapshots  = [2, 5, 10, 15, 20]
snap_cols  = ['#264653', '#2a9d8f', '#e9c46a', '#f4a261', '#e76f51']

fig, axes = plt.subplots(1, 5, figsize=(15, 4.0), sharey=False)

for ax, t_s, col in zip(axes, snapshots, snap_cols):
    data = paths[:, t_s]
    ax.hist(data, bins=40, density=True, color=col, alpha=0.45,
            edgecolor='none', orientation='vertical')
    kde_s = gaussian_kde(data, bw_method='silverman')
    xr_s  = np.linspace(data.min() - 0.01, data.max() + 0.01, 300)
    ax.plot(xr_s, kde_s(xr_s), color=col, lw=2.0)
    ax.axvline(0,          color='black',   lw=0.9, ls='-')
    ax.axvline(tau,        color='#c9184a', lw=0.8, ls='--', alpha=0.8)
    ax.axvline(data.mean(), color='red',    lw=1.2, ls='--',
               label=fr'$\mu={data.mean():.3f}$')
    pi_s = prob_critical(paths, tau, t_s) * 100
    ax.set_title(fr'$t={t_s}$  ($\pi={pi_s:.0f}\%$)', fontsize=10)
    ax.set_xlabel(r'$\Delta I(t)$', fontsize=9)
    ax.yaxis.set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.tick_params(labelsize=8)
    ax.legend(fontsize=7.5, loc='upper left')

axes[0].set_ylabel('Density', fontsize=10)
fig.suptitle(r'Distribution of $\Delta I(t)$ at multiple time horizons',
             fontsize=12, y=1.02)
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'fig_04c_distribution_horizons.png'))
plt.close(fig)
print("✓ fig_04c_distribution_horizons.png")

# ── Resilience table by scenario ───────────────────────────────────────────
scenarios = [
    {'rho': 0.5,  'sigma': 0.030, 'label': 'Low persistence, low noise'},
    {'rho': 0.7,  'sigma': 0.045, 'label': 'Reference'},
    {'rho': 0.85, 'sigma': 0.070, 'label': 'High persistence'},
    {'rho': 0.7,  'sigma': 0.120, 'label': 'High volatility'},
    {'rho': 0.9,  'sigma': 0.100, 'label': 'High persistence + strong noise'},
]
rows4 = []
for sc in scenarios:
    np.random.seed(42)
    paths_s = simulate_ar1(sc['rho'], sc['sigma'], delta_0, T_IRF, N_SIM)
    mean_s  = paths_s.mean(axis=0)
    irf_s   = irf_mean(t_irf, delta_0, sc['rho'])
    TR_s    = time_to_recovery(irf_s, tau)
    pi_s    = prob_critical(paths_s, tau, T_IRF) * 100
    ci90_w  = (np.percentile(paths_s[:, T_IRF//2], 95) -
               np.percentile(paths_s[:, T_IRF//2], 5))
    rows4.append({
        'Scenario':              sc['label'],
        'ρ':                     sc['rho'],
        'σ':                     sc['sigma'],
        'T_R(τ) (years)':        TR_s,
        'π_τ (%)':               round(pi_s, 1),
        '90% CI mid-horizon':    round(ci90_w, 4),
    })

df4 = pd.DataFrame(rows4)
df4.to_csv(os.path.join(OUT, 'table_04_resilience.csv'), index=False)
print("\n=== Resilience Table ===")
print(df4.to_string(index=False))
print("\n=== Script 04 complete ===")
