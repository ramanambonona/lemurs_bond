"""
01_financial_structure.py  –  Lemur Bond
==========================================
Primary pricing, greenium sensitivity, budgetary cost,
KPI coupon indexation, implicit default threshold.

R2/R3 consistency update:
The ecological block uses net implementation resources
M = max(alpha*P0 - kappa*F + Gamma, 0).

Outputs
-------
fig_01a_price_greenium.png   – P0 as a function of eta and c
fig_01b_kpi_coupon.png       – KPI-indexed coupon profile over the horizon
fig_01c_pbar_heatmap.png     – Implicit default threshold pbar (heatmap c x eta)
table_01_calibration.csv     – Reference scenario results
"""

import os, sys
sys.path.insert(0, os.path.dirname(__file__))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from config import (set_style, PARAMS, bond_price, total_cost, net_financing,
                    ecological_impact, env_value, coupon_kpi,
                    default_threshold, bcr)

set_style()
OUT = os.path.dirname(__file__)
p = PARAMS

# Reference scenario
P0 = bond_price(p['F'], p['T'], p['c'], p['r'], p['eta'])
M_ref = net_financing(P0, p['alpha'], p['kappa'], p['F'], p.get('Gamma', 0.0))
Ctot = total_cost(p['F'], p['T'], p['c'], p['r'], p['kappa'], p['p'])
t = np.arange(0, p['T'] + 1, dtype=float)
I = ecological_impact(t, M_ref, p['beta'], p['delta'], p['I_star'], M_ref, p['beta'])
Venv = env_value(I, p['Ve'], p['r'], t)
pbar = default_threshold(p['c'], p['r'], p['eta'])
BCR = bcr(Venv, Ctot)

# Reference calibration table
rows = {
    'Issuance price P0 (M USD)':             P0 / 1e6,
    'Net implementation resources M (M USD)': M_ref / 1e6,
    'Discounted cost C_tot (M USD)':         Ctot / 1e6,
    'Environmental value V_env (M USD)':     Venv / 1e6,
    'BCR':                                   BCR,
    'Implicit default threshold pbar (%)':   pbar * 100,
    'Greenium eta (%)':                      p['eta'] * 100,
    'Coupon rate c (%)':                     p['c'] * 100,
    'Risk-free rate r (%)':                  p['r'] * 100,
    'Compliance cost kappa (%)':             p['kappa'] * 100,
    'Concessional support Gamma (M USD)':    p.get('Gamma', 0.0) / 1e6,
    'Conservation fraction alpha':           p['alpha'],
    'Elasticity beta':                       p['beta'],
    'Depreciation delta':                    p['delta'],
    'Initial outcome I(0)':                  I[0],
    'Outcome at maturity I(T)':              I[-1],
}
df_ref = pd.DataFrame(rows.items(), columns=['Indicator', 'Value'])
df_ref['Value'] = df_ref['Value'].round(4)
df_ref.to_csv(os.path.join(OUT, 'table_01_calibration.csv'), index=False)
print('=== Reference Scenario ===')
print(df_ref.to_string(index=False))

# Fig 01a – Sensitivity of P0 to greenium eta and coupon rate c
eta_grid = np.linspace(0, 0.02, 200)
c_vals = [0.03, 0.04, 0.05, 0.06, 0.07]
colors = ['#264653', '#2a9d8f', '#e9c46a', '#f4a261', '#e76f51']

fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
ax = axes[0]
for cv, col in zip(c_vals, colors):
    prices = [bond_price(p['F'], p['T'], cv, p['r'], e) / 1e6 for e in eta_grid]
    ax.plot(eta_grid * 100, prices, lw=1.8, color=col, label=fr'$c={cv*100:.0f}\%$')
ax.axvline(p['eta'] * 100, ls='--', lw=0.9, color='dimgray', label=fr'Ref. $\eta$')
ax.set_xlabel(r'Greenium $\eta$ (%)', fontsize=11)
ax.set_ylabel(r'Issuance price $P_0$ (M USD)', fontsize=11)
ax.set_title('Sensitivity of issuance price to greenium', fontsize=12)
ax.legend(fontsize=9, ncol=2)

# Expected budgetary cost vs. default probability
ax2 = axes[1]
p_grid = np.linspace(0, 0.10, 200)
kappa_vals = [0.001, 0.002, 0.004, 0.008]
colors2 = ['#264653', '#2a9d8f', '#e76f51', '#c9184a']
for kv, col in zip(kappa_vals, colors2):
    costs = [total_cost(p['F'], p['T'], p['c'], p['r'], kv, pv) / 1e6 for pv in p_grid]
    ax2.plot(p_grid * 100, costs, lw=1.8, color=col, label=fr'$\kappa={kv*100:.1f}\%$')
