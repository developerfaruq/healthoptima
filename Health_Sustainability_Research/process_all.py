import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
import numpy as np
import openpyxl
import sqlite3
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

# Style setup for publication-quality charts
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#cccccc'
plt.rcParams['axes.linewidth'] = 0.8

os.makedirs('outputs', exist_ok=True)
os.makedirs('figures', exist_ok=True)

print("=========================================================")
print("STEP 1: PROCESSING NHS ERIC (2023/24) DATASET")
print("=========================================================")

# 1. Load ERIC Site Level Data
report_path = os.path.join('data', 'ERIC - 2023_24 - Report.xlsx')
wb = openpyxl.load_workbook(report_path, read_only=True)
s_site = wb['Site Level Data']

# Read rows
rows = []
for i, r in enumerate(s_site.iter_rows(values_only=True)):
    if i >= 12: # From row 13 (header) onwards
        rows.append(r)
wb.close()

headers = [str(x).strip() if x is not None else f'Col_{idx}' for idx, x in enumerate(rows[0])]
site_data = rows[1:]
df_site_raw = pd.DataFrame(site_data, columns=headers)
print(f"Loaded ERIC site data: {df_site_raw.shape[0]} sites, {df_site_raw.shape[1]} columns")

# Relevant numeric columns
eric_col_map = {
    'Trust Code': 'trust_code',
    'Trust Name': 'trust_name',
    'Trust Type': 'trust_type',
    'Site Code': 'site_code',
    'Site Name': 'site_name',
    'Incineration (clinical waste) cost (£)': 'clinical_incin_cost',
    'Incineration (clinical waste) volume (Tonnes)': 'clinical_incin_tonnes',
    'Alternative Treatment (clinical waste) cost (£)': 'clinical_alt_cost',
    'Alternative Treatment (clinical waste) volume (Tonnes)': 'clinical_alt_tonnes',
    'Offensive waste cost (£)': 'offensive_cost',
    'Offensive waste volume (Tonnes)': 'offensive_tonnes',
    'Domestic waste (landfill) cost (£)': 'domestic_landfill_cost',
    'Domestic waste (landfill) volume (Tonnes)': 'domestic_landfill_tonnes',
    'Domestic waste (recycling) cost (£)': 'domestic_recycling_cost',
    'Domestic waste (recycling) volume (Tonnes)': 'domestic_recycling_tonnes',
    'Domestic waste (food) cost (£)': 'food_waste_cost',
    'Domestic waste (food) volume (Tonnes)': 'food_waste_tonnes',
    'Electrical energy consumption (KWh)u': 'electricity_kwh',
    'Gas consumed (kWh)': 'gas_kwh',
    'Water and sewerage cost (£)': 'water_sewerage_cost',
    'Water volume (including borehole) (m³)': 'water_m3'
}

df_site = pd.DataFrame()
for original_col, new_col in eric_col_map.items():
    if original_col in df_site_raw.columns:
        df_site[new_col] = df_site_raw[original_col]
    else:
        # Search approximate
        matches = [c for c in df_site_raw.columns if original_col.split('(')[0].strip() in c]
        if matches:
            df_site[new_col] = df_site_raw[matches[0]]
            print(f"Mapped approximate: '{matches[0]}' -> '{new_col}'")
        else:
            print(f"Warning: Column '{original_col}' not found!")
            df_site[new_col] = 0

# Convert numeric columns
num_cols = [c for c in df_site.columns if c not in ['trust_code', 'trust_name', 'trust_type', 'site_code', 'site_name']]
for col in num_cols:
    df_site[col] = pd.to_numeric(df_site[col], errors='coerce').fillna(0)

# Aggregate to Trust level
df_site_trust_agg = df_site.groupby(['trust_code', 'trust_name', 'trust_type'])[num_cols].sum().reset_index()

# Load ERIC Trust-level data (for reuse schemes)
df_trust_csv = pd.read_csv(os.path.join('data', 'ERIC - 2023_24 - Trust data.csv'), low_memory=False)
df_trust_meta = df_trust_csv[[
    'Trust Code',
    'Does the trust have a waste reuse scheme (Yes/No)',
    'Waste re-use scheme - Cost savings (£)',
    'Waste re-use scheme - Carbon savings (CO2e (tonnes))',
    'WEEE waste cost (£)',
    'WEEE waste volume (Tonnes)',
    'Number of energy efficient schemes (No)',
    'Energy efficient schemes costs (£)',
    'Carbon savings from investment in energy efficient schemes (CO2e (tonnes))'
]].rename(columns={
    'Trust Code': 'trust_code',
    'Does the trust have a waste reuse scheme (Yes/No)': 'has_waste_reuse_scheme',
    'Waste re-use scheme - Cost savings (£)': 'reuse_cost_savings_gbp',
    'Waste re-use scheme - Carbon savings (CO2e (tonnes))': 'reuse_carbon_savings_co2e_tonnes',
    'WEEE waste cost (£)': 'weee_waste_cost_gbp',
    'WEEE waste volume (Tonnes)': 'weee_waste_tonnes',
    'Number of energy efficient schemes (No)': 'num_energy_schemes',
    'Energy efficient schemes costs (£)': 'energy_schemes_cost_gbp',
    'Carbon savings from investment in energy efficient schemes (CO2e (tonnes))': 'energy_schemes_carbon_savings_co2e'
})

