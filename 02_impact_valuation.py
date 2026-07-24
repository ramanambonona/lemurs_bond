"""
02_impact_valuation.py  –  Lemur Bond
========================================
Ecological block: net resources, output production, composite index,
environmental valuation, BCR and parameter sensitivity.

Outputs
-------
fig_02a_impact_trajectory.png    – I(t) trajectories vs. parameters
fig_02b_composite_index.png      – Composite index and sub-indicators
fig_02c_venv_bcr_sensitivity.png – V_env and BCR as functions of Ve and alpha
table_02_venv_bcr.csv            – V_env / BCR results table
"""

import os, sys
sys.path.insert(0, os.path.dirname(__file__))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from config import (set_style, PARAMS, bond_price, total_cost, net_financing,
                    ecological_impact, env_value, bcr)

set_style()
OUT = os.path.dirname(__file__)
p = PARAMS

# Reference computations
P0 = bond_price(p['F'], p['T'], p['c'], p['r'], p['eta'])
M_ref = net_financing(P0, p['alpha'], p['kappa'], p['F'], p.get('Gamma', 0.0))
Ctot = total_cost(p['F'], p['T'], p['c'], p['r'], p['kappa'], p['p'])
t = np.arange(0, p['T'] + 1, dtype=float)
I_ref = ecological_impact(t, M_ref, p['beta'], p['delta'], p['I_star'], M_ref, p['beta'])

# Fig 02a – I(t) trajectories as a function of beta and delta
beta_vals = [0.60, 0.70, 0.80, 0.90]
delta_vals = [0.01, 0.02, 0.04, 0.06]
colors = ['#264653', '#2a9d8f', '#e9c46a', '#e76f51']

fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
ax = axes[0]
for bv, col in zip(beta_vals, colors):
    I_ = ecological_impact(t, M_ref, bv, p['delta'], p['I_star'], M_ref, p['beta'])
    ax.plot(t, I_, lw=1.8, color=col, label=fr'$\beta={bv}$')
ax.axhline(p['I_star'], ls=':', lw=1.0, color='black', label=r'$I^\star$')
ax.set_xlabel('Time (years)', fontsize=11)
ax.set_ylabel(r'$I(t)$ (lemur-equivalent units)', fontsize=11)
ax.set_title(r'Ecological impact vs. elasticity $\beta$', fontsize=12)
ax.legend(fontsize=9)

ax = axes[1]
for dv, col in zip(delta_vals, colors):
    I_ = ecological_impact(t, M_ref, p['beta'], dv, p['I_star'], M_ref, p['beta'])
    ax.plot(t, I_, lw=1.8, color=col, label=fr'$\delta={dv}$')
ax.axhline(p['I_star'], ls=':', lw=1.0, color='black', label=r'$I^\star$')
ax.set_xlabel('Time (years)', fontsize=11)
ax.set_ylabel(r'$I(t)$ (lemur-equivalent units)', fontsize=11)
ax.set_title(r'Ecological impact vs. depreciation $\delta$', fontsize=12)
ax.legend(fontsize=9)
fig.tight_layout(pad=2.5)
fig.savefig(os.path.join(OUT, 'fig_02a_impact_trajectory.png'))
plt.close(fig)
print('✓ fig_02a_impact_trajectory.png')

# Fig 02b – Composite index I(t) = wL*L(t) + wH*H(t) + wS*S(t)
np.random.seed(42)

def sub_index(t_arr, delta_i, sigma_i, I_star_i, M, beta):
    base = ecological_impact(t_arr, M, beta, delta_i, I_star_i, M_ref, p['beta'])
    noise = np.random.normal(0, sigma_i * I_star_i, len(t_arr))
    noise[0] = 0
    return np.clip(base + noise, 0, None)

L = sub_index(t, delta_i=0.015, sigma_i=0.04, I_star_i=p['I_star'], M=M_ref, beta=p['beta'])
H = sub_index(t, delta_i=0.025, sigma_i=0.03, I_star_i=p['I_star'], M=M_ref, beta=p['beta'])
S = sub_index(t, delta_i=0.010, sigma_i=0.02, I_star_i=p['I_star'], M=M_ref, beta=p['beta'])
L_n, H_n, S_n = L/p['I_star'], H/p['I_star'], S/p['I_star']
I_composite = p['omega_L']*L_n + p['omega_H']*H_n + p['omega_S']*S_n

fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
ax = axes[0]
ax.stackplot(t, p['omega_S']*S_n, p['omega_H']*H_n, p['omega_L']*L_n,
             labels=[r'$\omega_S \cdot S(t)$', r'$\omega_H \cdot H(t)$', r'$\omega_L \cdot L(t)$'],
             colors=['#a8dadc', '#457b9d', '#1d3557'], alpha=0.85)
ax.plot(t, I_composite, color='black', lw=1.8, label=r'$I(t)$ composite')
ax.axhline(p['L_floor'] * p['omega_L'], ls='--', lw=0.8, color='#e76f51', alpha=0.7, label=r'Floor $L_{min}$')
ax.axhline(p['H_floor'] * p['omega_H'], ls='--', lw=0.8, color='#f4a261', alpha=0.7, label=r'Floor $H_{min}$')
ax.set_xlabel('Time (years)', fontsize=11)
ax.set_ylabel('Composite index $I(t)$ [normalised]', fontsize=11)
ax.set_title('Decomposition of the composite index', fontsize=12)
ax.legend(fontsize=8.5, ncol=2)

ax = axes[1]
weight_scenarios = {
    r'Ref. ($\omega_L=0.5$)': (0.50, 0.30, 0.20),
    r'Bio-centred ($\omega_L=0.7$)': (0.70, 0.20, 0.10),
    r'Habitat ($\omega_H=0.6$)': (0.25, 0.60, 0.15),
    r'Socio-econ. ($\omega_S=0.5$)': (0.25, 0.25, 0.50),
}
ws_colors = ['#264653', '#2a9d8f', '#e9c46a', '#e76f51']
for (label, (wL, wH, wS)), col in zip(weight_scenarios.items(), ws_colors):
    I_w = wL*L_n + wH*H_n + wS*S_n
    ax.plot(t, I_w, lw=1.8, color=col, label=label)
ax.set_xlabel('Time (years)', fontsize=11)
ax.set_ylabel('Composite index $I(t)$ [normalised]', fontsize=11)
ax.set_title(r'Sensitivity to weights $(\omega_L, \omega_H, \omega_S)$', fontsize=12)
ax.legend(fontsize=8.5)
fig.tight_layout(pad=2.5)
fig.savefig(os.path.join(OUT, 'fig_02b_composite_index.png'))
plt.close(fig)
print('✓ fig_02b_composite_index.png')

# Fig 02c – V_env and BCR as functions of Ve and alpha
Ve_range = np.linspace(2_000, 30_000, 200)
alpha_range = np.linspace(0.50, 0.99, 200)

Venv_by_Ve = []
for Ve_ in Ve_range:
    I_ = ecological_impact(t, M_ref, p['beta'], p['delta'], p['I_star'], M_ref, p['beta'])
    Venv_by_Ve.append(env_value(I_, Ve_, p['r'], t) / 1e6)

Venv_by_alpha = []
for a_ in alpha_range:
    M_a = net_financing(P0, a_, p['kappa'], p['F'], p.get('Gamma', 0.0))
    I_a = ecological_impact(t, M_a, p['beta'], p['delta'], p['I_star'], M_ref, p['beta'])
    Venv_by_alpha.append(env_value(I_a, p['Ve'], p['r'], t) / 1e6)

Ve_g, A_g = np.meshgrid(np.linspace(2000, 30000, 60), np.linspace(0.50, 0.99, 60))
BCR_g = np.zeros_like(Ve_g)
for i in range(Ve_g.shape[0]):
    for j in range(Ve_g.shape[1]):
        M_ij = net_financing(P0, A_g[i, j], p['kappa'], p['F'], p.get('Gamma', 0.0))
        I_ij = ecological_impact(t, M_ij, p['beta'], p['delta'], p['I_star'], M_ref, p['beta'])
        Venv_ij = env_value(I_ij, Ve_g[i, j], p['r'], t)
        BCR_g[i, j] = bcr(Venv_ij, Ctot)

fig = plt.figure(figsize=(14, 4.8))
gs = gridspec.GridSpec(1, 3, wspace=0.35)
ax0 = fig.add_subplot(gs[0])
ax0.plot(Ve_range / 1000, Venv_by_Ve, color='#2a9d8f', lw=2)
ax0.axvline(p['Ve'] / 1000, ls='--', lw=0.9, color='dimgray')
ax0.axhline(Ctot / 1e6, ls=':', lw=0.9, color='#e76f51', label=r'$C_{\mathrm{tot}}$')
ax0.fill_between(Ve_range / 1000, Ctot / 1e6, Venv_by_Ve,
                 where=[v > Ctot / 1e6 for v in Venv_by_Ve], alpha=0.15, color='#2a9d8f', label='BCR > 1')
