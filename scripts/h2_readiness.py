import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os
import numpy as np
from scipy import stats

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROCESSED_DIR = os.path.join(SCRIPT_DIR, '..', 'data', 'processed')
OUTPUT_DIR = os.path.join(SCRIPT_DIR, '..', 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Loading master data...")
df = pd.read_csv(os.path.join(PROCESSED_DIR, 'master_data.csv'))

# ==========================================
# 1. DATA PREP
# ==========================================
plot_df = df[df['Total_Finance'] > 0].copy()
plot_df['Finance_Per_Capita'] = plot_df['Total_Finance'] / plot_df['Population']

# ==========================================
# 2. PLOTTING
# ==========================================
plt.figure(figsize=(10, 7))

# Scatter plot
sns.scatterplot(
    data=plot_df,
    x='Ready_2022',
    y='Finance_Per_Capita',
    color='teal',
    alpha=0.7,
    edgecolor='black',
    linewidth=0.5,
    s=70,
    label='Recipient Country'
)
plt.yscale('log')

# Regression in Log Space
x = plot_df['Ready_2022']
y_log = np.log10(plot_df['Finance_Per_Capita'])
slope, intercept, r_value, p_value, std_err = stats.linregress(x, y_log)

x_sorted = np.sort(x)
y_pred_log = intercept + slope * x_sorted
y_pred_raw = 10**y_pred_log

plt.plot(x_sorted, y_pred_raw, color='red', linewidth=2.5, label='Linear Regression (Log-Scale)')

# Formatting
plt.title('Adaptation Finance Per Capita against Institutional Readiness (2020-2024)', fontsize=14, fontweight='bold')
plt.xlabel('ND-GAIN Readiness Score', fontsize=12)
plt.ylabel('Adaptation Finance Per Capita (USD, Log Scale)', fontsize=12)

plt.grid(True, axis='y', linestyle='--', alpha=0.6)
plt.legend(loc='upper left')
plt.tight_layout()

out = os.path.join(OUTPUT_DIR, 'h2_readiness.png')
plt.savefig(out, dpi=300, bbox_inches='tight')
print(f"Saved plot to: {out}")

# ==========================================
# 3. SUMMARY
# ==========================================
print("\nLinear Regression Summary (Log10 Finance Per Capita ~ Readiness)")
print(f"Slope: {slope:.4f}")
print(f"R-squared: {r_value**2:.4f}")
print(f"P-value: {p_value:.4e}")
print(f"A 0.1 increase in Readiness Score is associated with a {10**(slope*0.1):.2f}x change in Finance Per Capita.")