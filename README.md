<div align="center">

# 🟢 Lemur Bond & Biodiversity Finance in Madagascar

### Pricing · Net Implementation Resources · Ecological Valuation · Monte Carlo Risk · Policy Scenarios · Stochastic Resilience

<img src="https://img.shields.io/badge/Project-Lemur%20Bond-00C853?style=for-the-badge" alt="Project badge"/>
<img src="https://img.shields.io/badge/Status-Outcome--based%20instrument%20under%20preparation-00BFA5?style=for-the-badge" alt="Status badge"/>
<img src="https://img.shields.io/badge/Reproducibility-Full%20Python%20pipeline-2962FF?style=for-the-badge" alt="Reproducibility badge"/>
<img src="https://img.shields.io/badge/Outputs-12%20figures%20%7C%205%20tables-FF6D00?style=for-the-badge" alt="Outputs badge"/>

<br/><br/>

**A reproducible computational laboratory for biodiversity-linked sovereign finance, ecological impact dynamics, and resilience analytics.**

</div>

---

## 🌐 Project signal

This repository contains the numerical implementation supporting the article:

> **Lemur Bond and Biodiversity Finance in Madagascar: Pricing, Impact Dynamics, and Stochastic Resilience**

The **Lemur Bond** is treated as an **official outcome-based biodiversity finance instrument under preparation in Madagascar**. It is designed to mobilize resources for endangered lemurs, their habitats, and the socio-ecological systems surrounding protected landscapes. It is **not modeled as an already issued market security**; instead, the repository provides a transparent simulation architecture that can be updated when legal documentation, pricing terms, monitoring protocols, and audited implementation data become available.

The latest computational version implements the core consistency condition requested in the manuscript review process:

<div align="center">

$$
\boxed{M=\max\{\alpha P_0-\kappa F+\Gamma,0\}}
$$

</div>

where the ecological outcome trajectory depends on **net implementation resources** rather than gross proceeds alone.

---

## 🧭 Computational cockpit

| Layer | Question | Core output |
|---|---|---|
| 🟩 **Pricing engine** | How does the greenium affect the issue price and fiscal space? | $P_0$, $C_{\mathrm{tot}}$, $\bar p$ |
| 🟦 **Net-resource layer** | How much funding reaches field implementation after compliance costs and partner support? | $M=\max\{\alpha P_0-\kappa F+\Gamma,0\}$ |
| 🟨 **Ecological engine** | How are resources transformed into biodiversity outcomes? | $I(t)$ and composite biodiversity index |
| 🟧 **Valuation layer** | What is the discounted ecosystem-service value? | $V_{\mathrm{env}}$, BCR |
| 🟥 **Risk layer** | How robust are results under uncertainty and shocks? | Monte Carlo distributions, IRF, $T_R(\tau)$, $\pi_\tau$ |
| 🟪 **Policy scenarios** | Under which institutional settings does the instrument perform best? | Baseline, governance, guarantee, climate-stress scenarios |

---

## ⚙️ System architecture

```mermaid
flowchart LR
    A[Credibility and governance G] --> B[Greenium η]
    B --> C[Issuance price P0]
    C --> D[Net implementation envelope M]
    E[Compliance cost κF] --> D
    F[Concessional support Γ] --> D
    D --> G[Ecological production I(t)]
    G --> H[Composite biodiversity index]
    H --> I[Ecosystem-service value Venv]
    I --> J[Benefit-cost ratio BCR]
    H --> K[KPI coupon mechanism Ct]
    L[Climate and institutional shocks] --> M[Stochastic IRF]
    M --> N[Recovery time and critical probability]
```

---

## 🗂️ Repository structure

```text
lemur_bond/
├── config.py                       # Parameters, equations, net financing, plotting style
├── 01_financial_structure.py       # Pricing, greenium, cost, KPI coupon, default threshold
├── 02_impact_valuation.py          # Net-resource ecological impact, composite index, V_env, BCR
├── 03_monte_carlo.py               # Parametric uncertainty propagation, N = 5,000
├── 04_irf_resilience.py            # Stochastic IRF, recovery time, critical probability
├── 05_policy_scenarios.py          # Governance, guarantee, and climate-stress scenarios
├── main.py                         # Full orchestrator and output audit
│
├── fig_01a_price_greenium.png       # Pricing and default-risk diagnostics
├── fig_01b_kpi_coupon.png           # KPI coupon profiles
├── fig_01c_pbar_heatmap.png         # Implicit default threshold heatmap
├── fig_02a_impact_trajectory.png    # Ecological trajectory sensitivity
├── fig_02b_composite_index.png      # Composite index decomposition
├── fig_02c_venv_bcr_sensitivity.png # Environmental value and BCR sensitivity
├── fig_03a_mc_distributions.png     # Monte Carlo output distributions
├── fig_03b_mc_scatter.png           # BCR and V_env joint distribution
├── fig_03c_tornado_chart.png        # Tornado sensitivity chart
├── fig_04a_irf_main.png             # Stochastic impulse response
├── fig_04b_resilience_metrics.png   # Recovery and critical-probability grid
├── fig_04c_distribution_horizons.png# Shock distribution by horizon
│
├── table_01_calibration.csv         # Reference scenario indicators
├── table_02_venv_bcr.csv            # Ecological scenarios
├── table_03_mc_stats.csv            # Monte Carlo summary statistics
├── table_04_resilience.csv          # Resilience metrics
└── table_05_policy_scenarios.csv    # Practical policy scenarios
```

