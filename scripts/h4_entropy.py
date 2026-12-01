import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import os
from scipy import stats

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROCESSED_DIR = os.path.join(SCRIPT_DIR, '..', 'data', 'processed')
OUTPUT_DIR = os.path.join(SCRIPT_DIR, '..', 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Loading data...")
master = pd.read_csv(os.path.join(PROCESSED_DIR, 'master_data.csv'))
sectors = pd.read_csv(os.path.join(PROCESSED_DIR, 'sector_finance.csv'))

# ==========================================
# 1A. CALCULATE SHANNON ENTROPY
# ==========================================
# Total finance share per sector per country
df = pd.merge(sectors, master[['ISO3', 'Total_Finance']], on='ISO3', how='inner')
df = df[df['Total_Finance'] > 0]

df['Share'] = df['OBS_VALUE'] / df['Total_Finance']
share_sums = df.groupby('ISO3')['Share'].sum()

# Robustness check
print("\nSector Sum Check...")
print(share_sums.describe())

print("\nCountries whose sector shares do not sum approximately to 1:")
print(share_sums[~np.isclose(share_sums, 1, atol=0.05)])

# Shannon Entropy for group of sectors
def calc_entropy(group):
    shares = group['Share']
    shares = shares[shares > 0] #Filter out zero
    if len(shares) == 0:
        return 0
    return -np.sum(shares * np.log(shares))

# Entropy for each country
entropy_df = df.groupby('ISO3').apply(calc_entropy).reset_index()
entropy_df.rename(columns={0: 'Portfolio_Entropy'}, inplace=True)

# Merge entropy back with vulnerability scores
plot_df = pd.merge(entropy_df, master[['ISO3', 'Vuln_2022']], on='ISO3', how='inner')

# ==========================================
# 1B. PLOTTING
# ==========================================
plt.figure(figsize=(10, 7))

# Scatter plot
sns.scatterplot(
    data=plot_df,
    x='Vuln_2022',
    y='Portfolio_Entropy',
    color='purple',
    alpha=0.7,
    edgecolor='black',
    linewidth=0.5,
    s=70,
    label='Recipient Country'
)

# Linear Regression
x = plot_df['Vuln_2022']
y = plot_df['Portfolio_Entropy']

if len(plot_df) > 2:
    slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
    
    x_sorted = x.sort_values()
    y_pred = intercept + slope * x_sorted
    plt.plot(x_sorted, y_pred, color='red', linewidth=2.5, label=f'Trend (R²={r_value**2:.3f})')
    
    print("\nEntropy Regression Summary...")
    print(f"Slope: {slope:.4f}")
    print(f"R-squared: {r_value**2:.4f}")
    print(f"P-value: {p_value:.4e}")

# Formatting
plt.title('Sectoral Portfolio Diversity vs. Climate Vulnerability', fontsize=14, fontweight='bold')
plt.xlabel('ND-GAIN Vulnerability Score)', fontsize=12)
plt.ylabel('Shannon Entropy', fontsize=12)

plt.grid(True, linestyle='--', alpha=0.6)
plt.legend(loc='upper right')
plt.tight_layout()

out = os.path.join(OUTPUT_DIR, 'h4_entropy.png')
plt.savefig(out, dpi=300, bbox_inches='tight')
print(f"\nSaved plot to: {out}")

# ==========================================
# 2. COSINE SIMILARITY
# ==========================================
from scipy.spatial.distance import cosine
from itertools import product, combinations

print("\nCosine Similarity...")

# Robustness - against duplicates
duplicates = df[df.duplicated(
    subset=['ISO3', 'NDGAIN_Sector'],
    keep=False
)]

print("\nDuplicate Country-Sector Observations...")
print("Number of duplicate rows:", len(duplicates))
print(duplicates[['ISO3', 'NDGAIN_Sector', 'OBS_VALUE']])

portfolio_matrix = df.pivot_table(index='ISO3', columns='NDGAIN_Sector', values='Share', fill_value=0)

# Keep countries represented in the finance matrix
master_q = master.copy()
master_q = master_q[master_q['ISO3'].isin(portfolio_matrix.index)].copy()

master_q['Vuln_Quartile'] = pd.qcut(master_q['Vuln_2022'], 4, labels=('Q1 (Least)', 'Q2', 'Q3', 'Q4 (Most)'))

q1_isos = master_q[master_q['Vuln_Quartile'] == 'Q1 (Least)']['ISO3'].tolist()
q4_isos = master_q[ master_q['Vuln_Quartile'] == 'Q4 (Most)']['ISO3'].tolist()

print("\nQuartile Sample Sizes...")
print("Q1 (Least Vulnerable):", len(q1_isos))
print("Q4 (Most Vulnerable):", len(q4_isos))


#avg pairwise distances
def avg_distance(group_a, group_b):

    distances = []

    # Within-group comparisons: unique pairs, excluding self-comparisons
    if group_a == group_b:
        pairs = combinations(group_a, 2)

    # Between-group comparisons
    else:
        pairs = product(group_a, group_b)

    for i, j in pairs:

        vec_i = portfolio_matrix.loc[i].values
        vec_j = portfolio_matrix.loc[j].values

        distances.append(cosine(vec_i, vec_j))

    return np.mean(distances)


dist_within_q1 = avg_distance(q1_isos, q1_isos)
dist_within_q4 = avg_distance(q4_isos, q4_isos)
dist_q1_vs_q4 = avg_distance(q1_isos, q4_isos)

print("\nPortfolio Distance Results...")
print(f"Within Q1 (Least Vulnerable): {dist_within_q1:.4f}")
print(f"Within Q4 (Most Vulnerable):  {dist_within_q4:.4f}")
print(f"Between Q1 and Q4:            {dist_q1_vs_q4:.4f}")

# Robustness - Permutation Test
all_countries = q1_isos + q4_isos

n_q1 = len(q1_isos)
n_q4 = len(q4_isos)

rng = np.random.default_rng(42)
n_permutations = 5000

random_diffs = []

for _ in range(n_permutations):

    shuffled = rng.permutation(all_countries)

    random_q1 = list(shuffled[:n_q1])
    random_q4 = list(shuffled[n_q1:])

    diff = (avg_distance(random_q4, random_q4) - avg_distance(random_q1, random_q1))
    random_diffs.append(diff)

random_diffs = np.array(random_diffs)
observed_diff = dist_within_q4 - dist_within_q1

# One-sided permutation p-value:
# Tests whether Q4 distance is greater than Q1 distance.

p_value = (np.sum(random_diffs >= observed_diff) + 1) / (n_permutations + 1)

print("\nPermutation Test...")
print("Permutation p-value:", round(p_value, 4))
