import pandas as pd
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(SCRIPT_DIR, '..', 'data', 'raw')
PROCESSED_DIR = os.path.join(SCRIPT_DIR, '..', 'data', 'processed')

os.makedirs(PROCESSED_DIR, exist_ok=True)

oecd_file = os.path.join(RAW_DIR, 'oecd_riomarkers.csv')
vuln_file = os.path.join(RAW_DIR, 'vulnerability.csv')
ready_file = os.path.join(RAW_DIR, 'readiness.csv')
wb_file = os.path.join(RAW_DIR, 'world_bank_indicators.csv')

print("Starting master data preprocessing...")

# ==========================================
# 1. OECD Data (2020-2024)
# ==========================================
print("1/5: Processing OECD data...")
cols_to_load = ['RECIPIENT', 'SECTOR', 'SCORE', 'TIME_PERIOD', 'OBS_VALUE']
oecd = pd.read_csv(oecd_file, usecols=cols_to_load, low_memory=False)

oecd['OBS_VALUE'] = pd.to_numeric(oecd['OBS_VALUE'], errors='coerce')

# Filter for principal adaptation (SCORE == 2), 2020-2024, valid ISO3, sector codes
oecd = oecd[oecd['SCORE'] == 2]
oecd = oecd[(oecd['TIME_PERIOD'] >= 2020) & (oecd['TIME_PERIOD'] <= 2024)]
oecd = oecd[oecd['RECIPIENT'].str.match(r'^[A-Z]{3}$', na=False)]
oecd = oecd[oecd['SECTOR'] >= 10000] 

def map_sector_to_ndgain(code):
    code = int(code)
          
    # Water supply and sanitation (14)
    if 14010 <= code <= 14082: return 'Water_San'
    
    # Other social infrastructure and services (11, 12,13, 15, 16)
    if 11110 <= code <= 11430: return 'Other_Social' #Education
    if 12110 <= code <= 12382: return 'Other_Social' #Health
    if 13010 <= code <= 13081: return 'Other_Social'
    if 15110 <= code <= 15261: return 'Other_Social'
    if 16010 <= code <= 16080: return 'Other_Social'
    
    # Energy (23)
    if 23110 <= code <= 23642: return 'Energy'
    
    # Other economic infrastructure, production and services (21, 22, 24, 25, 32, 33)
    if 21010 <= code <= 21081: return 'Other_Economic'
    if 22010 <= code <= 22081: return 'Other_Economic'
    if 24010 <= code <= 24081: return 'Other_Economic'
    if 25010 <= code <= 25040: return 'Other_Economic'
    if 32110 <= code <= 32310: return 'Other_Economic' #Industry
    if 33110 <= code <= 33181: return 'Other_Economic' #Trade
    if code == 33210: return 'Other_Economic' #Tourism

    # Agriculture, forestry, fishing (31)
    if 31110 <= code <= 31391: return 'Agriculture'   
    
    # General environment protection (41)
    if 41010 <= code <= 41082: return 'Environment'
    
    # Other multisector (43)
    if 43010 <= code <= 43082: return 'Multisector'
    
    # Other (everything else, e.g., 510-998)
    return 'Other'

oecd['NDGAIN_Sector'] = oecd['SECTOR'].apply(map_sector_to_ndgain)

# List of OECD recipient countries (ISO3 codes)
oecd_recipients = oecd[['RECIPIENT']].drop_duplicates().rename(columns={'RECIPIENT': 'ISO3'})

# Total finance per country
country_totals = oecd.groupby('RECIPIENT')['OBS_VALUE'].sum().reset_index()
country_totals.rename(columns={'RECIPIENT': 'ISO3', 'OBS_VALUE': 'Total_Finance'}, inplace=True)

# Finance per sector per country
sector_data = oecd.groupby(['RECIPIENT', 'NDGAIN_Sector'])['OBS_VALUE'].sum().reset_index()
sector_data.rename(columns={'RECIPIENT': 'ISO3'}, inplace=True)

# ==========================================
# 2. WORLD BANK DATA (Population, ISO Codes)
# ==========================================

print("2/5: Processing World Bank data...")
wb_raw = pd.read_csv(wb_file)

wb_clean = wb_raw[wb_raw['Series Name'] == 'Population, total'][['ISO3', '2022 [YR2022]']].copy()
wb_clean.rename(columns={'2022 [YR2022]': 'Population'}, inplace=True)

wb_clean['Population'] = pd.to_numeric(wb_clean['Population'], errors='coerce')
wb_clean = wb_clean.dropna(subset=['ISO3', 'Population'])
wb_clean = wb_clean[wb_clean['ISO3'].str.match(r'^[A-Z]{3}$', na=False)]

print(f"Successfully parsed {len(wb_clean)} countries from World Bank data.")

# ==========================================
# 3. ND-GAIN VULNERABILITY & READINESS (2022)
# ==========================================
print("3/5: Processing ND-GAIN Vulnerability & Readiness data...")

vuln = pd.read_csv(vuln_file)
vuln_clean = vuln[['ISO3', '2022']].copy()
vuln_clean.rename(columns={'2022': 'Vuln_2022'}, inplace=True)
vuln_clean['Vuln_2022'] = pd.to_numeric(vuln_clean['Vuln_2022'], errors='coerce')

ready = pd.read_csv(ready_file)
ready_clean = ready[['ISO3', '2022']].copy()
ready_clean.rename(columns={'2022': 'Ready_2022'}, inplace=True)
ready_clean['Ready_2022'] = pd.to_numeric(ready_clean['Ready_2022'], errors='coerce')

ndgain_clean = pd.merge(vuln_clean, ready_clean, on='ISO3', how='inner')
ndgain_clean = ndgain_clean.dropna(subset=['Vuln_2022', 'Ready_2022'])

# ==========================================
# 4. MERGE EVERYTHING & SAVE
# ==========================================
print("4/4: Merging all datasets...")

# Base the master dataset on OECD recipients to avoid including donor countries
merged = pd.merge(oecd_recipients, ndgain_clean, on='ISO3', how='inner')
merged = pd.merge(merged, wb_clean, on='ISO3', how='inner')
merged = pd.merge(merged, country_totals, on='ISO3', how='left')

# Fill missing finance with 0 (for countries that passed filters but had no valid OBS_VALUE)
merged['Total_Finance'] = merged['Total_Finance'].fillna(0)

# Drop any remaining missing values in key indicators
merged = merged.dropna(subset=['Vuln_2022', 'Ready_2022', 'Population'])

print("\n=== PREPROCESSING COMPLETE ===")
print(f"Final master dataset: {len(merged)} countries")

# Save the master country-level dataset
merged.to_csv(
    os.path.join(PROCESSED_DIR, 'master_data.csv'),
    index=False
)

# Save the sector-level dataset (needed for calculating diversity later)
sector_data.to_csv(
    os.path.join(PROCESSED_DIR, 'sector_finance.csv'),
    index=False
)

print(f"Saved 'master_data.csv' and 'sector_finance.csv' to {PROCESSED_DIR}")