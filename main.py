"""
main.py – Lemur Bond: main orchestrator
=======================================
Runs the simulation scripts in sequence and prints a final summary.

Usage:
    python main.py
"""

import os, sys, time, importlib.util, shutil

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

SCRIPTS = [
    ('01_financial_structure.py', 'Financial structure, greenium, KPI coupon'),
    ('02_impact_valuation.py', 'Ecological impact, composite index, V_env, BCR'),
    ('03_monte_carlo.py', 'Monte Carlo: parametric distributions'),
    ('04_irf_resilience.py', 'Stochastic IRF, resilience, metrics T_R and pi_tau'),
    ('05_policy_scenarios.py', 'Practical policy scenarios and outputs'),
]

OUTPUTS = {
    'Figures': [
        'fig_01a_price_greenium.png',
        'fig_01b_kpi_coupon.png',
        'fig_01c_pbar_heatmap.png',
        'fig_02a_impact_trajectory.png',
        'fig_02b_composite_index.png',
        'fig_02c_venv_bcr_sensitivity.png',
        'fig_03a_mc_distributions.png',
        'fig_03b_mc_scatter.png',
        'fig_03c_tornado_chart.png',
        'fig_04a_irf_main.png',
        'fig_04b_resilience_metrics.png',
        'fig_04c_distribution_horizons.png',
    ],
    'CSV Tables': [
        'table_01_calibration.csv',
        'table_02_venv_bcr.csv',
        'table_03_mc_stats.csv',
        'table_04_resilience.csv',
        'table_05_policy_scenarios.csv',
    ]
}

print('=' * 62)
print('   LEMUR BOND — Simulations and Figures (LaTeX → Python)')
print('=' * 62)

t_total_start = time.time()
for script_file, description in SCRIPTS:
    script_path = os.path.join(BASE, script_file)
    print(f"\n{'─'*62}")
    print(f"▶  {script_file}")
    print(f"   {description}")
    print(f"{'─'*62}")
    t_start = time.time()
    spec = importlib.util.spec_from_file_location('module', script_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    print(f'   Duration: {time.time()-t_start:.1f}s')

# Mirror figures to the LaTeX results_EN folder under both naming conventions.
results_dir = os.path.join(BASE, 'results_EN')
os.makedirs(results_dir, exist_ok=True)
for fig in OUTPUTS['Figures']:
    src = os.path.join(BASE, fig)
    if os.path.exists(src):
        # results_cleaned.tex uses en_fig_* filenames
        shutil.copy2(src, os.path.join(results_dir, 'en_' + fig))
        shutil.copy2(src, os.path.join(results_dir, 'en_' + fig.replace('fig_', 'fig_', 1)))
        shutil.copy2(src, os.path.join(results_dir, 'en_' + fig.replace('fig_', '', 1)))

elapsed = time.time() - t_total_start
print(f"\n{'═'*62}")
print(f'   OUTPUT SUMMARY  (total duration: {elapsed:.0f}s)')
print(f"{'═'*62}")
for category, files in OUTPUTS.items():
    print(f"\n  {category}:")
    for f in files:
        path = os.path.join(BASE, f)
        status = '✓' if os.path.exists(path) else '✗ MISSING'
        size = f'({os.path.getsize(path)//1024} KB)' if os.path.exists(path) else ''
        print(f'    {status}  {f}  {size}')
print(f"\n{'═'*62}")
print('   All files are saved in the script directory.')
print(f"{'═'*62}\n")
