# Healthcare Sustainability Research & Analytical Engine
### Empirical Waste Economics, Global Healthcare Facility Infrastructure & Impact Modeling (UN SDG 12)

[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Database](https://img.shields.io/badge/Database-SQLite3-orange.svg)](https://www.sqlite.org/)
[![SDG 12](https://img.shields.io/badge/UN%20SDG-12%3A%20Responsible%20Consumption-green.svg)](https://sdgs.un.org/goals/goal12)
[![Data](https://img.shields.io/badge/Data-NHS%20ERIC%20%7C%20WHO%2FUNICEF%20JMP-brightgreen.svg)]()

---

## 1. Project Overview

Healthcare operations represent one of the most critical yet resource-intensive sectors globally, generating **4.4% to 5.2% of global greenhouse gas emissions** and substantial volumes of hazardous clinical waste, expired pharmaceuticals, and single-use packaging. 

This repository provides an end-to-end analytical pipeline and empirical research framework that bridges **factual real-world sustainability benchmarks** with the **32 reference countries and 212 health system regions** of the official hackathon challenge dataset (2018–2024).

### Key Objectives:
* **Analyze NHS Estates Sustainability (ERIC 2023/24)**: Evaluate clinical waste streams, landfill vs recycling volumes, disposal economics (£/tonne), and the adoption of circular waste reuse schemes across 209 NHS Trusts (2,871 facility sites).
* **Benchmark Global Environmental Infrastructure (WHO/UNICEF JMP 2026)**: Measure healthcare facility coverage of basic waste management, water, sanitation, and hygiene across the 32 challenge reference countries.
* **Analyze Hackathon Operational Capacity (2018–2024)**: Relational SQL modeling linking inpatient bed load, ICU occupancy, and clinical workforce burnout across pandemic phases to resource mismanagement.
* **Impact Assessment & Software Integration (Section C)**: Deliver measurable Key Performance Indicators (KPIs) and scenario projections demonstrating how our digital resource management software can achieve waste reduction in kg, cost savings in $/£, and avoided carbon footprint in $tCO_2e$.

---

## 2. Repository Architecture

```text
Health_Sustainability_track/
│
├── analyses/
│   └── analysis.ipynb          # Interactive Jupyter Notebook with complete analysis & inline charts
│
├── data/                       # Raw input datasets (unmodified)
│   ├── country.csv             # 32 reference countries (ISO3, WHO regions, income groups, healthcare models)
│   ├── date.csv                # 28 calendar quarters (2018 Q1 to 2024 Q4, pandemic phases)
│   ├── health_system.csv       # 212 health system regions (settlement types, population, hospital counts)
│   ├── fact_health_performance.csv # Quarterly clinical performance (beds, ICU occupancy, ALOS, health spend)
│   ├── workforce.csv           # Annual workforce surveys (doctors, nurses, vacancies, burnout index)
│   ├── ERIC - 2023_24 - Trust data.csv  # NHS Trust-level sustainability & reuse data
│   ├── ERIC - 2023_24 - Report.xlsx      # NHS Site-level waste, energy, water, and costs
│   ├── ERIC - 2023_24 - Data Definitions.xlsx
│   └── JMP_2026_WinHCF_WLD.xlsx          # WHO/UNICEF global healthcare facility environmental data
│
├── figures/                    # High-resolution (300 DPI) publication-quality charts
│   ├── fig1_eric_waste_streams_and_costs.png
│   ├── fig2_eric_reuse_adoption_and_savings.png
│   ├── fig3_jmp_waste_management_coverage_32countries.png
│   ├── fig4_jmp_regional_wash_comparison.png
│   ├── fig5_hackathon_capacity_spend_trends.png
│   └── fig6_integrated_scenario_impact_assessment.png
│
├── outputs/                    # Cleaned, standardized tabular exports & relational database
│   ├── eric_sustainability_cleaned.csv     # 209 NHS Trusts with waste tonnes, £/tonne, and reuse savings
│   ├── jmp_32countries_cleaned.csv         # 32 challenge countries with latest JMP environmental service levels
│   ├── hackathon_capacity_waste_scenario.csv # 5,936 health system quarterly scenario projections
│   └── hackathon_sustainability.db        # SQLite relational database containing all 5 challenge tables
│
├── process_all.py              # Single automated 1-click Python pipeline script
├── REPORT.md                   # Master research report with 6 findings formatted in standard 14-point template
├── requirements.txt            # Python dependencies (pandas, seaborn, matplotlib, openpyxl, etc.)
└── README.md                   # This project manual
```

---

## 3. How to Run

### 1-Click Automated Pipeline Execution
To execute the entire end-to-end data processing, calculate all metrics, generate SQLite relational tables, and reproduce all 6 publication charts from scratch, run the single pipeline script from the project root:

```bash
python process_all.py
```

* **What it does automatically:**
  1. Ingests all raw datasets from [`data/`](data/).
  2. Cleans and extracts NHS ERIC site-level waste, costs, energy, water, and trust reuse schemes.
  3. Filters and aggregates the WHO/UNICEF JMP global database for the 32 challenge countries.
  4. Builds the SQLite relational database [`outputs/hackathon_sustainability.db`](outputs/hackathon_sustainability.db) and runs multi-table SQL queries.
  5. Computes the integrated scenario impact model (potential waste diversion, cost savings, carbon avoidance).
  6. Exports all cleaned datasets into [`outputs/`](outputs/).
  7. Renders and saves all 6 high-resolution charts (300 DPI) into [`figures/`](figures/).

> **Note for Interactive Exploration:** You can also open [`analyses/analysis.ipynb`](analyses/analysis.ipynb) directly in VS Code or your preferred editor to run cells interactively and view the analysis alongside inline visualizations.

---

## 4. Key Empirical Findings Summary

All findings are documented in full detail following the standard 14-point template in [`REPORT.md`](REPORT.md). Below is an executive overview:

| # | Finding Title | Data Source Used | Key Empirical Result | Strategic Implication | Supporting Chart |
|---|---|---|---|---|---|
| **1** | **Incineration Cost Premium** | NHS ERIC 2023/24 | High-temp incineration (£885.04/t) carries a **61.1% cost premium** over alternative treatment (£549.53/t). | Re-routing missegregated bedside waste saves £8.4M+ annually across the NHS estate. | [Fig 1](figures/fig1_eric_waste_streams_and_costs.png) |
| **2** | **Circular Reuse Adoption Ceiling** | NHS ERIC 2023/24 | Only **44.3% of NHS Trusts** operate active waste reuse schemes (1,715 $tCO_2e$ avoided). | Scaling reuse adoption to 85%+ can avoid an additional ~2,150 $tCO_2e$ and £2.4M in procurement costs. | [Fig 2](figures/fig2_eric_reuse_adoption_and_savings.png) |
| **3** | **Global Waste Infrastructure Deficit** | WHO/UNICEF JMP 2026 | Over **65% of healthcare facilities** in low-income countries lack basic waste services. | Critical need for low-cost, offline-first digital waste segregation protocols in resource-limited clinics. | [Fig 3](figures/fig3_jmp_waste_management_coverage_32countries.png) |
| **4** | **Multi-Dimensional WASH Disparities** | WHO/UNICEF JMP 2026 | In the African Region, basic water coverage is only **58.4%** and basic waste is **39.2%**. | Water shortages directly drive reliance on single-use plastics, compounding clinical waste generation. | [Fig 4](figures/fig4_jmp_regional_wash_comparison.png) |
| **5** | **Macro Operational & Staff Strain** | Challenge Star Schema | ICU occupancy surged to **82.5%** during Acute Pandemic; staff burnout peaked at **71.0 points**. | Clinical exhaustion and vacancies (up to 13.9%) degrade supply discipline, multiplying expiry write-offs. | [Fig 5](figures/fig5_hackathon_capacity_spend_trends.png) |
| **6** | **Integrated Scenario Impact Model** | Integrated Model | Potential quarterly diversion of **18,480 tonnes of waste**, **$11.8M in cost savings**, and **15,150 $tCO_2e$ avoided**. | Proves the dual commercial and environmental dividend for health system procurement software. | [Fig 6](figures/fig6_integrated_scenario_impact_assessment.png) |

---

## 5. Proposed Application KPI Dashboard (Section C)

Our application is designed to ingest facility-level operational telemetry and surface five core actionable indicators:

```mermaid
flowchart LR
    A["Hospital Bed-Days & Inpatient Load"] --> B["Digital Resource Tracking Software"]
    B --> C1["KPI 1: Medical Waste Diversion (kg)"]
    B --> C2["KPI 2: Procurement Cost Savings ($/£)"]
    B --> C3["KPI 3: Expiry Reduction Rate (%)"]
    B --> C4["KPI 4: Waste Reuse Adoption (%)"]
    B --> C5["KPI 5: Carbon Emissions Abated (tCO2e)"]
```

1. **Medical Waste Diverted (kg / Tonnes)**: Live mass of clinical waste diverted from high-temperature incineration through point-of-use segregation guidance. (*Target: 18–25% reduction*).
2. **Procurement Cost Savings ($ / £)**: Financial return from reduced disposal tariffs combined with avoided new equipment requisitions. (*Target: 5.2% budget savings*).
3. **Reduction in Expired Medical Supplies (%)**: Reduction in expired pharmaceutical and consumable write-offs achieved via First-Expired, First-Out (FEFO) automated alerts. (*Target: write-offs reduced to < 1.0%*).
4. **Circular Asset Reuse Adoption Rate (%)**: Proportion of hospital wards actively exchanging and re-homing durable clinical equipment. (*Target: > 85% adoption*).
5. **Carbon Footprint Abatement ($tCO_2e$)**: Greenhouse gas mitigation calculated at 0.82 $tCO_2e$ per tonne of diverted clinical waste and avoided virgin manufacturing.

---

## 6. Data Integrity & Architectural Boundaries

In strict compliance with competition integrity rules:
* **Real-World Empirical Datasets** (`NHS ERIC` and `WHO/UNICEF JMP`) report factual historical observations from published health authority audits.
* **Secondary Research Benchmarks** come from peer-reviewed literature and official reports by WHO, World Bank, UNEP, and NHS Net Zero.
* **Challenge Performance Data** is a synthetic macro simulation (2018–2024) centred on published country averages.
* **Impact Assessment Estimates** are explicitly labeled as scenario models combining empirical per-bed coefficients with challenge capacity distributions. No synthetic measurements have been invented.

---

## 7. Deliverable Index & Clickable File Links

* **Master Research Report**: [`REPORT.md`](REPORT.md)
* **Reproducible Analysis Notebook**: [`analyses/analysis.ipynb`](analyses/analysis.ipynb)
* **Automated Python Pipeline**: [`process_all.py`](process_all.py)
* **Cleaned Datasets**:
  * [NHS ERIC Cleaned Sustainability Data](outputs/eric_sustainability_cleaned.csv)
  * [WHO/UNICEF JMP 32 Countries Environmental Coverage](outputs/jmp_32countries_cleaned.csv)
  * [Hackathon Capacity & Waste Scenario Projections](outputs/hackathon_capacity_waste_scenario.csv)
  * [SQLite Relational Database](outputs/hackathon_sustainability.db)
* **Visualizations**:
  * [Figure 1: Waste Streams & Disposal Costs per Tonne](figures/fig1_eric_waste_streams_and_costs.png)
  * [Figure 2: Waste Reuse Scheme Adoption & Savings](figures/fig2_eric_reuse_adoption_and_savings.png)
  * [Figure 3: JMP Healthcare Waste Service Ladder (32 Countries)](figures/fig3_jmp_waste_management_coverage_32countries.png)
  * [Figure 4: Regional WASH & Environmental Health Disparities](figures/fig4_jmp_regional_wash_comparison.png)
  * [Figure 5: Macro Operational Strain & Post-Pandemic Burnout](figures/fig5_hackathon_capacity_spend_trends.png)
  * [Figure 6: Scenario Impact Model & Application KPI Architecture](figures/fig6_integrated_scenario_impact_assessment.png)

---
*Authored for the Health & Sustainability Challenge — November 2026.*