ax2.axvline(p['p'] * 100, ls='--', lw=0.9, color='dimgray', label='Ref. $p$')
ax2.set_xlabel(r'Default probability $p$ (%)', fontsize=11)
ax2.set_ylabel(r'Discounted cost $C_{\mathrm{tot}}$ (M USD)', fontsize=11)
ax2.set_title('Expected budgetary cost vs. default risk', fontsize=12)
ax2.legend(fontsize=9)
fig.tight_layout(pad=2.5)
fig.savefig(os.path.join(OUT, 'fig_01a_price_greenium.png'))
plt.close(fig)
print('✓ fig_01a_price_greenium.png')

# Fig 01b – KPI coupon profile over the horizon (with cap/floor)
C_floor = 0.5 * p['c'] * p['F']
C_cap = 1.5 * p['c'] * p['F']
base_coupon = p['c'] * p['F']
theta_vals = [0.10, 0.20, 0.40]
colors3 = ['#2a9d8f', '#e9c46a', '#e76f51']

fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
ax = axes[0]
for tv, col in zip(theta_vals, colors3):
    coupons = [coupon_kpi(p['c'], p['F'], I[int(t_)], p['I_star'], tv) for t_ in range(len(t))]
    ax.plot(t, [c_ / 1e3 for c_ in coupons], lw=1.8, color=col, label=fr'$\theta={tv}$')
ax.axhline(base_coupon / 1e3, ls=':', lw=1.0, color='black', label='Base coupon')
ax.set_xlabel('Time (years)', fontsize=11)
ax.set_ylabel('Coupon $C_t$ (k USD)', fontsize=11)
ax.set_title('KPI coupon profile (without cap/floor)', fontsize=12)
ax.legend(fontsize=9)

ax = axes[1]
for tv, col in zip(theta_vals, colors3):
    coupons_cf = [coupon_kpi(p['c'], p['F'], I[int(t_)], p['I_star'], tv,
                             C_floor=C_floor, C_cap=C_cap) for t_ in range(len(t))]
    ax.plot(t, [c_ / 1e3 for c_ in coupons_cf], lw=1.8, color=col, label=fr'$\theta={tv}$')
ax.axhline(base_coupon / 1e3, ls=':', lw=1.0, color='black', label='Base coupon')
ax.axhline(C_floor / 1e3, ls='--', lw=0.8, color='#264653', alpha=0.6, label='Floor')
ax.axhline(C_cap / 1e3, ls='--', lw=0.8, color='#e76f51', alpha=0.6, label='Cap')
ax.set_xlabel('Time (years)', fontsize=11)
ax.set_ylabel('Coupon $C_t$ (k USD)', fontsize=11)
ax.set_title('KPI coupon profile (with cap/floor)', fontsize=12)
ax.legend(fontsize=9, ncol=2)
fig.tight_layout(pad=2.5)
fig.savefig(os.path.join(OUT, 'fig_01b_kpi_coupon.png'))
plt.close(fig)
print('✓ fig_01b_kpi_coupon.png')

# Fig 01c – Heatmap of implicit default threshold pbar
c_range = np.linspace(0.02, 0.10, 80)
eta_range = np.linspace(0.00, 0.025, 80)
C_grid, E_grid = np.meshgrid(c_range, eta_range)
Pbar_grid = (C_grid - (p['r'] - E_grid)) / (1 + C_grid) * 100

fig, ax = plt.subplots(figsize=(7.5, 5.5))
im = ax.contourf(c_range * 100, eta_range * 100, Pbar_grid, levels=20, cmap='RdYlGn')
cs = ax.contour(c_range * 100, eta_range * 100, Pbar_grid,
                levels=[0, 1, 2, 3, 5], colors='white', linewidths=0.8)
ax.clabel(cs, fmt='%.0f%%', fontsize=8, inline=True)
cb = fig.colorbar(im, ax=ax)
cb.set_label(r'Implicit default threshold $\bar{p}$ (%)', fontsize=10)
ax.scatter([p['c'] * 100], [p['eta'] * 100], s=90, color='black', zorder=5, label='Reference calibration')
ax.set_xlabel(r'Coupon rate $c$ (%)', fontsize=11)
ax.set_ylabel(r'Greenium $\eta$ (%)', fontsize=11)
ax.set_title(r'Implicit default threshold $\bar{p}$ — $(c,\eta)$ space', fontsize=12)
ax.legend(fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'fig_01c_pbar_heatmap.png'))
plt.close(fig)
print('✓ fig_01c_pbar_heatmap.png')

print('\n=== Script 01 complete ===')