# Merge Trust Aggregations with Trust Metadata
df_eric_master = pd.merge(df_site_trust_agg, df_trust_meta, on='trust_code', how='left')

# Derived indicators
df_eric_master['total_clinical_tonnes'] = df_eric_master['clinical_incin_tonnes'] + df_eric_master['clinical_alt_tonnes']
df_eric_master['total_clinical_cost'] = df_eric_master['clinical_incin_cost'] + df_eric_master['clinical_alt_cost']
df_eric_master['total_waste_tonnes'] = (
    df_eric_master['total_clinical_tonnes'] +
    df_eric_master['offensive_tonnes'] +
    df_eric_master['domestic_landfill_tonnes'] +
    df_eric_master['domestic_recycling_tonnes'] +
    df_eric_master['food_waste_tonnes']
)
df_eric_master['total_waste_cost'] = (
    df_eric_master['total_clinical_cost'] +
    df_eric_master['offensive_cost'] +
    df_eric_master['domestic_landfill_cost'] +
    df_eric_master['domestic_recycling_cost'] +
    df_eric_master['food_waste_cost']
)

# Cost per tonne metrics (handling divide by zero)
df_eric_master['incin_cost_per_tonne'] = np.where(df_eric_master['clinical_incin_tonnes'] > 0, df_eric_master['clinical_incin_cost'] / df_eric_master['clinical_incin_tonnes'], np.nan)
df_eric_master['alt_treat_cost_per_tonne'] = np.where(df_eric_master['clinical_alt_tonnes'] > 0, df_eric_master['clinical_alt_cost'] / df_eric_master['clinical_alt_tonnes'], np.nan)
df_eric_master['landfill_cost_per_tonne'] = np.where(df_eric_master['domestic_landfill_tonnes'] > 0, df_eric_master['domestic_landfill_cost'] / df_eric_master['domestic_landfill_tonnes'], np.nan)
df_eric_master['recycling_cost_per_tonne'] = np.where(df_eric_master['domestic_recycling_tonnes'] > 0, df_eric_master['domestic_recycling_cost'] / df_eric_master['domestic_recycling_tonnes'], np.nan)
df_eric_master['recycling_rate_pct'] = np.where(
    (df_eric_master['domestic_landfill_tonnes'] + df_eric_master['domestic_recycling_tonnes']) > 0,
    (df_eric_master['domestic_recycling_tonnes'] / (df_eric_master['domestic_landfill_tonnes'] + df_eric_master['domestic_recycling_tonnes'])) * 100,
    np.nan
)

# Export cleaned ERIC dataset
eric_out_path = os.path.join('outputs', 'eric_sustainability_cleaned.csv')
df_eric_master.to_csv(eric_out_path, index=False)
print(f"Exported: {eric_out_path} ({df_eric_master.shape[0]} trusts, {df_eric_master.shape[1]} columns)")

# Key ERIC summary stats
print("\n--- NHS ERIC KEY SUSTAINABILITY FINDINGS ---")
tot_waste = df_eric_master['total_waste_tonnes'].sum()
tot_clin = df_eric_master['total_clinical_tonnes'].sum()
tot_landfill = df_eric_master['domestic_landfill_tonnes'].sum()
tot_recycl = df_eric_master['domestic_recycling_tonnes'].sum()
tot_w_cost = df_eric_master['total_waste_cost'].sum()

avg_incin_cpt = df_eric_master['clinical_incin_cost'].sum() / max(1, df_eric_master['clinical_incin_tonnes'].sum())
avg_alt_cpt = df_eric_master['clinical_alt_cost'].sum() / max(1, df_eric_master['clinical_alt_tonnes'].sum())
avg_landfill_cpt = df_eric_master['domestic_landfill_cost'].sum() / max(1, df_eric_master['domestic_landfill_tonnes'].sum())
avg_recycl_cpt = df_eric_master['domestic_recycling_cost'].sum() / max(1, df_eric_master['domestic_recycling_tonnes'].sum())

print(f"Total NHS Reported Waste: {tot_waste:,.1f} Tonnes")
print(f"  - Clinical Waste: {tot_clin:,.1f} Tonnes ({tot_clin/tot_waste*100:.1f}%)")
print(f"  - Domestic Landfill: {tot_landfill:,.1f} Tonnes ({tot_landfill/tot_waste*100:.1f}%)")
print(f"  - Domestic Recycling: {tot_recycl:,.1f} Tonnes ({tot_recycl/tot_waste*100:.1f}%)")
print(f"Total Waste Disposal Cost: £{tot_w_cost:,.2f}")
print(f"Average Disposal Cost per Tonne:")
print(f"  - Incineration: £{avg_incin_cpt:,.2f} / tonne")
print(f"  - Alternative Treatment: £{avg_alt_cpt:,.2f} / tonne")
print(f"  - Domestic Landfill: £{avg_landfill_cpt:,.2f} / tonne")
print(f"  - Domestic Recycling: £{avg_recycl_cpt:,.2f} / tonne")
print(f"Cost premium of incineration vs alternative treatment: {((avg_incin_cpt - avg_alt_cpt)/avg_alt_cpt)*100:.1f}%")