---

## 🧠 Model kernel

### 1. Greenium-adjusted issue price

$$
P_0=\sum_{t=1}^{T}\frac{cF}{(1+r-\eta)^t}+\frac{F}{(1+r-\eta)^T}.
$$

The greenium $\eta$ captures the financing-cost gain associated with credible biodiversity commitments, monitoring quality, and independent verification.

### 2. Expected fiscal cost

$$
C_{\mathrm{tot}}
=\sum_{t=1}^{T}(cF+\kappa F)(1-p)^t e^{-rt}
+F(1-p)^T e^{-rT}.
$$

This block keeps debt service, compliance costs, and default risk in the same intertemporal accounting frame.

### 3. Net implementation envelope

$$
M=\max\{\alpha P_0-\kappa F+\Gamma,0\}.
$$

This equation is the computational bridge between finance and ecology. It ensures that monitoring and verification costs reduce field resources, while concessional support or partner-backed resources increase them.

### 4. Ecological production

$$
I(t)=A\left(\frac{M}{10^6}\right)^\beta e^{-\delta t}.
$$

The scale factor is calibrated once under the reference scenario:

$$
A=\frac{I^\star}{\left(M_{\mathrm{ref}}/10^6\right)^{\beta_{\mathrm{ref}}}}.
$$

Hence, only the reference scenario is normalized at $I(0)=I^\star$. Alternative governance, financing, and climate-stress scenarios can move the initial outcome above or below the target.

### 5. Composite biodiversity index

$$
I(t)=\omega_L L(t)+\omega_H H(t)+\omega_S S(t),
\qquad \omega_L+\omega_H+\omega_S=1.
$$

The index combines biological, habitat, and socio-economic sub-indicators, with floor rules to avoid masking biodiversity deterioration through improvements in other components.

### 6. Environmental valuation and BCR

$$
V_{\mathrm{env}}=\sum_{t=0}^{T}I(t)V_e e^{-rt},
\qquad
\mathrm{BCR}=\frac{V_{\mathrm{env}}}{C_{\mathrm{tot}}}.
$$

### 7. KPI-indexed coupon

$$
C_t=cF\left[1+\theta\frac{I(t)-I^\star}{I^\star}\right],
\qquad C_t\in[C_{\mathrm{floor}},C_{\mathrm{cap}}].
$$

### 8. Stochastic resilience

$$
\Delta I_t=\rho\Delta I_{t-1}+\sigma\varepsilon_t,
\qquad
\mathbb{E}[\Delta I_t]=\rho^t\Delta I_0.
$$

Resilience is summarized by:

$$
T_R(\tau)=\min\{t:\mathbb{E}[\Delta I_t]\geq\tau\},
\qquad
\pi_\tau=\mathbb{P}\left(\min_{0\leq s\leq T}\Delta I_s<\tau\right).
$$

---

## 📊 Reference calibration dashboard

| Parameter | Symbol | Value |
|---|---:|---:|
| Face value | $F$ | 10,000,000 USD |
| Maturity | $T$ | 10 years |
| Coupon rate | $c$ | 5.0% |
| Reference discount rate | $r$ | 3.0% |
| Greenium | $\eta$ | 0.5% |
| Compliance cost | $\kappa$ | 0.2% of face value |
| Default probability | $p$ | 1.0% |
| Concessional support | $\Gamma$ | 0 USD |
| Conservation fraction | $\alpha$ | 0.85 |
| Production elasticity | $\beta$ | 0.80 |
| Ecological depreciation | $\delta$ | 0.02 |
| Target outcome | $I^\star$ | 5,000 lemur-equivalent units |
| Shadow value | $V_e$ | 10,000 USD/unit |
| KPI indexation intensity | $\theta$ | 0.20 |
| Shock persistence | $\rho$ | 0.70 |
| Shock volatility | $\sigma$ | 0.045 |
| Composite weights | $(\omega_L,\omega_H,\omega_S)$ | (0.50, 0.30, 0.20) |

### ✨ Reference outputs

| Indicator | Value |
|---|---:|
| Issuance price $P_0$ | 12.188 M USD |
| Net implementation resources $M$ | 10.340 M USD |
| Discounted cost $C_{\mathrm{tot}}$ | 10.899 M USD |
| Environmental value $V_{\mathrm{env}}$ | 433.715 M USD |
| Benefit-cost ratio | 39.792 |
| Implicit default threshold $\bar p$ | 2.381% |
| Initial outcome $I(0)$ | 5,000 |
| Outcome at maturity $I(T)$ | 4,094 |

---

## 🧬 Script-by-script map

