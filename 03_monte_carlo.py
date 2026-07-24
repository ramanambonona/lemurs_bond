"""
03_monte_carlo.py  –  Lemur Bond
===================================
Monte Carlo simulation: parametric uncertainty over
(alpha, beta, delta, eta, kappa, Gamma).
Distributions of V_env, BCR, pbar and M.

Outputs
-------
fig_03a_mc_distributions.png   – KDE distributions of V_env, BCR, pbar
fig_03b_mc_scatter.png         – BCR vs. V_env scatter, coloured by alpha
fig_03c_tornado_chart.png      – Sensitivity tornado chart (Delta V_env)
table_03_mc_stats.csv          – Monte Carlo summary statistics
"""

import os, sys
sys.path.insert(0, os.path.dirname(__file__))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from scipy.stats import gaussian_kde, truncnorm
from config import (set_style, PARAMS, bond_price, total_cost, net_financing,
                    ecological_impact, env_value, default_threshold, bcr)

set_style()
OUT = os.path.dirname(__file__)
p = PARAMS
N_MC = 5_000
np.random.seed(2024)

# Truncated normal sampling functions
def sample_truncnorm(mu, sigma, lo, hi, size):
    a, b = (lo - mu) / sigma, (hi - mu) / sigma
    return truncnorm.rvs(a, b, loc=mu, scale=sigma, size=size)

# Reference quantities
P0_ref = bond_price(p['F'], p['T'], p['c'], p['r'], p['eta'])
M_ref = net_financing(P0_ref, p['alpha'], p['kappa'], p['F'], p.get('Gamma', 0.0))
t = np.arange(0, p['T'] + 1, dtype=float)

# Parametric distributions
alpha_s = sample_truncnorm(p['alpha'], 0.07, 0.50, 0.99, N_MC)
beta_s  = sample_truncnorm(p['beta'],  0.08, 0.40, 0.99, N_MC)
delta_s = sample_truncnorm(p['delta'], 0.008, 1e-4, 0.15, N_MC)
eta_s   = sample_truncnorm(p['eta'],   0.002, 0.0,  0.02, N_MC)
kappa_s = sample_truncnorm(p['kappa'], 0.0015, 1e-4, 0.015, N_MC)
Gamma_s = sample_truncnorm(p.get('Gamma', 0.0), 500_000, 0.0, 3_000_000, N_MC)

# Simulation
P0_mc = np.array([bond_price(p['F'], p['T'], p['c'], p['r'], e) for e in eta_s])
M_mc = np.array([net_financing(P0_mc[j], alpha_s[j], kappa_s[j], p['F'], Gamma_s[j]) for j in range(N_MC)])
Ctot_mc = np.array([total_cost(p['F'], p['T'], p['c'], p['r'], kappa_s[j], p['p']) for j in range(N_MC)])
pbar_mc = np.array([default_threshold(p['c'], p['r'], e) for e in eta_s])

Venv_mc = np.zeros(N_MC)
BCR_mc = np.zeros(N_MC)
for j in range(N_MC):
    I_j = ecological_impact(t, M_mc[j], beta_s[j], delta_s[j], p['I_star'], M_ref, p['beta'])
    Venv_mc[j] = env_value(I_j, p['Ve'], p['r'], t)
    BCR_mc[j] = bcr(Venv_mc[j], Ctot_mc[j])

# Summary statistics
def mc_stats(arr, name):
    return {'Indicator': name,
            'Mean': round(float(arr.mean()), 4),
            'Median': round(float(np.median(arr)), 4),
            'Std': round(float(arr.std()), 4),
            'Q5': round(float(np.percentile(arr, 5)), 4),
            'Q25': round(float(np.percentile(arr, 25)), 4),
            'Q75': round(float(np.percentile(arr, 75)), 4),
            'Q95': round(float(np.percentile(arr, 95)), 4)}