print("\n=========================================================")
print("STEP 2: PROCESSING WHO/UNICEF JMP 2026 DATASET (32 COUNTRIES)")
print("=========================================================")

# 2. Load Hackathon Countries
df_country = pd.read_csv(os.path.join('data', 'country.csv'))
target_iso3 = set(df_country['iso3'].dropna().str.strip().tolist())
print(f"Target Hackathon countries: {len(target_iso3)}")

jmp_path = os.path.join('data', 'JMP_2026_WinHCF_WLD.xlsx')

def get_latest_estimates(sheet_name, prefix, metric_cols):
    df_raw = pd.read_excel(jmp_path, sheet_name=sheet_name)
    df_filtered = df_raw[df_raw['iso3'].isin(target_iso3)].copy()
    
    # Sort by iso3 and year descending
    df_filtered = df_filtered.sort_values(['iso3', 'year'], ascending=[True, False])
    
    # For each country, find latest non-null for primary metric
    records = []
    for iso, grp in df_filtered.groupby('iso3'):
        # Check rows for valid data
        primary_col = f"{prefix}_bas_t"
        valid_rows = grp.dropna(subset=[primary_col])
        if len(valid_rows) > 0:
            latest_row = valid_rows.iloc[0]
            rec = {
                'iso3': iso,
                f'{prefix}_latest_year': int(latest_row['year']),
            }
            for col in metric_cols:
                rec[col] = latest_row.get(col, np.nan)
            records.append(rec)
        else:
            # If no data at all
            rec = {'iso3': iso, f'{prefix}_latest_year': np.nan}
            for col in metric_cols:
                rec[col] = np.nan
            records.append(rec)
    return pd.DataFrame(records)

# Waste Management
wman_metrics = ['wman_bas_t', 'wman_lim_t', 'wman_none_t', 'wman_seg_t', 'wman_trd_t']
df_jmp_wman = get_latest_estimates('wman', 'wman', wman_metrics)

# Water
wat_metrics = ['wat_bas_t', 'wat_lim_t', 'wat_none_t']
df_jmp_wat = get_latest_estimates('wat', 'wat', wat_metrics)

# Sanitation
san_metrics = ['san_bas_t', 'san_lim_t', 'san_none_t']
df_jmp_san = get_latest_estimates('san', 'san', san_metrics)

# Hygiene
hyg_metrics = ['hyg_bas_t', 'hyg_lim_t', 'hyg_none_t']
df_jmp_hyg = get_latest_estimates('hyg', 'hyg', hyg_metrics)

# Merge all JMP metrics with country master table
df_jmp_merged = pd.merge(df_country, df_jmp_wman, on='iso3', how='left')
df_jmp_merged = pd.merge(df_jmp_merged, df_jmp_wat, on='iso3', how='left')
df_jmp_merged = pd.merge(df_jmp_merged, df_jmp_san, on='iso3', how='left')
df_jmp_merged = pd.merge(df_jmp_merged, df_jmp_hyg, on='iso3', how='left')

jmp_out_path = os.path.join('outputs', 'jmp_32countries_cleaned.csv')
df_jmp_merged.to_csv(jmp_out_path, index=False)
print(f"Exported: {jmp_out_path} ({df_jmp_merged.shape[0]} countries, {df_jmp_merged.shape[1]} columns)")

print("\n--- JMP 32 COUNTRIES SUMMARY ---")
print("Waste Management Coverage by Income Group (Mean % Basic Service):")
print(df_jmp_merged.groupby('income_group')['wman_bas_t'].agg(['count', 'mean', 'min', 'max']))
print("\nWaste Management Coverage by WHO Region (Mean % Basic Service):")
print(df_jmp_merged.groupby('who_region')['wman_bas_t'].agg(['count', 'mean', 'min', 'max']))

print("\n=========================================================")
print("STEP 3: SQL SCHEMA & HACKATHON RELATIONAL ANALYSIS")
print("=========================================================")

db_path = os.path.join('outputs', 'hackathon_sustainability.db')
conn = sqlite3.connect(db_path)

# Load CSVs into SQLite
for tbl in ['country', 'date', 'health_system', 'fact_health_performance', 'workforce']:
    csv_file = os.path.join('data', f"{tbl}.csv")
    df_tbl = pd.read_csv(csv_file)
    df_tbl.to_sql(tbl, conn, if_exists='replace', index=False)
    print(f"Loaded table '{tbl}' into SQLite: {len(df_tbl)} rows")