| Script | Role | Main outputs |
|---|---|---|
| `config.py` | Shared parameters, model equations, net financing, reference values | Core functions |
| `01_financial_structure.py` | Financial block and KPI coupon mechanics | Figures 1a--1c, Table 1 |
| `02_impact_valuation.py` | Ecological production and valuation based on $M$ | Figures 2a--2c, Table 2 |
| `03_monte_carlo.py` | Parameter uncertainty propagation | Figures 3a--3c, Table 3 |
| `04_irf_resilience.py` | Stochastic resilience after ecological shocks | Figures 4a--4c, Table 4 |
| `05_policy_scenarios.py` | Operational comparison of governance and shock scenarios | Table 5 |
| `main.py` | Pipeline orchestration and output audit | Full generation report |

---

## 🚀 Quick start

### 1. Create an environment

```bash
python -m venv .venv
source .venv/bin/activate      # Linux/macOS
# .venv\Scripts\activate       # Windows PowerShell
```

### 2. Install dependencies

```bash
pip install numpy pandas matplotlib scipy
```

### 3. Run the full pipeline

```bash
python main.py
```

### 4. Run selected modules

```bash
python 01_financial_structure.py
python 03_monte_carlo.py
python 05_policy_scenarios.py
```

The full pipeline generates **12 figures** and **5 CSV tables** in the repository root.

---

## 🖼️ Output gallery

| Block | Generated files |
|---|---|
| 🟩 Financial structure | `fig_01a_price_greenium.png`, `fig_01b_kpi_coupon.png`, `fig_01c_pbar_heatmap.png` |
| 🟨 Ecological valuation | `fig_02a_impact_trajectory.png`, `fig_02b_composite_index.png`, `fig_02c_venv_bcr_sensitivity.png` |
| 🟦 Monte Carlo | `fig_03a_mc_distributions.png`, `fig_03b_mc_scatter.png`, `fig_03c_tornado_chart.png` |
| 🟥 Resilience | `fig_04a_irf_main.png`, `fig_04b_resilience_metrics.png`, `fig_04c_distribution_horizons.png` |
| 🟪 Policy scenarios | `table_05_policy_scenarios.csv` |

---

## 📁 Generated tables

| Table | Description |
|---|---|
| `table_01_calibration.csv` | Reference indicators: $P_0$, $M$, $C_{\mathrm{tot}}$, $V_{\mathrm{env}}$, BCR, $\bar p$, $I(0)$, $I(T)$ |
| `table_02_venv_bcr.csv` | Environmental value and BCR under ecological scenarios |
| `table_03_mc_stats.csv` | Monte Carlo means, medians, standard deviations, and quantiles |
| `table_04_resilience.csv` | Recovery time, critical probability, and mid-horizon uncertainty |
| `table_05_policy_scenarios.csv` | Baseline, weak governance, strong governance, guarantee, and climate-stress scenarios |

---

## 🎛️ Design conventions

| Dimension | Convention |
|---|---|
| Typography | Palatino-style serif typography for consistency with the LaTeX manuscript |
| Visual identity | Green-finance palette with institutional blue, ecological green, amber, and risk red |
| Reproducibility | Fixed random seeds for stochastic simulations |
| Modularity | Parameters and pure functions in `config.py`; computation and I/O in numbered scripts |
| Scientific consistency | Ecological outcomes depend on $M$, not gross proceeds $\alpha P_0$ |
| Auditability | `main.py` checks the expected list of outputs after execution |

---

## 🧪 Reproducibility protocol

1. Clone or download the repository.
2. Install dependencies with `pip install numpy pandas matplotlib scipy`.
3. Run `python main.py`.
4. Verify that 12 `.png` figures and 5 `.csv` tables are generated.
5. Compare generated files with those cited in the manuscript.
6. Replace illustrative parameters with audited project, monitoring, or pricing data when available.

The code is designed for full replication of the article’s computational results and for future updating when official financial terms, monitoring indicators, verification costs, or concessional-support values become available.

---

## ⚠️ Scope and limitations

This repository is an analytical and simulation toolkit. It should not be interpreted as a final term sheet, an investment recommendation, or an official valuation of the Lemur Bond. The calibration is illustrative. The framework is intended to clarify mechanisms, reveal sensitivities, and support transparent updating as verified data become available.

---

## 🔗 Public replication link

```text
https://github.com/ramanambonona/lemurs_bond#repository-structure
```

---

## 📚 Citation

```bibtex
@unpublished{rasoloarimanana_ramanambonona_lemurbond_2026,
  author = {Rasoloarimanana, Hoby Nirina and Ramanambonona, Ambinintsoa},
  title  = {Lemur Bond and Biodiversity Finance in Madagascar: Pricing, Impact Dynamics, and Stochastic Resilience},
  note   = {Manuscript submitted to the Journal of Economics and Development},
  year   = {2026}
}
```

---

## 🛡️ License and reuse

This codebase is released for academic and research use in connection with the associated article. Please contact the authors for reuse beyond scholarly citation.

<div align="center">

### 🟢 Finance biodiversity. Verify outcomes. Strengthen resilience.

**Madagascar · Lemur conservation · Sovereign innovation · Evidence governance**

</div>
