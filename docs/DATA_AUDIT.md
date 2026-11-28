# Dataset quality audit

Source category — synthetic official challenge data. Country attributes provide reference context. Run `.venv/bin/python analysis/scripts/audit.py` from the repository. The audit reads inputs without rewriting them.

| File stem | Rows | Primary key | Natural or panel key | Missing cells | Duplicate rows | Duplicate PK | Duplicate grain |
|---|---:|---|---|---:|---:|---:|---:|
| country | 32 | country_id | iso3 | 0 | 0 | 0 | 0 |
| date | 28 | date_id | year_quarter | 0 | 0 | 0 | 0 |
| health_system | 212 | system_id | system_code | 0 | 0 | 0 | 0 |
| fact_health_performance | 5936 | perf_id | system_id, date_id | 0 | 0 | 0 | 0 |
| workforce | 1484 | workforce_id | system_id, survey_year | 0 | 0 | 0 | 0 |

## Verified field types and input fingerprints

- **country**. integer — country_id. text — iso3, country_name, who_region, income_group, healthcare_model. boolean — is_oecd_member, is_eu_member. decimal — population_millions.
  SHA-256 `b8d0a64643400aa30d0538449f68bdeae9a8b40ad5b582d488afff21cf6539d8`
- **date**. integer — date_id, year, quarter. date — quarter_start_date, quarter_end_date. text — year_quarter, uk_fiscal_year, pandemic_phase. boolean — is_acute_pandemic.
  SHA-256 `d96c5d6a5518e914524ebf38224da8b103be3e5b897731707117d7696cc0c03e`
- **health_system**. integer — system_id, country_id, population_thousands, hospitals_count. text — system_code, system_name, area_type.
  SHA-256 `32053d23b0f5b6accbcc7392625f5056d1a76295d2bf2b78f271c5196e97fffa`
- **fact_health_performance**. integer — perf_id, system_id, country_id, date_id. decimal — beds_per_1000, icu_occupancy_pct, ed_4hr_pct, elective_wait_weeks, excess_mortality_per_100k, mortality_per_1000, readmission_30d_pct, avg_length_of_stay_days, cardiovascular_prevalence_pct, diabetes_prevalence_pct, cancer_incidence_per_100k, respiratory_illness_pct, health_spend_per_capita_usd.
  SHA-256 `817086491231664e70d518a7fc14448d24d48ba2db3cd3e0afc5f66be5c9399c`
- **workforce**. integer — workforce_id, system_id, country_id, date_id, survey_year. decimal — doctors_per_1000, nurses_per_1000, vacancy_rate_pct, burnout_index, international_recruit_pct.
  SHA-256 `6fed8883645e343959c2d0bd24464ab4699400f566eaa264577f3666e32c8308`

All seven foreign keys resolve. Both fact country paths agree for every record. Every region has all 28 quarters and seven annual Q4 surveys. Calendar boundaries, phase labels and acute flags agree with the brief. All percentage fields and burnout are within 0–100. Signed excess mortality values are retained.

## Independent reference checks
Each row is an unweighted mean of region-quarter records. Cells show calculated value (reference), before display rounding. Wait is a mean of regional medians.

| Phase | Records | Wait, weeks | ED within 4 hours, % | ICU occupancy, % |
|---|---:|---:|---:|---:|
| Pre-Pandemic | 1908 | 9.15330 (9.15) | 81.09256 (81.09) | 72.30907 (72.31) |
| Acute Pandemic | 1272 | 15.16101 (15.16) | 77.42555 (77.43) | 81.81486 (81.81) |
| Recovery | 1060 | 15.03160 (15.03) | 65.09472 (65.09) | 76.27877 (76.28) |
| Post-Pandemic | 1696 | 12.23962 (12.24) | 70.27630 (70.28) | 72.15212 (72.15) |

| Check | Period / sample | Calculated | Reference |
|---|---|---:|---:|
| Lowest ED, % | 2022 Q3 (212 regions) | 64.64198 | 64.64 |
| Highest ICU, % | 2021 Q1 (212 regions) | 84.35849 | 84.36 |
| Peak burnout, index points | 2022 (212 regions) | 72.26038 | 72.26 |
| Vacancy and burnout, Pearson r | 1484 region-years | 0.579804 | 0.580 |

All 16 reference checks agree within half a unit of the supplied display precision. Pearson r uses paired survey records. Repeated regions limit inference. No significance tests performed.
