import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import os
from scipy import stats
from statsmodels.stats.multitest import multipletests

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROCESSED_DIR = os.path.join(SCRIPT_DIR, '..', 'data', 'processed')
OUTPUT_DIR = os.path.join(SCRIPT_DIR, '..', 'output')

os.makedirs(OUTPUT_DIR, exist_ok=True)

master = pd.read_csv(os.path.join(PROCESSED_DIR, 'master_data.csv'))
sectors = pd.read_csv(os.path.join(PROCESSED_DIR, 'sector_finance.csv'))

target_sectors = [
    'Water_San',
    'Energy',
    'Agriculture',
    'Environment',
    'Multisector',
    'Other_Social',
    'Other_Economic',
    'Other'
]

quartile_labels = ['Q1 (least vuln)', 'Q2', 'Q3', 'Q4 (most vuln)']

# Restrict the country sample to observations with positive total finance.
country_data = master[
    master['Total_Finance'] > 0
][['ISO3', 'Vuln_2022', 'Total_Finance']].copy()

# Retain the sector categories present in the source data.
all_sectors = sorted(sectors['NDGAIN_Sector'].unique())

# ==========================================
# 1. COMPLETE COUNTRY-SECTOR MATRIX
# ==========================================

# Construct the full set of possible country-sector combinations.
# Absent records are treated as zero allocations under the assumption
# that the source omits country-sector pairs receiving no finance.

expected = pd.MultiIndex.from_product(
    [country_data['ISO3'].unique(), all_sectors],
    names=['ISO3', 'NDGAIN_Sector']
).to_frame(index=False)

# Merge observed sector allocations onto the complete matrix.
df = expected.merge(
    sectors,
    on=['ISO3', 'NDGAIN_Sector'],
    how='left',
    validate='one_to_one',
    indicator=True
)

# Identify the number of country-sector combinations absent from the source.
imputed_zero_count = (df['_merge'] == 'left_only').sum()

df['OBS_VALUE'] = df['OBS_VALUE'].fillna(0)
df = df.drop(columns='_merge')

# Attach country-level vulnerability and total finance information.
df = df.merge(
    country_data,
    on='ISO3',
    how='left',
    validate='many_to_one'
)

print("\nComplete Country Sector Matrix...")
print("Countries:", df['ISO3'].nunique())
print("Sector categories:", df['NDGAIN_Sector'].nunique())
print("Total country-sector observations:", len(df))
print("Absent combinations treated as zero:", imputed_zero_count)

# Robustness check
expected_count = (country_data['ISO3'].nunique() * len(all_sectors))

if len(df) != expected_count:
    raise ValueError(
        "The completed country-sector matrix has an unexpected number of rows."
    )

# ==========================================
# 2. RCA
# ==========================================

# Country share: proportion of each country's total finance
# allocated to a particular sector.
df['Country_Share'] = (df['OBS_VALUE'] / df['Total_Finance'])

# Global share: proportion of total sample sector finance allocated to each sector.
grand_total = df['OBS_VALUE'].sum()

global_share = (df.groupby('NDGAIN_Sector')['OBS_VALUE'].sum() / grand_total).rename('Global_Share')

#Robustness checks
print("\nGlobal Share Check...")
print("Total sector finance:", grand_total)
print("Global share total:", global_share.sum())

if not np.isclose(global_share.sum(), 1.0):
    raise ValueError(
        "Global sector shares do not sum to 1."
    )

if (global_share <= 0).any():
    raise ValueError("At least one sector has zero global finance; RCA is undefined.")

# Attach global sector shares to each country-sector observation.
df = df.merge(
    global_share,
    on='NDGAIN_Sector',
    how='left',
    validate='many_to_one'
)

# RCA compares a country's sector allocation with the global allocation.
df['RCA'] = df['Country_Share'] / df['Global_Share']

# Robustness check
country_share_totals = (
    df.groupby('ISO3')['Country_Share'].sum()
)

print("\nCountry Share Totals Check...")
print(country_share_totals.describe())

if not np.allclose(country_share_totals.values, 1.0, atol=0.01):
    print("Country sector shares do not all sum to 1.")


# ==========================================
# 3. SECTOR RCA REGRESSIONS
# ==========================================

# Logarithmic RCA is defined only for positive allocations so remove zero
df_plot = df[
    (df['OBS_VALUE'] > 0) &
    (df['RCA'] > 0) &
    np.isfinite(df['RCA']) &
    np.isfinite(df['Vuln_2022'])
].copy()

fig, axes = plt.subplots(4, 2, figsize=(14, 18))
axes = axes.flatten()

print("\nSector RCA Regressions... ")

p_values = []
tested_sectors = []