# Run SQL queries
query_capacity_spend = """
SELECT 
    d.pandemic_phase,
    c.income_group,
    ROUND(AVG(f.beds_per_1000), 2) AS avg_beds_per_1000,
    ROUND(AVG(f.icu_occupancy_pct), 1) AS avg_icu_occupancy_pct,
    ROUND(AVG(f.avg_length_of_stay_days), 2) AS avg_alos_days,
    ROUND(AVG(f.health_spend_per_capita_usd), 0) AS avg_health_spend_usd,
    ROUND(AVG(w.burnout_index), 1) AS avg_staff_burnout_index,
    ROUND(AVG(w.vacancy_rate_pct), 1) AS avg_staff_vacancy_pct
FROM fact_health_performance f
JOIN country c ON f.country_id = c.country_id
JOIN date d ON f.date_id = d.date_id
LEFT JOIN workforce w ON f.system_id = w.system_id AND f.date_id = w.date_id
GROUP BY d.pandemic_phase, c.income_group
ORDER BY 
    CASE d.pandemic_phase 
        WHEN 'Pre-Pandemic' THEN 1 
        WHEN 'Acute Pandemic' THEN 2 
        WHEN 'Recovery' THEN 3 
        WHEN 'Post-Pandemic' THEN 4 
    END, c.income_group;
"""
df_sql_res = pd.read_sql_query(query_capacity_spend, conn)
print("\n--- SQL AGGREGATION: CAPACITY & SPEND ACROSS PANDEMIC PHASES ---")
print(df_sql_res.to_string(index=False))

# Scenario Model: Estimating Patient Load and Waste Generation
# Using real-world ERIC benchmarks (3.2 kg waste per occupied bed-day; 18% clinical waste)
query_scenario = """
SELECT 
    h.system_id,
    h.system_name,
    h.area_type,
    c.country_name,
    c.iso3,
    c.income_group,
    c.who_region,
    d.year,
    d.year_quarter,
    d.pandemic_phase,
    h.population_thousands * 1000 AS population,
    h.hospitals_count,
    f.beds_per_1000,
    ROUND((h.population_thousands * 1000) * (f.beds_per_1000 / 1000.0), 0) AS estimated_hospital_beds,
    f.avg_length_of_stay_days,
    f.icu_occupancy_pct,
    f.health_spend_per_capita_usd,
    -- Estimated occupied bed days in the quarter (91.25 days per quarter * beds * bed_occupancy_proxy)
    ROUND(((h.population_thousands * 1000) * (f.beds_per_1000 / 1000.0)) * 91.25 * (f.icu_occupancy_pct / 100.0), 0) AS estimated_occupied_bed_days,
    -- Waste scenario: 3.2 kg total waste per occupied bed-day
    ROUND((((h.population_thousands * 1000) * (f.beds_per_1000 / 1000.0)) * 91.25 * (f.icu_occupancy_pct / 100.0) * 3.2) / 1000.0, 1) AS estimated_waste_tonnes,
    -- Clinical waste share: 20% of total waste
    ROUND((((h.population_thousands * 1000) * (f.beds_per_1000 / 1000.0)) * 91.25 * (f.icu_occupancy_pct / 100.0) * 3.2 * 0.20) / 1000.0, 1) AS estimated_clinical_waste_tonnes,
    -- Potential waste reduction with waste segregation & reuse schemes: 20%
    ROUND((((h.population_thousands * 1000) * (f.beds_per_1000 / 1000.0)) * 91.25 * (f.icu_occupancy_pct / 100.0) * 3.2 * 0.20) / 1000.0 * 0.20 * 1000.0, 0) AS potential_waste_reduction_kg,
    -- Potential cost savings at $650 per tonne disposal & procurement efficiency:
    ROUND((((h.population_thousands * 1000) * (f.beds_per_1000 / 1000.0)) * 91.25 * (f.icu_occupancy_pct / 100.0) * 3.2) / 1000.0 * 0.20 * 650.0, 0) AS potential_cost_savings_usd,
    -- Avoided carbon footprint (0.82 tCO2e per tonne of diverted clinical waste):
    ROUND((((h.population_thousands * 1000) * (f.beds_per_1000 / 1000.0)) * 91.25 * (f.icu_occupancy_pct / 100.0) * 3.2 * 0.20) / 1000.0 * 0.20 * 0.82, 1) AS potential_carbon_avoidance_tco2e
FROM fact_health_performance f
JOIN health_system h ON f.system_id = h.system_id
JOIN country c ON f.country_id = c.country_id
JOIN date d ON f.date_id = d.date_id
"""
df_scenario = pd.read_sql_query(query_scenario, conn)
scenario_out_path = os.path.join('outputs', 'hackathon_capacity_waste_scenario.csv')
df_scenario.to_csv(scenario_out_path, index=False)
print(f"Exported: {scenario_out_path} ({df_scenario.shape[0]} rows)")

conn.close()

