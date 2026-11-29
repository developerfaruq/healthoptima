# Supplementary evidence publication review

The administrator authorized properly referenced supplementary research for the
competition application. That permission is scoped to the competition. Source
terms and analytical review determine which findings appear on the public page.

| Source                                       | Included                                                                                                                                                                                                                                     | Reuse and interpretation                                                                                                                                                                                                                                                                                                                                                                                                          |
| -------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| NHS England ERIC 2023/24                     | Three reviewed aggregate results for England. Incineration averaged £885.04 per reported tonne across 1,608 paired returns, alternative treatment £549.53 across 1,415, and 93 of 209 trusts with a binary response reported a reuse scheme. | NHS England's terms permit reuse under the Open Government Licence except for excluded content. The page credits NHS England and Avni's review. The archived release and publisher's amendment notes cover April 2023–March 2024. Cost ratios use paired positive tonnage and nonnegative costs. The streams have different reporting coverage and do not establish marginal tariffs, treatment eligibility or financial savings. |
| WHO/UNICEF JMP 2026 facility services report | Five publisher-issued global estimates for 2025 from Figure 2, with indicator-specific data availability from Table 1.                                                                                                                       | The report permits noncommercial reuse under CC BY-NC-SA 3.0 IGO. The page identifies this licence for the excerpt and credits the report. Coverage percentages use JMP's published population-weighted methodology with imputation for global estimates. The population share with data is separate from the estimated facility-service share. No portraits, graphics or logos from the report are reproduced.                   |

The public subset is maintained explicitly in
[SustainabilityEvidence.tsx](../../apps/web/src/features/SustainabilityEvidence.tsx).
The public page has no importer for private batches. Local NHS and JMP source
workbooks, country extracts, unpublished calculated subgroup results and all
unsupported savings or emissions estimates remain excluded. The absence of
separate workbook reuse terms limits the JMP release to the licensed report
extract. The evidence does not seed simulator values or modify official
capacity, workforce, chart or report calculations.

Primary sources

- [NHS England Digital terms, section 8](https://digital.nhs.uk/about-nhs-digital/terms-and-conditions) · [NHS ERIC release](https://digital.nhs.uk/data-and-information/publications/statistical/estates-returns-information-collection/summary-page-and-dataset-for-eric-2023-24) · [Published amendments summary](https://digital.nhs.uk/data-and-information/publications/statistical/estates-returns-information-collection/summary-page-and-dataset-for-eric-2023-24/dq-report-other-issues) · [Open Government Licence](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)
- [JMP 2026 report and methodology](https://washdata.org/reports/jmp-2026-wash-hcf) · [Report licence and data tables](https://data.unicef.org/wp-content/uploads/2026/08/jmp-2026-wash-hcf-launch-version.pdf) · [CC BY-NC-SA 3.0 IGO](https://creativecommons.org/licenses/by-nc-sa/3.0/igo/)