ax0.set_xlabel(r'Shadow price $V_e$ (k USD / unit)', fontsize=10)
ax0.set_ylabel(r'$V_{\mathrm{env}}$ (M USD)', fontsize=10)
ax0.set_title(r'$V_{\mathrm{env}}$ vs. $V_e$', fontsize=11)
ax0.legend(fontsize=8.5)

ax1 = fig.add_subplot(gs[1])
ax1.plot(alpha_range, Venv_by_alpha, color='#e9c46a', lw=2)
ax1.axvline(p['alpha'], ls='--', lw=0.9, color='dimgray')
ax1.axhline(Ctot / 1e6, ls=':', lw=0.9, color='#e76f51')
ax1.set_xlabel(r'Conservation fraction $\alpha$', fontsize=10)
ax1.set_ylabel(r'$V_{\mathrm{env}}$ (M USD)', fontsize=10)
ax1.set_title(r'$V_{\mathrm{env}}$ vs. $\alpha$', fontsize=11)

ax2 = fig.add_subplot(gs[2])
im = ax2.contourf(Ve_g / 1000, A_g, BCR_g, levels=25, cmap='RdYlGn')
cs = ax2.contour(Ve_g / 1000, A_g, BCR_g, levels=[1, 5, 10, 20], colors='white', linewidths=0.8)
ax2.clabel(cs, fmt='%.0f', fontsize=8, inline=True)
ax2.scatter([p['Ve'] / 1000], [p['alpha']], s=80, color='black', zorder=5, label='Reference')
cb = fig.colorbar(im, ax=ax2)
cb.set_label('BCR', fontsize=9)
ax2.set_xlabel(r'$V_e$ (k USD)', fontsize=10)
ax2.set_ylabel(r'$\alpha$', fontsize=10)
ax2.set_title(r'BCR $(V_e, \alpha)$', fontsize=11)
ax2.legend(fontsize=8.5)
fig.savefig(os.path.join(OUT, 'fig_02c_venv_bcr_sensitivity.png'))
plt.close(fig)
print('✓ fig_02c_venv_bcr_sensitivity.png')

# V_env / BCR table by scenario
scenarios = {
    'Pessimistic (beta=0.6, delta=0.04)': dict(beta=0.6, delta=0.04, Ve=5_000, alpha=0.65, kappa=0.006, Gamma=0.0),
    'Reference': dict(beta=p['beta'], delta=p['delta'], Ve=p['Ve'], alpha=p['alpha'], kappa=p['kappa'], Gamma=p.get('Gamma', 0.0)),
    'Optimistic (beta=0.9, delta=0.01)': dict(beta=0.9, delta=0.01, Ve=15_000, alpha=0.90, kappa=0.0015, Gamma=500_000),
    'High Ve (x 2)': dict(beta=p['beta'], delta=p['delta'], Ve=20_000, alpha=p['alpha'], kappa=p['kappa'], Gamma=p.get('Gamma', 0.0)),
}
rows2 = []
for name, sc in scenarios.items():
    M_sc = net_financing(P0, sc['alpha'], sc['kappa'], p['F'], sc['Gamma'])
    I_ = ecological_impact(t, M_sc, sc['beta'], sc['delta'], p['I_star'], M_ref, p['beta'])
    Ve_ = env_value(I_, sc['Ve'], p['r'], t)
    C_sc = total_cost(p['F'], p['T'], p['c'], p['r'], sc['kappa'], p['p'])
    rows2.append({'Scenario': name, 'M (M USD)': round(M_sc/1e6, 2),
                  'beta': sc['beta'], 'delta': sc['delta'], 'Ve (k USD)': sc['Ve']/1000,
                  'V_env (M USD)': round(Ve_/1e6, 2), 'BCR': round(bcr(Ve_, C_sc), 2)})

df2 = pd.DataFrame(rows2)
df2.to_csv(os.path.join(OUT, 'table_02_venv_bcr.csv'), index=False)
print('\n=== V_env / BCR Table ===')
print(df2.to_string(index=False))
print('\n=== Script 02 complete ===')