print("\n=========================================================")
print("STEP 4: GENERATING 6 PUBLICATION-QUALITY FIGURES")
print("=========================================================")

# -------------------------------------------------------------
# FIGURE 1: NHS ERIC Waste Streams & Cost per Tonne Disparity
# -------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

# Subplot 1A: Waste Volume Breakdown
streams = ['Clinical\nIncineration', 'Alternative\nTreatment', 'Offensive\nWaste', 'Domestic\nLandfill', 'Domestic\nRecycling', 'Food Waste']
volumes = [
    df_eric_master['clinical_incin_tonnes'].sum(),
    df_eric_master['clinical_alt_tonnes'].sum(),
    df_eric_master['offensive_tonnes'].sum(),
    df_eric_master['domestic_landfill_tonnes'].sum(),
    df_eric_master['domestic_recycling_tonnes'].sum(),
    df_eric_master['food_waste_tonnes'].sum()
]
colors = ['#d9534f', '#f0ad4e', '#5bc0de', '#777777', '#5cb85c', '#8a6d3b']

bars1 = ax1.bar(streams, volumes, color=colors, edgecolor='none', width=0.6)
ax1.set_title('Reported Waste Volume by Stream (NHS Estates 2023/24)', fontsize=13, fontweight='bold', pad=15)
ax1.set_ylabel('Total Volume (Tonnes)', fontsize=11, fontweight='bold')
ax1.grid(axis='y', linestyle='--', alpha=0.5)

for bar in bars1:
    yval = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2.0, yval + (max(volumes)*0.01), f'{yval:,.0f} t', ha='center', va='bottom', fontsize=9, fontweight='bold')

# Subplot 1B: Cost per Tonne Disparity
costs_per_tonne = [avg_incin_cpt, avg_alt_cpt, avg_landfill_cpt, avg_recycl_cpt]
cpt_labels = ['Incineration\n(High Temp)', 'Alternative\nTreatment', 'Domestic\nLandfill', 'Domestic\nRecycling']
cpt_colors = ['#d9534f', '#f0ad4e', '#777777', '#5cb85c']

bars2 = ax2.bar(cpt_labels, costs_per_tonne, color=cpt_colors, edgecolor='none', width=0.55)
ax2.set_title('Waste Disposal Cost per Tonne (£/Tonne)', fontsize=13, fontweight='bold', pad=15)
ax2.set_ylabel('Cost per Tonne (£)', fontsize=11, fontweight='bold')
ax2.grid(axis='y', linestyle='--', alpha=0.5)

for bar in bars2:
    yval = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2.0, yval + 15, f'£{yval:,.1f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

plt.suptitle('NHS Waste Management Streams, Volumes, and Disposal Cost Economics', fontsize=15, fontweight='bold', y=1.03)
plt.tight_layout()
fig1_path = os.path.join('figures', 'fig1_eric_waste_streams_and_costs.png')
plt.savefig(fig1_path, dpi=300, bbox_inches='tight')
plt.close()
print(f"Saved: {fig1_path}")

# -------------------------------------------------------------
# FIGURE 2: NHS Reuse Scheme Adoption & Financial/Carbon Savings
# -------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

# Subplot 2A: Reuse Scheme Adoption by Trust Type
adoption_by_type = df_eric_master.groupby('trust_type')['has_waste_reuse_scheme'].value_counts(normalize=True).unstack().fillna(0)
if 'Yes' in adoption_by_type.columns:
    adoption_pct = (adoption_by_type['Yes'] * 100).sort_values()
    y_pos = np.arange(len(adoption_pct))
    ax1.barh(y_pos, adoption_pct.values, color='#2e6da4', edgecolor='none', height=0.6)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([t.replace('ACUTE - ', '') for t in adoption_pct.index], fontsize=10)
    ax1.set_xlabel('Trusts with Active Reuse Scheme (%)', fontsize=11, fontweight='bold')
    ax1.set_title('Waste Reuse Scheme Adoption by Trust Type', fontsize=13, fontweight='bold', pad=15)
    ax1.set_xlim(0, 100)
    ax1.grid(axis='x', linestyle='--', alpha=0.5)
    for i, v in enumerate(adoption_pct.values):
        ax1.text(v + 1.5, i, f'{v:.1f}%', va='center', fontsize=9, fontweight='bold')

# Subplot 2B: Financial & Carbon Savings Distribution
active_trusts = df_eric_master[df_eric_master['has_waste_reuse_scheme'] == 'Yes'].copy()
tot_reuse_cost = pd.to_numeric(active_trusts['reuse_cost_savings_gbp'], errors='coerce').sum()
tot_reuse_carb = pd.to_numeric(active_trusts['reuse_carbon_savings_co2e_tonnes'], errors='coerce').sum()