df_stats = pd.DataFrame([
    mc_stats(Venv_mc / 1e6, 'V_env (M USD)'),
    mc_stats(BCR_mc, 'BCR'),
    mc_stats(pbar_mc * 100, 'pbar (%)'),
    mc_stats(M_mc / 1e6, 'M (M USD)'),
    mc_stats(alpha_s, 'alpha'),
    mc_stats(beta_s, 'beta'),
    mc_stats(delta_s, 'delta'),
    mc_stats(eta_s * 100, 'eta (%)'),
    mc_stats(kappa_s * 100, 'kappa (%)'),
    mc_stats(Gamma_s / 1e6, 'Gamma (M USD)'),
])
df_stats.to_csv(os.path.join(OUT, 'table_03_mc_stats.csv'), index=False)
print('=== Monte Carlo Statistics ===')
print(df_stats.to_string(index=False))
print(f"\nP(BCR < 1)      = {np.mean(BCR_mc < 1) * 100:.1f}%")
print(f"P(BCR > 10)     = {np.mean(BCR_mc > 10) * 100:.1f}%")
print(f"P(pbar > 3%)    = {np.mean(pbar_mc * 100 > 3) * 100:.1f}%")
print(f"P(V_env > 50M)  = {np.mean(Venv_mc / 1e6 > 50) * 100:.1f}%")

# Fig 03a – KDE distributions of V_env, BCR, pbar
fig = plt.figure(figsize=(14, 4.5))
gs = gridspec.GridSpec(1, 3, wspace=0.35)
ref_I = ecological_impact(t, M_ref, p['beta'], p['delta'], p['I_star'], M_ref, p['beta'])
ref_Venv = env_value(ref_I, p['Ve'], p['r'], t)
ref_Ctot = total_cost(p['F'], p['T'], p['c'], p['r'], p['kappa'], p['p'])
ref_vals = {
    'V_env (M USD)': ref_Venv / 1e6,
    'BCR': bcr(ref_Venv, ref_Ctot),
    'pbar (%)': default_threshold(p['c'], p['r'], p['eta']) * 100
}

datasets = [
    (Venv_mc / 1e6, 'V_env (M USD)', '#2a9d8f'),
    (BCR_mc, 'BCR', '#e9c46a'),
    (pbar_mc * 100, 'pbar (%)', '#e76f51'),
]
for idx, (data, xlabel, col) in enumerate(datasets):
    ax = fig.add_subplot(gs[idx])
    ax.hist(data, bins=60, density=True, color=col, alpha=0.35, edgecolor='none')
    kde = gaussian_kde(data, bw_method='silverman')
    xr = np.linspace(data.min(), data.max(), 400)
    ax.plot(xr, kde(xr), color=col, lw=2.0)
    qs = [np.percentile(data, q) for q in [5, 50, 95]]
    for qv, qcol, ql in zip(qs, ['#c9184a', 'black', '#c9184a'], ['Q5', 'Q50', 'Q95']):
        ax.axvline(qv, ls='--', lw=0.9, color=qcol, label=f'{ql}={qv:.2f}')
    ax.axvline(ref_vals[xlabel], ls='-', lw=1.4, color='#264653', label='Ref.')
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel('Density', fontsize=10)
    ax.set_title(f'MC distribution of {xlabel}', fontsize=11)
    ax.yaxis.set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.legend(fontsize=7.5, loc='upper right')
fig.savefig(os.path.join(OUT, 'fig_03a_mc_distributions.png'))
plt.close(fig)
print('✓ fig_03a_mc_distributions.png')

# Fig 03b – BCR vs V_env scatter coloured by alpha; marginals
fig = plt.figure(figsize=(9, 7))
gs2 = gridspec.GridSpec(2, 2, width_ratios=[4, 1], height_ratios=[1, 4], hspace=0.05, wspace=0.05)
ax_scatter = fig.add_subplot(gs2[1, 0])
ax_top = fig.add_subplot(gs2[0, 0], sharex=ax_scatter)
ax_right = fig.add_subplot(gs2[1, 1], sharey=ax_scatter)
sc = ax_scatter.scatter(Venv_mc / 1e6, BCR_mc, c=alpha_s, cmap='viridis', s=4, alpha=0.35, rasterized=True)
fig.colorbar(sc, ax=ax_right, label=r'$\alpha$', fraction=0.6)
ax_scatter.axhline(1, ls='--', lw=1.0, color='#e76f51', label='BCR = 1')
ax_scatter.set_xlabel(r'$V_{\mathrm{env}}$ (M USD)', fontsize=11)
ax_scatter.set_ylabel('BCR', fontsize=11)
ax_scatter.legend(fontsize=9)

