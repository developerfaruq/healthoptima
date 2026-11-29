# Healthcare Sustainability Research & Analytical Engine
### Empirical Waste Economics, Global Healthcare Facility Infrastructure & Impact Modeling (UN SDG 12)

[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Database](https://img.shields.io/badge/Database-SQLite3-orange.svg)](https://www.sqlite.org/)
[![SDG 12](https://img.shields.io/badge/UN%20SDG-12%3A%20Responsible%20Consumption-green.svg)](https://sdgs.un.org/goals/goal12)
[![Data](https://img.shields.io/badge/Data-NHS%20ERIC%20%7C%20WHO%2FUNICEF%20JMP-brightgreen.svg)]()

---

## 1. Project Overview

Healthcare operations represent one of the most critical yet resource-intensive sectors globally, generating **4.4% to 5.2% of global greenhouse gas emissions** and substantial volumes of hazardous clinical waste, expired pharmaceuticals, and single-use packaging. 

This repository provides an end-to-end analytical pipeline and empirical research framework that bridges **empirical real-world sustainability benchmarks** with the **32 reference countries and 212 health system regions** of the official hackathon challenge dataset (2018–2024).

### Key Objectives:
* **Analyze NHS Estates Sustainability (ERIC 2023/24)**: Evaluate clinical waste streams, landfill vs recycling volumes, disposal economics (£/tonne using paired valid records), and circular waste reuse adoption across 209 NHS Trusts (2,871 facility returns).
* **Benchmark Global Environmental Infrastructure (WHO/UNICEF JMP 2026)**: Measure healthcare facility coverage of basic waste management, water, sanitation, and hygiene across reporting challenge reference countries, disclosing observation years and indicator missingness.
* **Analyze Hackathon Operational Capacity (2018–2024)**: Relational SQL modeling linking inpatient bed load, ICU occupancy, and clinical workforce burnout across pandemic phases to operational strain.
* **Impact Assessment & Software Integration (Section C)**: Deliver measurable Key Performance Indicators (KPIs) and scenario projections demonstrating how our digital resource management software can achieve waste diversion in tonnes, treatment tariff savings in £/$, and avoided carbon footprint in $tCO_2e$.

---

## 2. Repository Architecture

```text
Health_Sustainability_Research/
│
├── analyses/
│   └── analysis.ipynb          # Interactive Jupyter Notebook with complete analysis & inline outputs
│
├── data/                       # Raw input datasets & external workbooks
│   ├── country.csv             # 32 reference countries (ISO3, WHO regions, income groups, healthcare models)
│   ├── date.csv                # 28 calendar quarters (2018 Q1 to 2024 Q4, pandemic phases)
│   ├── health_system.csv       # 212 health system regions (settlement types, population, hospital counts)
│   ├── fact_health_performance.csv # Quarterly clinical performance (beds, ICU occupancy, ALOS, health spend)
│   ├── workforce.csv           # Annual workforce surveys (doctors, nurses, vacancies, burnout index)
│   ├── ERIC - 2023_24 - Trust data.csv  # NHS Trust-level sustainability & reuse questionnaire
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
├── outputs/                    # Cleaned, standardized tabular exports, SQLite DB & Zod Contract Batch
│   ├── eric_sustainability_cleaned.csv     # 209 NHS Trusts with waste tonnes, £/tonne, and reuse savings
│   ├── jmp_32countries_cleaned.csv         # 32 challenge countries with latest JMP environmental service levels
│   ├── hackathon_capacity_waste_scenario.csv # 5,936 health system quarterly scenario projections
│   ├── hackathon_sustainability.db        # SQLite relational database containing all 5 challenge tables
│   └── result_batch.json                  # Validated Zod batch conforming to shared analyst contract
│
├── process_all.py              # Single automated 1-click Python pipeline script
├── REPORT.md                   # Master research report with 6 findings formatted in standard 14-point template
├── requirements.txt            # Pinned Python dependencies
└── README.md                   # This project manual
```

---

## 3. How to Run

### 1-Click Automated Pipeline Execution
To execute the entire end-to-end data processing, calculate all metrics, generate SQLite relational tables, validate the Zod analyst contract, and reproduce all 6 publication charts from scratch, run the single pipeline script from the project root:

```bash
python process_all.py
```

* **What it does automatically:**
  1. Ingests all raw and external datasets using validated exact column mappings.
  2. Cleans NHS ERIC site-level waste, costs, energy, water, and trust reuse schemes using paired valid positive records.
  3. Filters and aggregates the WHO/UNICEF JMP global database for the 32 challenge countries, reporting estimate years and missingness.
  4. Builds the SQLite relational database [`outputs/hackathon_sustainability.db`](outputs/hackathon_sustainability.db) and runs multi-table SQL queries preserving data grains.
  5. Computes the integrated scenario impact model (potential clinical waste diversion, tariff savings, carbon avoidance) using an explicit user-supplied occupancy parameter (85.0%).
  6. Exports all cleaned datasets and the validated [`outputs/result_batch.json`](outputs/result_batch.json) into [`outputs/`](outputs/) and repository processed data paths.
  7. Renders and saves all 6 high-resolution charts (300 DPI) into [`figures/`](figures/).

> **Note for Interactive Exploration:** You can also open [`analyses/analysis.ipynb`](analyses/analysis.ipynb) directly in VS Code or Jupyter to view the analysis alongside rendered tables and figures.

---

## 4. Key Empirical Findings Summary

All findings are documented in full detail following the standard 14-point template in [`REPORT.md`](REPORT.md). Below is an executive overview:

| # | Finding Title | Data Source Used | Key Empirical Result | Strategic Implication | Supporting Chart |
|---|---|---|---|---|---|
| **1** | **Incineration Cost Premium** | NHS ERIC 2023/24 | High-temp incineration (£885.04/t) carries a **61.1% cost premium** over alternative treatment (£549.53/t) based on paired site returns. | Modeled 25% diversion of missegregated bedside clinical waste yields **~£3.2M (£3,263,471)** in projected annual tariff savings across reporting NHS trusts. | [Fig 1](figures/fig1_eric_waste_streams_and_costs.png) |
| **2** | **Circular Reuse Adoption Ceiling** | NHS ERIC 2023/24 | Only **44.5% of NHS Trusts** (93 of 209) operate active waste reuse schemes (1,715 $tCO_2e$ reported avoided). | Expanding reuse adoption toward an 85% target provides an illustrative potential of ~2,150 $tCO_2e$ and ~£2.4M in procurement avoidance. | [Fig 2](figures/fig2_eric_reuse_adoption_and_savings.png) |
| **3** | **Global Waste Infrastructure Deficit** | WHO/UNICEF JMP 2026 | Over **65% of healthcare facilities** in reporting low-income countries lack basic waste services (unweighted mean 34.1%). | Critical need for low-cost, offline-first digital waste segregation protocols in resource-limited clinics. | [Fig 3](figures/fig3_jmp_waste_management_coverage_32countries.png) |
| **4** | **Multi-Dimensional WASH Disparities** | WHO/UNICEF JMP 2026 | In reporting African reference countries ($n=4$), basic water coverage is **58.4%** and basic waste is **39.2%**. | Environmental health gaps co-occur across resource-limited settings; multi-metric utility tracking is required. | [Fig 4](figures/fig4_jmp_regional_wash_comparison.png) |
| **5** | **Macro Operational & Staff Strain** | Challenge Star Schema | In high-income systems, ICU occupancy surged to **82.5%** during Acute Pandemic; staff burnout peaked at **71.0 points**. | Operational overload coincided with acute pandemic surges; automated inventory auditing helps alleviate administrative strain. | [Fig 5](figures/fig5_hackathon_capacity_spend_trends.png) |
| **6** | **Integrated Scenario Impact Model** | Integrated Model | Potential quarterly diversion of **143,351 tonnes of clinical waste**, **£48.1M ($61.6M USD) in disposal tariff savings**, and **117,548 $tCO_2e$ avoided**. | Proves the dual commercial and environmental dividend for health system procurement software under an 85% occupancy baseline. | [Fig 6](figures/fig6_integrated_scenario_impact_assessment.png) |

---

## 5. Proposed Application KPI Dashboard (Section C)

Our application is designed to ingest facility-level operational telemetry and surface five core actionable indicators:

```mermaid
flowchart LR
    A["Hospital Bed-Days & Inpatient Load"] --> B["Digital Resource Tracking Software"]
    B --> C1["KPI 1: Clinical Waste Diversion (Tonnes)"]
    B --> C2["KPI 2: Disposal Tariff Savings (£ / $)"]
    B --> C3["KPI 3: Expiry Reduction Rate (%)"]
    B --> C4["KPI 4: Asset Reuse Adoption (%)"]
    B --> C5["KPI 5: Carbon Emissions Abated (tCO2e)"]
```

1. **Medical Waste Diverted (Tonnes / kg)**: Live mass of missegregated clinical waste diverted from high-temperature incineration through point-of-use segregation guidance. (*Target: 20% diversion*).
2. **Disposal Tariff Cost Savings (£ GBP / $ USD)**: Financial return calculated strictly from the tariff differential: $\Delta \text{Tariff} = \pounds 885.04/t - \pounds 549.53/t = \pounds 335.51/\text{tonne}$.
3. **Reduction in Expired Medical Supplies (%)**: Reduction in expired pharmaceutical and consumable write-offs achieved via First-Expired, First-Out (FEFO) automated alerts. (*Target: write-offs reduced to < 1.0%*).
4. **Circular Asset Reuse Adoption Rate (%)**: Proportion of hospital wards actively cataloging and re-homing durable clinical equipment. (*Target: > 85% adoption*).
5. **Carbon Footprint Abatement ($tCO_2e$)**: Greenhouse gas mitigation calculated at 0.82 $tCO_2e$ per tonne of diverted clinical waste.

> **Statutory Compliance Warning**: Wastes requiring high-temperature incineration by law (such as cytotoxic/cytostatic medicines, anatomical waste, and Category A infectious agents) MUST NEVER BE DIVERTED.

---

## 6. Data Integrity & Architectural Boundaries

In strict compliance with competition integrity rules:
* **Real-World Empirical Datasets** (`NHS ERIC` and `WHO/UNICEF JMP`) report historical provider returns and survey estimates from published health authorities.
* **Secondary Research Benchmarks** come from peer-reviewed literature and official reports by WHO, World Bank, UNEP, and NHS Net Zero.
* **Challenge Performance Data** is a synthetic macro simulation (2018–2024) centred on published country averages.
* **Impact Assessment Estimates** are explicitly labeled as hypothetical scenario models combining empirical per-bed coefficients with user-supplied general occupancy assumptions (85.0%). No synthetic measurements have been invented.

---

## 7. Deliverable Index & Clickable File Links

* **Validated Analyst Contract Batch**: [`outputs/result_batch.json`](outputs/result_batch.json)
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
  * [Figure 2: Waste Reuse Scheme Adoption & Reconciled Dividend](figures/fig2_eric_reuse_adoption_and_savings.png)
  * [Figure 3: JMP Healthcare Waste Service Ladder (Reporting Countries)](figures/fig3_jmp_waste_management_coverage_32countries.png)
  * [Figure 4: Regional WASH & Environmental Health Disparities](figures/fig4_jmp_regional_wash_comparison.png)
  * [Figure 5: Macro Operational Strain & Post-Pandemic Burnout](figures/fig5_hackathon_capacity_spend_trends.png)
  * [Figure 6: Scenario Impact Model & Application KPI Architecture](figures/fig6_integrated_scenario_impact_assessment.png)

---
*Authored for the Health & Sustainability Challenge — November 2026.*