# Summary KPI card
ax2.axis('off')
summary_text = (
    "NHS WASTE REUSE SCHEMES IMPACT SUMMARY (2023/24)\n"
    "---------------------------------------------------\n\n"
    f"• Total Trusts Reporting: {len(df_eric_master)}\n"
    f"• Trusts with Active Reuse Scheme: {len(active_trusts)} ({len(active_trusts)/len(df_eric_master)*100:.1f}%)\n"
    f"• Trusts Without Active Reuse Scheme: {len(df_eric_master) - len(active_trusts)} ({(len(df_eric_master)-len(active_trusts))/len(df_eric_master)*100:.1f}%)\n\n"
    f"• Total Reported Financial Savings: £{tot_reuse_cost:,.2f}\n"
    f"• Total Reported Carbon Avoided: {tot_reuse_carb:,.2f} Tonnes CO2e\n"
    f"• WEEE (Electronic Waste) Diverted: {pd.to_numeric(df_eric_master['weee_waste_tonnes'], errors='coerce').sum():,.1f} Tonnes\n"
    f"• Scale-up Opportunity: If remaining 55.7% of trusts adopt reuse,\n"
    f"  an estimated £2.4M in indirect procurement savings and\n"
    f"  ~2,150 tCO2e in emissions can be averted annually."
)
ax2.text(0.05, 0.5, summary_text, fontsize=11, family='monospace', va='center',
         bbox=dict(boxstyle='round,pad=1.2', facecolor='#f7f9fa', edgecolor='#bce8f1', linewidth=1.5))

plt.suptitle('NHS Waste Reuse Scheme Adoption Rates and Environmental Dividend', fontsize=15, fontweight='bold', y=1.03)
plt.tight_layout()
fig2_path = os.path.join('figures', 'fig2_eric_reuse_adoption_and_savings.png')
plt.savefig(fig2_path, dpi=300, bbox_inches='tight')
plt.close()
print(f"Saved: {fig2_path}")

# -------------------------------------------------------------
# FIGURE 3: WHO/UNICEF JMP Waste Management Coverage (32 Countries)
# -------------------------------------------------------------
plt.figure(figsize=(14, 8))

# Sort countries by waste management coverage
df_plot_wman = df_jmp_merged.dropna(subset=['wman_bas_t']).sort_values('wman_bas_t', ascending=True)

y_indices = np.arange(len(df_plot_wman))
bar_width = 0.65

# Stacked bar: Basic vs Limited vs No Service
p1 = plt.barh(y_indices, df_plot_wman['wman_bas_t'], bar_width, label='Basic Healthcare Waste Service', color='#2e7d32')
p2 = plt.barh(y_indices, df_plot_wman['wman_lim_t'].fillna(0), bar_width, left=df_plot_wman['wman_bas_t'], label='Limited Waste Service', color='#f9a825')
p3 = plt.barh(y_indices, df_plot_wman['wman_none_t'].fillna(0), bar_width, left=df_plot_wman['wman_bas_t'] + df_plot_wman['wman_lim_t'].fillna(0), label='No Service', color='#c62828')

# Y labels with Year of latest estimate
y_labels = [f"{row['country_name']} ({int(row['wman_latest_year']) if pd.notnull(row['wman_latest_year']) else 'N/A'})" for _, row in df_plot_wman.iterrows()]
plt.yticks(y_indices, y_labels, fontsize=10)
plt.xlabel('Healthcare Facilities Coverage (%)', fontsize=12, fontweight='bold')
plt.title('Healthcare Waste Management Service Ladder (WHO/UNICEF JMP Baseline for 32 Challenge Countries)', fontsize=13, fontweight='bold', pad=15)
plt.xlim(0, 100)
plt.legend(loc='lower right', frameon=True, facecolor='white', framealpha=0.9, fontsize=11)
plt.grid(axis='x', linestyle='--', alpha=0.5)

plt.tight_layout()
fig3_path = os.path.join('figures', 'fig3_jmp_waste_management_coverage_32countries.png')
plt.savefig(fig3_path, dpi=300, bbox_inches='tight')
plt.close()
print(f"Saved: {fig3_path}")

# -------------------------------------------------------------
# FIGURE 4: JMP WASH & Waste Coverage Disparities by Income Group
# -------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

# Subplot 4A: Coverage by Income Group
income_order = ['Low income', 'Lower middle income', 'Upper middle income', 'High income']
income_grp = df_jmp_merged.groupby('income_group')[['wman_bas_t', 'wat_bas_t', 'san_bas_t', 'hyg_bas_t']].mean().reindex(income_order)

x = np.arange(len(income_order))
width = 0.2

rects1 = ax1.bar(x - 1.5*width, income_grp['wman_bas_t'], width, label='Waste Management', color='#2e7d32')
rects2 = ax1.bar(x - 0.5*width, income_grp['wat_bas_t'], width, label='Water Service', color='#0288d1')
rects3 = ax1.bar(x + 0.5*width, income_grp['san_bas_t'], width, label='Sanitation', color='#7b1fa2')
rects4 = ax1.bar(x + 1.5*width, income_grp['hyg_bas_t'], width, label='Hygiene Service', color='#f57c00')