for i, sector in enumerate(target_sectors):

    ax = axes[i]

    sd = df_plot[
        df_plot['NDGAIN_Sector'] == sector
    ].copy()

    # Exclude sectors with insufficient observations or no variation in vulnerability, where linear regression is undefined.
    if len(sd) < 3 or sd['Vuln_2022'].nunique() < 2:
        ax.axis('off')
        print(f"[{sector}] Skipped: insufficient observations.")
        continue

    x = sd['Vuln_2022']
    y_log = np.log10(sd['RCA'])

    sd['Side'] = np.where(sd['RCA'] >= 1, 'Over-index (RCA >= 1)','Under-index (RCA < 1)')

    sns.scatterplot(
        data=sd,
        x='Vuln_2022',
        y='RCA',
        hue='Side',
        palette={
            'Over-index (RCA >= 1)': 'crimson',
            'Under-index (RCA < 1)': 'steelblue'
        },
        alpha=0.7,
        edgecolor='black',
        linewidth=0.5,
        s=55,
        ax=ax,
        legend=False
    )

    # Estimate the linear association between vulnerability and log10 RCA.
    slope, intercept, r_value, p_value, std_err = (
        stats.linregress(x, y_log)
    )

    p_values.append(p_value)
    tested_sectors.append(sector)

    # Transform fitted log10 RCA values back to the original RCA scale.
    xs = x.sort_values()
    yhat = 10 ** (intercept + slope * xs)

    ax.plot(
        xs,
        yhat,
        color='black',
        linewidth=2.5,
        label=f'Trend (R²={r_value**2:.3f})'
    )

    ax.axhline(
        1.0,
        color='gray',
        linestyle='--',
        linewidth=1.2,
        alpha=0.8
    )

    ax.set_yscale('log')

    ax.set_title(
        f'Vulnerability vs. RCA in {sector.replace("_", " ")}',
        fontsize=12,
        fontweight='bold'
    )

    ax.set_xlabel('ND-GAIN Vulnerability Score')
    ax.set_ylabel('Revealed Comparative Advantage (RCA)')
    ax.grid(True, linestyle='--', alpha=0.4)
    ax.legend(loc='upper left', fontsize=9)

    print(
        f"[{sector}] n={len(sd)} | "
        f"slope={slope:+.4f} | "
        f"R²={r_value**2:.4f} | "
        f"p={p_value:.3e}"
    )

plt.suptitle(
    'Revealed Comparative Advantage by Sector vs. Vulnerability '
    '(dashed line = global parity, RCA = 1)',
    fontsize=15,
    fontweight='bold',
    y=0.995
)

plt.tight_layout()

out = os.path.join(OUTPUT_DIR, 'h5_rca.png')

plt.savefig(out,dpi=300,bbox_inches='tight')
plt.close()

print(f"\nSaved plot to: {out}")


# ==========================================
# 4. Benjamini-Hochberg Correction
# ==========================================

print("\nBenjamini-Hochberg Correction...")

if p_values:
    rejected, p_adjusted, _, _ = multipletests(p_values, alpha=0.05, method='fdr_bh')

    for sector, original, adjusted, significant in zip(tested_sectors, p_values, p_adjusted, rejected):
        print(
            f"{sector}: "
            f"Original p={original:.4f} | "
            f"Adjusted p={adjusted:.4f} | "
            f"Significant={significant}"
        )

else:
    print("No sectors had sufficient observations for regression.")


# ==========================================
# 5. RCA BY QUARTILE
# ==========================================

# Assign countries to vulnerability quartiles using the master dataset.
master_q = master.copy()
master_q['Vuln_Quartile'] = pd.qcut(master_q['Vuln_2022'], 4,labels=quartile_labels)
# Attach quartile classifications to the completed country-sector matrix
df_q = df.merge(master_q[['ISO3', 'Vuln_Quartile']], on='ISO3', how='inner', validate='many_to_one')

# Retain both zero and positive allocations.
# Zero allocations have RCA = 0 and are included in the quartile summaries.
df_q = df_q[df_q['NDGAIN_Sector'].isin(target_sectors)].copy()

# Mean RCA across countries within each vulnerability quartile and sector.
mean_rca = (
    df_q.pivot_table(
        index='Vuln_Quartile',
        columns='NDGAIN_Sector',
        values='RCA',
        aggfunc='mean'
    )
    .reindex(index=quartile_labels, columns=target_sectors)
)

# Calculate the proportion of countries with RCA >= 1 in each group.
# Zero allocations are retained in the denominator as non-specialised cases.
df_q['Over'] = (df_q['RCA'] >= 1).astype(int)

pct_over = (
    df_q.pivot_table(
        index='Vuln_Quartile',
        columns='NDGAIN_Sector',
        values='Over',
        aggfunc='mean'
    )
    .reindex(index=quartile_labels, columns=target_sectors)
    * 100
)

# Record the number of countries contributing to each quartile-sector cell.
n_observed = (
    df_q.pivot_table(
        index='Vuln_Quartile',
        columns='NDGAIN_Sector',
        values='ISO3',
        aggfunc='nunique'
    )
    .reindex(index=quartile_labels, columns=target_sectors)
)

pd.set_option('display.float_format', lambda v: f'{v:6.2f}')

print("\nMean RCA by Vulnerability Quartile:")
print(mean_rca)

print("\n% OVER-INDEXING (RCA >= 1):")
print(pct_over)

print("\nNumber of countries in each quartile-sector:")
print(n_observed)

# Summary
print("\nSummary...")
print("Countries:", df['ISO3'].nunique())
print("Sectors:", df['NDGAIN_Sector'].nunique())
print("Country-sector observations:", len(df))
print("Zero allocations:", (df['OBS_VALUE'] == 0).sum())
print("Positive allocations:", (df['OBS_VALUE'] > 0).sum())