kde_x = gaussian_kde(Venv_mc / 1e6)
xr_x = np.linspace((Venv_mc/1e6).min(), (Venv_mc/1e6).max(), 300)
ax_top.plot(xr_x, kde_x(xr_x), color='#2a9d8f', lw=1.5)
ax_top.fill_between(xr_x, kde_x(xr_x), alpha=0.25, color='#2a9d8f')
ax_top.axis('off')
kde_y = gaussian_kde(BCR_mc)
yr_y = np.linspace(BCR_mc.min(), BCR_mc.max(), 300)
ax_right.plot(kde_y(yr_y), yr_y, color='#e9c46a', lw=1.5)
ax_right.fill_betweenx(yr_y, kde_y(yr_y), alpha=0.25, color='#e9c46a')
ax_right.axis('off')
plt.setp(ax_top.get_xticklabels(), visible=False)
plt.setp(ax_right.get_yticklabels(), visible=False)
fig.suptitle(r'$\mathrm{BCR}$ vs. $V_{\mathrm{env}}$ scatter (Monte Carlo, $N=5000$)', fontsize=12, y=0.98)
fig.savefig(os.path.join(OUT, 'fig_03b_mc_scatter.png'))
plt.close(fig)
print('✓ fig_03b_mc_scatter.png')

# Fig 03c – Tornado chart: contribution of each parameter to Delta V_env
def Venv_at(alpha=None, beta=None, delta=None, eta=None, kappa=None, Gamma=None):
    a = p['alpha'] if alpha is None else alpha
    b = p['beta'] if beta is None else beta
    d = p['delta'] if delta is None else delta
    e = p['eta'] if eta is None else eta
    k = p['kappa'] if kappa is None else kappa
    g = p.get('Gamma', 0.0) if Gamma is None else Gamma
    P = bond_price(p['F'], p['T'], p['c'], p['r'], e)
    M = net_financing(P, a, k, p['F'], g)
    I_ = ecological_impact(t, M, b, d, p['I_star'], M_ref, p['beta'])
    return env_value(I_, p['Ve'], p['r'], t) / 1e6

V_ref = Venv_at()
params_tornado = {
    r'$\alpha$ (±σ=0.07)': ('alpha', p['alpha']-0.07, p['alpha']+0.07),
    r'$\beta$ (±σ=0.08)': ('beta', p['beta']-0.08, p['beta']+0.08),
    r'$\delta$ (±σ=0.008)': ('delta', p['delta']+0.008, p['delta']-0.008),
    r'$\eta$ (±σ=0.002)': ('eta', max(0, p['eta']-0.002), p['eta']+0.002),
    r'$\kappa$ (±σ=0.0015)': ('kappa', p['kappa']+0.0015, max(1e-4, p['kappa']-0.0015)),
    r'$\Gamma$ (+0.5M USD)': ('Gamma', 0.0, 500_000),
}
tornado_data = []
for label, (param, lo_val, hi_val) in params_tornado.items():
    V_lo = Venv_at(**{param: lo_val}) - V_ref
    V_hi = Venv_at(**{param: hi_val}) - V_ref
    tornado_data.append({'label': label, 'lo': V_lo, 'hi': V_hi, 'range': abs(V_hi - V_lo)})
tornado_data.sort(key=lambda x: x['range'])

fig, ax = plt.subplots(figsize=(8, 4.8))
for i, d in enumerate(tornado_data):
    lo_, hi_ = sorted([d['lo'], d['hi']])
    ax.barh(i, hi_, left=0, color='#2a9d8f', alpha=0.85, height=0.5)
    ax.barh(i, lo_, left=0, color='#e76f51', alpha=0.85, height=0.5)
    ax.text(hi_ + max(0.3, abs(hi_)*0.02), i, f'+{hi_:.1f}', va='center', fontsize=8.5, color='#2a9d8f')
    ax.text(lo_ - max(0.3, abs(lo_)*0.02), i, f'{lo_:.1f}', va='center', fontsize=8.5, ha='right', color='#e76f51')
ax.set_yticks(list(range(len(tornado_data))))
ax.set_yticklabels([d['label'] for d in tornado_data], fontsize=10)
ax.axvline(0, color='black', lw=1.0)
ax.set_xlabel(r'$\Delta V_{\mathrm{env}}$ relative to reference scenario (M USD)', fontsize=10)
ax.set_title(r'Sensitivity analysis (Tornado chart) — $V_{\mathrm{env}}$', fontsize=12)
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'fig_03c_tornado_chart.png'))
plt.close(fig)
print('✓ fig_03c_tornado_chart.png')

print('\n=== Tornado data ===')
for d in tornado_data:
    print(d)
print('\n=== Script 03 complete ===')
