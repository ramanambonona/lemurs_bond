"""
config.py  –  Lemur Bond: reference parameters and shared utilities
=====================================================================
All constants and base functions called by the simulation scripts.

Version R2/R3 consistency update:
The ecological block uses net implementation resources
M = max(alpha * P0 - kappa * F + Gamma, 0), in line with the manuscript.
"""

import numpy as np
from matplotlib import rcParams

# ═══════════════════════════════════════════════════════════════════════════
# 1. Global chart style
# ═══════════════════════════════════════════════════════════════════════════
def set_style():
    rcParams['font.family']        = 'serif'
    rcParams['font.serif']         = ['Palatino', 'Palatino Linotype',
                                      'Book Antiqua', 'TeX Gyre Pagella',
                                      'DejaVu Serif']
    rcParams['mathtext.fontset']   = 'cm'
    rcParams['axes.unicode_minus'] = False
    rcParams['font.size']          = 11
    rcParams['axes.spines.top']    = False
    rcParams['axes.spines.right']  = False
    rcParams['axes.grid']          = True
    rcParams['grid.linestyle']     = ':'
    rcParams['grid.linewidth']     = 0.45
    rcParams['grid.color']         = '#cccccc'
    rcParams['figure.dpi']         = 150
    rcParams['savefig.dpi']        = 180
    rcParams['savefig.bbox']       = 'tight'

# ═══════════════════════════════════════════════════════════════════════════
# 2. Reference calibration
# ═══════════════════════════════════════════════════════════════════════════
PARAMS = dict(
    F       = 10_000_000,   # face value (USD)
    T       = 10,           # maturity (years)
    c       = 0.05,         # coupon rate
    r       = 0.03,         # reference discount / risk-free rate
    eta     = 0.005,        # greenium
    kappa   = 0.002,        # compliance cost (% of face value)
    p       = 0.01,         # default probability
    Gamma   = 0.0,          # concessional co-financing / reserve support (USD)
    alpha   = 0.85,         # conservation fraction of gross proceeds
    beta    = 0.80,         # production elasticity
    delta   = 0.02,         # ecological depreciation
    I_star  = 5_000,        # target (lemur-equivalent outcome units)
    Ve      = 10_000,       # shadow price (USD/unit)
    theta   = 0.20,         # KPI indexation intensity
    rho     = 0.70,         # AR(1) persistence
    sigma   = 0.045,        # shock volatility
    # composite index weights
    omega_L = 0.50,
    omega_H = 0.30,
    omega_S = 0.20,
    # floors
    L_floor = 0.60,         # 60% of biological target
    H_floor = 0.70,         # 70% of habitat target
)

# ═══════════════════════════════════════════════════════════════════════════
# 3. Model functions
# ═══════════════════════════════════════════════════════════════════════════
def bond_price(F, T, c, r, eta):
    """Eq. (price): issuance price P0."""
    disc = r - eta
    coupons = sum(c * F / (1 + disc)**t for t in range(1, T + 1))
    principal = F / (1 + disc)**T
    return coupons + principal


def total_cost(F, T, c, r, kappa, p):
    """Eq. (cost): expected discounted cost C_tot."""
    debt_service = sum((c * F + kappa * F) * (1 - p)**t * np.exp(-r * t)
                       for t in range(1, T + 1))
    repayment = F * (1 - p)**T * np.exp(-r * T)
    return debt_service + repayment


def net_financing(P0, alpha, kappa, F, Gamma=0.0):
    """Eq. (net resources): M = max{alpha*P0 - kappa*F + Gamma, 0}."""
    return max(alpha * P0 - kappa * F + Gamma, 0.0)


def ecological_productivity(I_star, M_ref, beta_ref):
    """Reference productivity scale A = I_star / (m_ref**beta_ref), m_ref=M_ref/1e6."""
    m_ref = max(M_ref, 1e-12) / 1e6
    return I_star / (m_ref ** beta_ref)


def ecological_impact(t_arr, M, beta, delta, I_star, M_ref, beta_ref):
    """Eq. (impact): I(t) = A * m**beta * exp(-delta*t), m=M/1e6.

    A is calibrated once at the reference scenario using M_ref and beta_ref.
    This ensures that alpha, kappa, Gamma and eta enter the outcome path through M.
    """
    m = max(M, 0.0) / 1e6
    A = ecological_productivity(I_star, M_ref, beta_ref)
    return A * (m ** beta) * np.exp(-delta * np.asarray(t_arr, dtype=float))


def env_value(I_arr, Ve, r, t_arr):
    """Eq. (venv): total environmental value V_env."""
    return np.sum(np.asarray(I_arr) * Ve * np.exp(-r * np.asarray(t_arr, dtype=float)))


def coupon_kpi(c, F, I_t, I_star, theta, C_floor=None, C_cap=None):
    """Eq. (coupon) + (capfloor): KPI-indexed coupon."""
    raw = c * F * (1 + theta * (I_t - I_star) / I_star)
    if C_floor is not None:
        raw = max(raw, C_floor)
    if C_cap is not None:
        raw = min(raw, C_cap)
    return raw


def default_threshold(c, r, eta):
    """Eq. (pbar): implicit default threshold."""
    return (c - (r - eta)) / (1 + c)


def bcr(V_env, C_tot):
    """Eq. (bcr): benefit-cost ratio."""
    return V_env / C_tot


def irf_mean(t_arr, delta_0, rho):
    """Eq. (irfmean): mean impulse response function."""
    return rho**np.asarray(t_arr, dtype=float) * delta_0


def reference_values(params=None):
    """Return baseline P0, M_ref and time grid."""
    p = PARAMS if params is None else params
    P0_ref = bond_price(p['F'], p['T'], p['c'], p['r'], p['eta'])
    M_ref = net_financing(P0_ref, p['alpha'], p['kappa'], p['F'], p.get('Gamma', 0.0))
    t = np.arange(0, p['T'] + 1, dtype=float)
    return P0_ref, M_ref, t
