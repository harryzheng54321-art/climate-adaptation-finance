import pandas as pd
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
# 1. DATA PREP
# ==========================================
df = pd.merge(sectors, master[['ISO3', 'Vuln_2022', 'Total_Finance']], on='ISO3', how='inner')
df = df[df['Total_Finance'] > 0]

# Calculate the SHARE of total finance that goes to each 7 sectors
df['Share'] = df['OBS_VALUE'] / df['Total_Finance']

target_sectors = [
    'Water_San',
    'Energy',
    'Agriculture',
    'Environment',
    'Multisector',
    'Other_Social',
    'Other_Economic',
    'Other',
    ]
df_filtered = df[df['NDGAIN_Sector'].isin(target_sectors)]

# ==========================================
# 2. PLOTTING (4x2 Grid)
# ==========================================
fig, axes = plt.subplots(4, 2, figsize=(12, 16))
axes = axes.flatten() 

print("\nSector Regression...")

for i, sector in enumerate(target_sectors):
    ax = axes[i]
    sector_data = df_filtered[df_filtered['NDGAIN_Sector'] == sector]
    
    x = sector_data['Vuln_2022']
    y = sector_data['Share']
    
    # Scatter plot
    sns.scatterplot(
        data=sector_data, x='Vuln_2022', y='Share', 
        color='steelblue', alpha=0.6, edgecolor='black', linewidth=0.5, s=50, ax=ax
    )
    
    # Linear Regression
    slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
        
    x_sorted = x.sort_values()
    y_pred = intercept + slope * x_sorted
    ax.plot(x_sorted, y_pred, color='red', linewidth=2, label=f'Trend (R²={r_value**2:.3f})')
        
    print(f"[{sector}] Slope: {slope:.4f} | R²: {r_value**2:.4f} | P-value: {p_value:.4e}")

    # Formatting
    ax.set_title(f'Share of Finance in {sector.replace("_", " ")} against Vulnerability', fontsize=12, fontweight='bold')
    ax.set_xlabel('ND-GAIN Vulnerability Score')
    ax.set_ylabel('Share of Total Adaptation Finance (0.0 to 1.0)')
    ax.set_ylim(-0.05, 1.05) 
    ax.grid(True, linestyle='--', alpha=0.5)
    ax.legend(loc='upper left')


plt.suptitle('Sectoral Distribution of Adaptation Finance by Vulnerability', fontsize=16, fontweight='bold', y=0.98)
plt.tight_layout()

out = os.path.join(OUTPUT_DIR, 'h3_sectors.png')
plt.savefig(out, dpi=300, bbox_inches='tight')
print(f"\nSaved plot to: {out}")