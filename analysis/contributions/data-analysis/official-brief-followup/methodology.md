# Follow-up methodology

All results use the official HealthOptima **synthetic** challenge dataset. No
additional simulated records were generated. Calculations retain full floating
point precision; the report and charts round only their displayed values.

| Brief question | Aggregation and weighting | Period | Key limitation |
| --- | --- | --- | --- |
| Respiratory recovery | Arithmetic health-system-quarter mean. Return is the first later quarter at or below the pre-pandemic mean after a quarter above it. | 2018 Q1–2024 Q4 | Recorded prevalence can reflect access and recording. |
| ICU comparison | Mean per country within each phase; acute minus pre-pandemic; then equal-country summary. | Pre-pandemic through acute phase | ICU-bed denominators are unavailable. |
| Elective waits | Mean per country-year; 2021 minus 2019; equal-country summary. Similarity = within one week of that summary. | 2019 and 2021 | Regional medians are not patient-level averages. |
| Five-country recovery | Quarter mean for each named country from 2022; 2024 mean minus its own 2019 mean. | 2019–2024 | Waits are not case-mix adjusted. |
| UK versus EU | One annual mean per country, then equal-country EU peer mean; UK minus EU. | 2018–2024 | USD per person is not price or exchange-rate adjusted. |
| Vacancy and burnout | Pearson correlation across paired annual health-system surveys. | 2018–2024 | Repeated records and confounding prevent causal interpretation. |
| Workforce peers | One annual country measure, then equal-country peer mean; UK minus peer. High-income burnout excludes UK. | Vacancies 2018–2024; burnout 2022–2024 | Vacancy and burnout definitions are synthetic scenario measures. |
| Disease trends | One annual country measure, then equal-country WHO-region or income-group mean. | 2018–2024 | Recorded disease measures are affected by age composition, detection and access. |

The official data contain quarterly performance records and annual Q4 workforce
surveys. They are never joined at raw-record level: performance and workforce
are separately aggregated to country-year before a peer comparison.

The ED trough is the minimum of 28 unweighted quarterly system means; annual burnout peak is the maximum of seven unweighted annual Q4 survey means. UK waits are compared year by year with the UK's own 2019 mean. Burnout changes compare 2024 against 2022 for the UK and an equal-country average of the 18 high-income peers; the mean level gap for 2022–2024 is a separate statistic. The diabetes field is age-adjusted comparative prevalence among adults aged 20–79, unlike the crude cardiovascular and cancer measures. Comparison counts describe the unit actually compared, not all source records. The added tables regenerate locally; the existing five charts are unchanged pending a complete pipeline rerun.