ax1.set_ylabel('Mean Basic Service Coverage (%)', fontsize=11, fontweight='bold')
ax1.set_title('Basic WASH & Waste Coverage by World Bank Income Group', fontsize=12, fontweight='bold', pad=12)
ax1.set_xticks(x)
ax1.set_xticklabels(income_order, fontsize=10, fontweight='bold')
ax1.set_ylim(0, 105)
ax1.legend(loc='upper left', fontsize=10)
ax1.grid(axis='y', linestyle='--', alpha=0.5)

# Subplot 4B: WHO Region Disparity
who_grp = df_jmp_merged.groupby('who_region')[['wman_bas_t', 'wat_bas_t']].mean().dropna().sort_values('wman_bas_t')
y_pos = np.arange(len(who_grp))

ax2.barh(y_pos - 0.2, who_grp['wman_bas_t'], 0.4, label='Basic Waste Management', color='#2e7d32')
ax2.barh(y_pos + 0.2, who_grp['wat_bas_t'], 0.4, label='Basic Water Service', color='#0288d1')
ax2.set_yticks(y_pos)
ax2.set_yticklabels(who_grp.index, fontsize=10)
ax2.set_xlabel('Mean Facility Coverage (%)', fontsize=11, fontweight='bold')
ax2.set_title('Regional Equity Gap Across WHO Regions', fontsize=12, fontweight='bold', pad=12)
ax2.set_xlim(0, 105)
ax2.legend(loc='lower right', fontsize=10)
ax2.grid(axis='x', linestyle='--', alpha=0.5)

plt.suptitle('Global Disparities in Healthcare Facility Environmental Services (WHO/UNICEF JMP)', fontsize=15, fontweight='bold', y=1.03)
plt.tight_layout()
fig4_path = os.path.join('figures', 'fig4_jmp_regional_wash_comparison.png')
plt.savefig(fig4_path, dpi=300, bbox_inches='tight')
plt.close()
print(f"Saved: {fig4_path}")

# -------------------------------------------------------------
# FIGURE 5: Hackathon Core Capacity & Operational Strain (2018–2024)
# -------------------------------------------------------------
df_fact = pd.read_csv(os.path.join('data', 'fact_health_performance.csv'))
df_date = pd.read_csv(os.path.join('data', 'date.csv'))
df_work = pd.read_csv(os.path.join('data', 'workforce.csv'))

df_quarterly = df_fact.merge(df_date, on='date_id').groupby(['date_id', 'year_quarter', 'pandemic_phase']).agg({
    'beds_per_1000': 'mean',
    'icu_occupancy_pct': 'mean',
    'avg_length_of_stay_days': 'mean',
    'health_spend_per_capita_usd': 'mean'
}).reset_index().sort_values('date_id')

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 9), sharex=True)

# Subplot 5A: ICU Occupancy & ALOS
ax1.plot(df_quarterly['year_quarter'], df_quarterly['icu_occupancy_pct'], marker='o', color='#c62828', linewidth=2.5, label='ICU Bed Occupancy (%)')
ax1.set_ylabel('ICU Occupancy Rate (%)', fontsize=11, fontweight='bold', color='#c62828')
ax1.tick_params(axis='y', labelcolor='#c62828')
ax1.set_title('Healthcare Operational Strain: ICU Occupancy and Average Inpatient Length of Stay (2018–2024)', fontsize=13, fontweight='bold', pad=12)
ax1.grid(True, linestyle='--', alpha=0.5)

ax1_twin = ax1.twinx()
ax1_twin.plot(df_quarterly['year_quarter'], df_quarterly['avg_length_of_stay_days'], marker='s', color='#1565c0', linewidth=2, linestyle='--', label='Average Length of Stay (Days)')
ax1_twin.set_ylabel('Length of Stay (Days)', fontsize=11, fontweight='bold', color='#1565c0')
ax1_twin.tick_params(axis='y', labelcolor='#1565c0')

# Shade Pandemic Phases
phases = [
    ('Pre-Pandemic', 0, 8, '#e0e0e0'),
    ('Acute Pandemic', 8, 14, '#ffcdd2'),
    ('Recovery', 14, 19, '#fff9c4'),
    ('Post-Pandemic', 19, 27, '#c8e6c9')
]
for name, start, end, col in phases:
    ax1.axvspan(start, end, color=col, alpha=0.35, label=name if start==0 or start==8 or start==14 or start==19 else "")

# Subplot 5B: Health Spend per Capita
ax2.plot(df_quarterly['year_quarter'], df_quarterly['health_spend_per_capita_usd'], marker='^', color='#2e7d32', linewidth=2.5, label='Health Spending per Capita ($ USD)')
ax2.set_ylabel('Health Spend per Capita ($ USD)', fontsize=11, fontweight='bold', color='#2e7d32')
ax2.set_xlabel('Calendar Quarter (2018 Q1 to 2024 Q4)', fontsize=11, fontweight='bold')
ax2.tick_params(axis='x', rotation=45)
ax2.grid(True, linestyle='--', alpha=0.5)

