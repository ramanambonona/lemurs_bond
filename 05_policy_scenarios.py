"""
05_policy_scenarios.py – Lemur Bond
====================================
Practical policy scenarios requested by the reviewers/editor.
The scenario table is generated from the same formal model as the manuscript:
M = max(alpha*P0 - kappa*F + Gamma, 0),
I(t) = A*(M/1e6)**beta * exp(-delta*t).

Outputs
-------
table_05_policy_scenarios.csv – assumptions and model outputs by scenario
"""

import os, sys
sys.path.insert(0, os.path.dirname(__file__))

import numpy as np
import pandas as pd
from config import (PARAMS, bond_price, total_cost, net_financing,
                    ecological_impact, env_value, default_threshold, bcr, irf_mean)

OUT = os.path.dirname(__file__)
p = PARAMS
P0_ref = bond_price(p['F'], p['T'], p['c'], p['r'], p['eta'])
M_ref = net_financing(P0_ref, p['alpha'], p['kappa'], p['F'], p.get('Gamma', 0.0))
t = np.arange(0, p['T'] + 1, dtype=float)
T_IRF = 20
t_irf = np.arange(T_IRF + 1, dtype=float)
delta_0 = -0.15
tau = -0.05

def time_to_recovery(irf_arr, tau):
    above = np.where(irf_arr >= tau)[0]
    return int(above[0]) if len(above) > 0 else len(irf_arr) - 1

scenarios = [
    dict(Scenario='Baseline', eta=0.005, kappa=0.002, p_default=0.010, alpha=0.85, beta=0.80, delta=0.020, Gamma=0.0, rho=0.70, Interpretation='Reference calibration.'),
    dict(Scenario='Weak governance', eta=0.001, kappa=0.006, p_default=0.035, alpha=0.65, beta=0.75, delta=0.040, Gamma=0.0, rho=0.85, Interpretation='Low credibility, costly monitoring, weak fiscal buffer.'),
    dict(Scenario='Strong governance', eta=0.007, kappa=0.0025, p_default=0.006, alpha=0.90, beta=0.82, delta=0.015, Gamma=500_000, rho=0.60, Interpretation='Credible monitoring, independent verification, high persistence.'),
    dict(Scenario='Multilateral guarantee', eta=0.009, kappa=0.003, p_default=0.004, alpha=0.88, beta=0.82, delta=0.018, Gamma=2_000_000, rho=0.55, Interpretation='Partial guarantee, concessional support, and technical assistance reduce perceived risk.'),
    dict(Scenario='Climate stress', eta=0.004, kappa=0.0035, p_default=0.015, alpha=0.82, beta=0.78, delta=0.035, Gamma=750_000, rho=0.90, Interpretation='Severe shocks increase depreciation and recovery time, partly cushioned by contingency support.'),
]

rows = []
for sc in scenarios:
    P0 = bond_price(p['F'], p['T'], p['c'], p['r'], sc['eta'])
    M = net_financing(P0, sc['alpha'], sc['kappa'], p['F'], sc['Gamma'])
    Ctot = total_cost(p['F'], p['T'], p['c'], p['r'], sc['kappa'], sc['p_default'])
    I = ecological_impact(t, M, sc['beta'], sc['delta'], p['I_star'], M_ref, p['beta'])
    Venv = env_value(I, p['Ve'], p['r'], t)
    pbar = default_threshold(p['c'], p['r'], sc['eta'])
    TR = time_to_recovery(irf_mean(t_irf, delta_0, sc['rho']), tau)
    rows.append({
        'Scenario': sc['Scenario'],
        'eta (%)': round(sc['eta'] * 100, 2),
        'kappa (%)': round(sc['kappa'] * 100, 2),
        'p (%)': round(sc['p_default'] * 100, 2),
        'alpha': sc['alpha'],
        'beta': sc['beta'],
        'delta': sc['delta'],
        'Gamma (M USD)': round(sc['Gamma']/1e6, 2),
        'M (M USD)': round(M/1e6, 2),
        'P0 (M USD)': round(P0/1e6, 2),
        'C_tot (M USD)': round(Ctot/1e6, 2),
        'V_env (M USD)': round(Venv/1e6, 2),
        'BCR': round(bcr(Venv, Ctot), 2),
        'pbar (%)': round(pbar*100, 2),
        'T_R (years)': TR,
        'I(0)': round(I[0], 0),
        'I(T)': round(I[-1], 0),
        'Interpretation': sc['Interpretation']
    })

df = pd.DataFrame(rows)
df.to_csv(os.path.join(OUT, 'table_05_policy_scenarios.csv'), index=False)
print('=== Policy Scenario Table ===')
print(df.to_string(index=False))
print('\n=== Script 05 complete ===')