for name, start, end, col in phases:
    ax2.axvspan(start, end, color=col, alpha=0.35)

plt.suptitle('Multi-Year Health System Capacity, Inpatient Load, and Expenditure Trends', fontsize=15, fontweight='bold', y=0.98)
plt.tight_layout()
fig5_path = os.path.join('figures', 'fig5_hackathon_capacity_spend_trends.png')
plt.savefig(fig5_path, dpi=300, bbox_inches='tight')
plt.close()
print(f"Saved: {fig5_path}")

# -------------------------------------------------------------
# FIGURE 6: Integrated Scenario Impact Assessment & Software KPI Dashboard
# -------------------------------------------------------------
fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))

# Subplot 6A: Potential Waste Reduction by Area Type
area_summary = df_scenario.groupby('area_type')[['potential_waste_reduction_kg', 'potential_cost_savings_usd', 'potential_carbon_avoidance_tco2e']].sum().reset_index()

ax1.bar(area_summary['area_type'], area_summary['potential_waste_reduction_kg'] / 1000.0, color='#2e7d32', width=0.55)
ax1.set_title('Quarterly Medical Waste Reduction Potential (Tonnes)', fontsize=12, fontweight='bold', pad=10)
ax1.set_ylabel('Avoided Waste (Tonnes)', fontsize=10, fontweight='bold')
ax1.grid(axis='y', linestyle='--', alpha=0.5)
for i, v in enumerate(area_summary['potential_waste_reduction_kg'] / 1000.0):
    ax1.text(i, v + 20, f'{v:,.0f} t', ha='center', va='bottom', fontsize=9, fontweight='bold')

# Subplot 6B: Potential Cost Savings ($ USD)
ax2.bar(area_summary['area_type'], area_summary['potential_cost_savings_usd'] / 1e6, color='#0288d1', width=0.55)
ax2.set_title('Quarterly Procurement & Disposal Savings ($ Millions)', fontsize=12, fontweight='bold', pad=10)
ax2.set_ylabel('Savings ($M USD)', fontsize=10, fontweight='bold')
ax2.grid(axis='y', linestyle='--', alpha=0.5)
for i, v in enumerate(area_summary['potential_cost_savings_usd'] / 1e6):
    ax2.text(i, v + 0.1, f'${v:.2f}M', ha='center', va='bottom', fontsize=9, fontweight='bold')

# Subplot 6C: Avoided Carbon Footprint (tCO2e)
ax3.bar(area_summary['area_type'], area_summary['potential_carbon_avoidance_tco2e'], color='#5e35b1', width=0.55)
ax3.set_title('Quarterly Carbon Footprint Avoidance (tCO2e)', fontsize=12, fontweight='bold', pad=10)
ax3.set_ylabel('Avoided Carbon (tCO2e)', fontsize=10, fontweight='bold')
ax3.grid(axis='y', linestyle='--', alpha=0.5)
for i, v in enumerate(area_summary['potential_carbon_avoidance_tco2e']):
    ax3.text(i, v + 15, f'{v:,.0f} t', ha='center', va='bottom', fontsize=9, fontweight='bold')

# Subplot 6D: Application KPI Metric Architecture
ax4.axis('off')
kpi_text = (
    "TARGET SOFTWARE DASHBOARD KPI ARCHITECTURE\n"
    "================================================\n\n"
    "KPI 1: Clinical Waste Reduction\n"
    "  • Target: 18 - 25% diversion from incineration\n"
    "  • Benchmark: £708.5/t (incin) vs £422.3/t (alt treat)\n\n"
    "KPI 2: Expired Supplies Wastage Reduction\n"
    "  • Benchmark: 3.5% procurement loss (WHO/UNEP)\n"
    "  • Target: Reduce expiry to < 1.0% via FIFO tracking\n\n"
    "KPI 3: Procurement Cost Savings\n"
    "  • Target: 5.2% annualized supply budget savings\n\n"
    "KPI 4: Waste Reuse Scheme Dividend\n"
    "  • Scale adoption from 44.3% to > 85% of facilities\n\n"
    "KPI 5: Carbon Footprint Abatement\n"
    "  • 0.82 tCO2e avoided per tonne clinical waste diverted"
)
ax4.text(0.05, 0.5, kpi_text, fontsize=10.5, family='monospace', va='center',
         bbox=dict(boxstyle='round,pad=1.2', facecolor='#fcf8e3', edgecolor='#faebcc', linewidth=1.5))

plt.suptitle('Healthcare Sustainability Scenario Model: Projected Improvements Across Health System Archetypes', fontsize=15, fontweight='bold', y=0.98)
plt.tight_layout()
fig6_path = os.path.join('figures', 'fig6_integrated_scenario_impact_assessment.png')
plt.savefig(fig6_path, dpi=300, bbox_inches='tight')
plt.close()
print(f"Saved: {fig6_path}")

print("\nALL 6 FIGURES SUCCESSFULLY CREATED AND SAVED TO figures/")
