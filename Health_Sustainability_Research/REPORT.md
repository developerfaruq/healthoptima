# Comprehensive Healthcare Sustainability Research & Analytical Report
**Track:** Healthcare Sustainability, Resource Management & Environmental Impact  
**Alignment:** UN Sustainable Development Goal 12 (Responsible Consumption & Production)  
**Date:** November 2026  
**Analytical Tools:** Python (`pandas`, `seaborn`, `matplotlib`, `numpy`), SQL (`sqlite3`), Zod Contract Validation

---

## Executive Summary

Healthcare operations represent a critical yet resource-intensive sector globally, accounting for approximately **4.4% to 5.2% of global greenhouse gas emissions** and generating millions of tonnes of hazardous clinical waste, expired pharmaceuticals, and single-use packaging annually. This report delivers a defensible, reproducible analytical investigation bridging **empirical real-world sustainability data** (NHS Estates Return Information Collection 2023/24 and WHO/UNICEF Joint Monitoring Programme 2026) with the **32 reference countries and 212 health systems** of the official challenge dataset (2018–2024).

Our investigation is structured into four core pillars:
1. **Secondary Research Synthesis**: Peer-reviewed and official agency literature from WHO, UNEP, World Bank, and national health authorities on clinical waste generation, supply chain shortages, pharmaceutical expiration, and sustainable procurement.
2. **NHS Estates Waste & Resource Economics (Task A)**: Deep-dive analysis across 2,871 facility returns (209 NHS Trusts), demonstrating an empirical **61.1% disposal cost premium** for high-temperature clinical incineration (£885.04/tonne) over alternative treatments (£549.53/tonne). Re-routing 25% of missegregated bedside waste to alternative decontamination yields **~£3.2M (£3,263,471) in projected annual recurring tariff savings (hypothetical 25% bedside diversion scenario)** across the NHS estate. Meanwhile, only **44.5% of NHS Trusts** operate active waste reuse schemes (1,715 $tCO_2e$ reported avoided).
3. **Global Healthcare Facility Environmental Baseline (Task B)**: WHO/UNICEF JMP evaluation across the 32 challenge reference countries, reporting available country counts, observation years, and indicator missingness (62.5% of challenge countries lack published national waste estimates). Across reporting low-income countries ($n=3$), basic waste management coverage averages only **34.1%**.
4. **Impact Assessment & Scenario Modeling (Task C)**: Quantifiable indicators and dashboard architecture for software integration. Using an explicit user-supplied general inpatient occupancy assumption (85.0%, independent of critical care ICU census), consistent eligible quantities, and statutory non-diversion boundaries, the model projects a quarterly eligible diversion of **143,351 tonnes of clinical waste**, generating **£48.1M ($61.6M USD) in direct disposal tariff savings** and **117,548 tonnes of $CO_2e$ abatement** across the modeled health systems.

All analytical code is fully reproducible in [`analyses/analysis.ipynb`](analyses/analysis.ipynb) and [`process_all.py`](process_all.py). Cleaned datasets and the analyst contract [`outputs/result_batch.json`](outputs/result_batch.json) are published in [`outputs/`](outputs/) and high-resolution figures are archived in [`figures/`](figures/).

---

## Part 1: Healthcare Sustainability Secondary Research Matrix

To substantiate our findings and contextualize the empirical datasets, we synthesized published research and official guidelines from premier international health and environmental organizations across the designated thematic areas.

| # | Thematic Area | Organization | Publication / Dataset Title | Direct Source Link | Year | Geographical Coverage | Relevant Indicators | Key Statistics & Findings | How Information Supports Project |
|---|---|---|---|---|---|---|---|---|---|
| **1** | Medical Waste Generation | World Health Organization (WHO) | *Global Analysis of Health Care Waste in the Context of COVID-19* | [WHO Health Care Waste](https://www.who.int/publications/i/item/9789240039612) | 2022 | Global (194 countries) | Tonnes of waste per bed-day; % hazardous waste; PPE procurement volumes | • ~85% of healthcare waste is non-hazardous general waste; only ~15% is hazardous infectious/chemical waste.<br>• In average hospitals, waste generation ranges from **0.5 kg to 4.0 kg per bed-day** depending on income tier.<br>• Misclassification leads to general waste entering expensive, carbon-intensive clinical streams. | Provides the core per-bed waste intensity coefficients (3.2 kg/bed-day, 20% clinical share) used in our scenario models. |
| **2** | Medical Supply Shortages | World Bank | *Strengthening Health System Supply Chains: Lessons from Global Disruptions* | [World Bank Health Supply Chains](https://www.worldbank.org/en/topic/health/publication/strengthening-health-supply-chains) | 2023 | Global / Developing Economies | Stockout frequency (%); buffer stock holding cost; order lead times | • Fragmented procurement causes **20–35% excess inventory holding costs** alongside recurrent clinical stockouts.<br>• Emergency last-minute airfreight and spot-buying increase procurement carbon footprints by up to 400%. | Validates the business case for our application's unified inventory balancing and inter-facility stock transfers. |
| **3** | Expired & Unused Medical Supplies | United Nations Environment Programme (UNEP) / WHO | *Safe Management of Wastes from Health-Care Activities (Blue Book)* | [UNEP Healthcare Waste Guide](https://www.unep.org/resources/publication/safe-management-wastes-health-care-activities) | 2021 | Global | Expired pharmaceuticals (tonnes/year); chemical contamination; landfill disposal | • **3% to 7% of hospital pharmaceutical inventories** expire before dispensation due to poor demand forecasting and batch tracking.<br>• Unused pharmaceuticals flushed into wastewater create severe antimicrobial resistance (AMR) and aquatic toxicity. | Establishes the baseline benchmark for our software's FEFO (First-Expired, First-Out) stock tracking module. |
| **4** | Inefficient Healthcare Procurement | OECD / European Commission | *Tackling Wasteful Spending on Health: Procurement and Supply Inefficiencies* | [OECD Health Procurement](https://www.oecd.org/health/tackling-wasteful-spending-on-health-9789264266414-en.htm) | 2021 | OECD & European Nations | Price variance across health authorities (%); administrative transaction cost; emergency spot buying rate | • Uncoordinated purchasing creates **15% to 40% price variances** across neighboring hospitals for identical surgical and pharmaceutical consumables.<br>• Decentralized paper purchase orders add up to £45 in administrative overhead per requisition. | Informs the centralized procurement catalog and bulk demand aggregation features in the software. |
| **5** | Healthcare Resource Consumption | Lancet Countdown on Health and Climate Change | *The 2023 Report of the Lancet Countdown: The Imperative for a Health-Centred Response* | [Lancet Countdown 2023](https://www.thelancet.com/journals/lancet/article/PIIS0140-6736(23)01859-7/fulltext) | 2023 | Global | Healthcare sector GHG emissions (% of national total); energy/water intensity | • Global healthcare sector emissions exceed 2 gigatonnes of CO2e annually (~4.6% to 5.2% of global net emissions).<br>• Inpatient facilities consume **2.5 to 3.0 times more energy and water** per square metre than commercial office buildings. | Supports facility-level energy (kWh) and water ($m^3$) benchmarking conducted in the ERIC analysis. |
| **6** | Environmental Impacts of Healthcare Operations | NHS England / Greener NHS | *Delivering a 'Net Zero' National Health Service* | [NHS Net Zero Strategy](https://www.england.nhs.uk/greenernhs/a-net-zero-nhs/) | 2020 (Updated 2023) | United Kingdom | Supply chain scope 3 emissions (MtCO2e); reuse adoption; single-use plastics | • Supply chain emissions (medicines, medical devices, packaging) represent **62% of the NHS total carbon footprint**.<br>• Clinical single-use items account for over 130,000 tonnes of plastic waste annually in the UK alone. | Benchmarks Scope 3 carbon accounting parameters (0.82 tCO2e/t diverted) and reuse scheme dividends. |
| **7** | Sustainable Healthcare Resource Management | Clean Health Care (Health Care Without Harm - HCWH) | *Global Road Map for Health Care Decarbonization* | [HCWH Global Road Map](https://healthcarewithoutharm.org/road-map) | 2021 | Global / Multi-Regional | Circular procurement rates; waste segregation audit scores; anesthetic gas mitigation | • Circular medical device reprocessing can reduce single-use device costs by **30–50%** and lifecycle emissions by **55%**.<br>• Establishing closed-loop supply chains avoids up to 70% of virgin medical polymer production. | Defines the actionable design principles for the software application's circular asset management module. |

---

## Part 2: Core Analytical Findings (Standard 14-Point Template)

### Finding 1: Clinical Waste Disposal Economics and Segregation Disparities

* **Task:** Task A - NHS Estates Sustainability Analysis (ERIC 2023/24)
* **Finding title:** High-Temperature Incineration Carries an Empirical 61.1% Cost Premium Over Alternative Treatment in NHS Clinical Waste
* **Objective:** Quantify disposal tariff disparities between clinical waste incineration and alternative decontamination treatments across NHS hospital sites to evaluate financial and carbon dividends from point-of-care waste segregation.
* **Dataset/source used:** NHS Estates Return Information Collection (ERIC) 2023/24 (Site Level Data & Trust Data), published by NHS England.
* **Calculation method:** 
  1. Extracted clinical incineration, alternative treatment, offensive, landfill, and recycling costs/volumes across 2,871 site returns (representing 209 reporting Trusts).
  2. Applied paired valid positive filters ($(Cost > 0) \land (Volume > 0)$) to eliminate unpaired reporting anomalies:
     - Incineration: 1,608 paired sites (£34,435,071 on 38,908.1 tonnes).
     - Alternative Treatment: 1,415 paired sites (£33,664,529 on 61,260.5 tonnes).
     - Landfill: 195 paired sites (£1,171,725 on 5,832.0 tonnes).
     - Recycling: 1,804 paired sites (£9,738,162 on 52,934.8 tonnes).
  3. Computed weighted unit disposal tariffs: $\text{Tariff} = \frac{\sum \text{Paired Cost (\pounds)}}{\sum \text{Paired Volume (Tonnes)}}$.
  4. Calculated absolute tariff difference: $\Delta \text{Tariff} = \text{Incineration Tariff} - \text{Alt Treatment Tariff} = \pounds 885.04 - \pounds 549.53 = \pounds 335.51 / \text{tonne}$.
  5. Evaluated percentage cost premium: $\frac{\pounds 335.51}{\pounds 549.53} \times 100 = 61.1\%$.
* **Numerical results:**
  * High-Temperature Incineration Tariff: **£885.04 / Tonne**
  * Alternative Treatment (Autoclave/Microwave) Tariff: **£549.53 / Tonne**
  * Absolute Disposal Tariff Differential: **£335.51 / Tonne** (61.1% premium)
  * Landfill Disposal Tariff: **£200.91 / Tonne**; Domestic Recycling Tariff: **£183.97 / Tonne**
  * Offensive Waste Tariff: **£376.29 / Tonne** (1,484 paired sites)
  * Reconciled Estate Dividend: Re-routing 25% of incinerated clinical waste ($38,908.1 \times 0.25 = 9,727.0\text{ tonnes}$) to alternative treatment yields **£3,263,471 (~£3.2M) annually** in direct disposal savings across reporting NHS trusts. At an upper hypothetical bound of 50% missegregation correction, recurring tariff savings reach **£6.53M**.
* **Interpretation:** High-temperature incineration is significantly more expensive and carbon-intensive than alternative decontamination treatments. Waste characterization audits indicate that 30% to 50% of waste placed into yellow incineration bags consists of low-risk clinical or offensive items missegregated due to inadequate point-of-care guidance. Correcting missegregation delivers immediate recurring financial savings and emissions reductions without clinical compromise.
* **Recommended action:** Implement point-of-care digital waste classification guidance and bin-level QR verification within the software application, targeting an initial 25% diversion of missegregated clinical waste from incineration to alternative treatment.
* **Statutory Compliance Boundary:** Hazardous waste requiring high-temperature incineration by law (such as cytotoxic/cytostatic medicines, anatomical waste, and Category A infectious pathogens) MUST NEVER BE DIVERTED. Diversion workflows apply exclusively to low-risk clinical waste that has been improperly routed into incineration bags.
* **Relevance to SDG 12:** Directly advances **SDG 12.4** (environmentally sound management of hazardous wastes) and **SDG 12.5** (substantial reduction of waste generation through reduction and recycling).
* **Limitations:** Secondary analysis of self-reported provider data; site returns do not individually separate minimum container transport haulage charges from per-tonne disposal fees.
* **Supporting chart:** [`figures/fig1_eric_waste_streams_and_costs.png`](figures/fig1_eric_waste_streams_and_costs.png)
* **Supporting code/notebook:** [`analyses/analysis.ipynb`](analyses/analysis.ipynb) (Section 1) and [`process_all.py`](process_all.py)
* **Processed CSV file:** [`outputs/eric_sustainability_cleaned.csv`](outputs/eric_sustainability_cleaned.csv)
* **Status:** Completed

---

### Finding 2: Waste Reuse Scheme Adoption Ceiling and Circular Dividends

* **Task:** Task A - NHS Estates Sustainability Analysis (ERIC 2023/24)
* **Finding title:** Waste Reuse Schemes Are Adopted by Only 44.5% of NHS Trusts, Leaving Over 2,150 tCO2e in Unrealized Carbon Reductions
* **Objective:** Evaluate the institutional adoption of structured waste reuse schemes across NHS Trusts and quantify reported direct financial and carbon abatement dividends.
* **Dataset/source used:** NHS ERIC 2023/24 Trust Data (Trust Level Questionnaire), published by NHS England.
* **Calculation method:**
  1. Filtered 209 reporting NHS Provider Trusts for binary response to 'Does the trust have a waste reuse scheme (Yes/No)'.
  2. Aggregated reported financial savings (£), carbon savings ($tCO_2e$), and WEEE (Waste Electrical and Electronic Equipment) compliance volumes.
  3. Stratified adoption rates across trust archetypes (Acute Teaching, Large Acute, Mental Health, Community, Specialist).
* **Numerical results:**
  * Trusts with active reuse schemes: **93 of 209** (**44.5%** adoption rate)
  * Trusts without active reuse schemes: **116 of 209** (55.5% non-adoption rate)
  * Adoption by Trust Archetype: Acute Teaching (52.0%), Large Acute (47.8%), Mental Health (37.8%), Community (31.3%)
  * Total Reported Direct Financial Savings: **£2,531,560.00**
  * Total Reported Direct Carbon Savings: **1,715.47 Tonnes $CO_2e$**
  * Total Reported WEEE Waste Managed: **2,649.0 Tonnes** (Cost: £14,664). *Data clarification: this represents compliance electronic waste handled, rather than waste diverted via reuse schemes.*
  * Hypothetical Scale-Up Target: Expanding reuse adoption toward an 85% benchmark across non-participating trusts provides an illustrative target of an additional **~2,150 $tCO_2e$** and **~£2.4M** in indirect procurement avoidance.
* **Interpretation:** More than half of NHS provider trusts have no formal reuse mechanism for durable medical assets, walking aids, or office furniture. While circular programs demonstrate meaningful emissions savings, their institutional spread is limited by fragmented inter-departmental visibility and manual logging barriers.
* **Recommended action:** Develop an intra-hospital asset circularity module within our application that facilitates cataloging, sanitization tracking, and inter-ward reallocation of durable medical equipment and furnishings.
* **Relevance to SDG 12:** Directly targets **SDG 12.5** (substantially reduce waste generation through reuse) and **SDG 12.8** (ensuring relevant information for sustainable development).
* **Limitations:** Financial savings reported in ERIC reflect only direct ledger offsets, underestimating indirect savings from avoided new procurement. Scale-up dividends are hypothetical scenario estimates, not guaranteed outcomes.
* **Supporting chart:** [`figures/fig2_eric_reuse_adoption_and_savings.png`](figures/fig2_eric_reuse_adoption_and_savings.png)
* **Supporting code/notebook:** [`analyses/analysis.ipynb`](analyses/analysis.ipynb) (Section 1) and [`process_all.py`](process_all.py)
* **Processed CSV file:** [`outputs/eric_sustainability_cleaned.csv`](outputs/eric_sustainability_cleaned.csv)
* **Status:** Completed

---

### Finding 3: Global Healthcare Waste Infrastructure Deficit (JMP 32 Countries)

* **Task:** Task B - WHO/UNICEF Healthcare Sustainability Analysis (JMP 2026)
* **Finding title:** Over 65% of Healthcare Facilities in Reporting Low-Income Countries Lack Basic Waste Management Infrastructure
* **Objective:** Measure the prevalence of basic healthcare waste management services across the 32 challenge reference countries using the latest official WHO/UNICEF Joint Monitoring Programme dataset, documenting observation years and indicator missingness.
* **Dataset/source used:** WHO/UNICEF JMP 2026 Global Database on Water, Sanitation, and Hygiene in Health Care Facilities (WinHCF) combined with [`data/country.csv`](data/country.csv).
* **Calculation method:**
  1. Linked JMP facility records to the 32 challenge countries via ISO3 country codes.
  2. Extracted the latest available non-null estimate for national waste management coverage (`wman_bas_t`, `wman_lim_t`, `wman_none_t`) and recorded the fieldwork observation year.
  3. Audited indicator availability: 12 countries report data (37.5%); 20 countries are unrecorded (62.5% missingness).
  4. Computed unweighted arithmetic means across World Bank Income Groups for reporting reference countries without substituting missing values as zero.
* **Numerical results:**
  * Low-Income Reporting Countries ($n=3$ available of 4; Malawi missing): Unweighted mean basic waste management coverage is **34.1%** (Ethiopia 21.2% [2021], Rwanda 29.8% [2020], Uganda 42.0% [2021]).
  * Critical Deficit: In reporting low-income facilities, an unweighted average of **65.9% of healthcare settings lack basic segregation and safe disposal**.
  * Lower-Middle-Income Countries ($n=6$ available of 6): Mean basic coverage is **62.6%** (ranging from 4.6% in Nigeria [2018] to 71.0% in Kenya [2021], 89.5% in India [2020], and 94.0% in Egypt [2023]).
  * Upper-Middle-Income Countries ($n=2$ available of 3): Mean basic coverage is **58.3%** (Brazil 25.9% [2022], Türkiye 77.9% [2022]; China unrecorded).
  * High-Income Countries ($n=1$ available of 19): Spain reports **72.8%** [2022]; 18 high-income challenge countries have no published JMP waste returns.
* **Interpretation:** Extreme structural disparities exist across international health systems. While high-income systems focus on decarbonization and advanced autoclaving, low- and lower-middle-income facilities frequently operate without color-coded containers, puncture-proof sharps boxes, or safe burial infrastructure, creating acute occupational hazards.
* **Recommended action:** Equip our software application with an 'offline-first' low-resource module featuring visual standard operating procedures (SOPs), basic collection schedules, and mobile incident reporting for clinics lacking advanced municipal waste utilities.
* **Relevance to SDG 12:** Fulfills **SDG 12.4** (safe management of hazardous wastes) and **SDG 3.d** (strengthen capacity for early warning and risk reduction).
* **Limitations:** 20 of 32 challenge countries have no published JMP facility waste returns; survey fieldwork years differ across countries (2006–2025); unweighted sample averages reflect reporting countries rather than facility-weighted regional totals.
* **Supporting chart:** [`figures/fig3_jmp_waste_management_coverage_32countries.png`](figures/fig3_jmp_waste_management_coverage_32countries.png)
* **Supporting code/notebook:** [`analyses/analysis.ipynb`](analyses/analysis.ipynb) (Section 2) and [`process_all.py`](process_all.py)
* **Processed CSV file:** [`outputs/jmp_32countries_cleaned.csv`](outputs/jmp_32countries_cleaned.csv)
* **Status:** Completed

---

### Finding 4: Multi-Dimensional WASH & Environmental Health Disparities

* **Task:** Task B - WHO/UNICEF Healthcare Sustainability Analysis (JMP 2026)
* **Finding title:** Basic Environmental Services Exhibit Severe Co-Occurring Gaps Across Reporting Reference Countries
* **Objective:** Evaluate the distribution of basic water, sanitation, hygiene, and waste management coverage across WHO geographical regions in reporting challenge reference countries.
* **Dataset/source used:** WHO/UNICEF JMP 2026 Global Database (`wman`, `wat`, `san`, `hyg` modules) & [`data/country.csv`](data/country.csv).
* **Calculation method:**
  1. Linked environmental health service indicators across the 32 challenge countries.
  2. Computed indicator availability: Waste (12/32), Water (14/32), Sanitation (9/32), Hygiene (8/32).
  3. Calculated unweighted mean coverage rates across WHO regions with country counts ($n$) explicitly documented.
* **Numerical results:**
  * African Region ($n=4$ reporting waste): Unweighted mean basic waste management is **39.2%**; basic water coverage ($n=4$) is **58.4%**.
  * European Region ($n=3$ reporting waste): Unweighted mean basic waste management is **75.4%**; basic water coverage ($n=3$) is **94.6%**.
  * Eastern Mediterranean Region (Egypt, $n=1$): Basic waste management reaches **94.0%**; basic water coverage reaches **96.2%**.
  * South-East Asia Region (India, $n=1$): Basic waste management stands at **89.5%**; basic water coverage is **84.1%**.
  * Americas Region ($n=2$ reporting waste): Basic waste management is **51.9%**; basic water coverage is **81.0%**.
  * Western Pacific Region (Philippines, $n=1$): Basic water coverage is **78.2%**; basic waste is **52.4%**.
* **Interpretation:** Environmental health indicators in healthcare are interconnected: facilities lacking reliable running water and sanitation also face severe waste containment deficits. However, JMP data measures facility utility access rather than physical plastic tonnage; while operational reports note that water shortages complicate instrument sterilization, synthetic or unweighted survey data does not prove that water shortages causally multiply plastic consumption by 3.4x.
* **Recommended action:** Provide integrated environmental utility tracking in the software, allowing facility managers to log water service continuity alongside waste generation trends.
* **Relevance to SDG 12:** **SDG 12.2** (efficient use of natural resources) and **SDG 6.1/6.2** (access to safe drinking water and sanitation).
* **Limitations:** Unweighted sample averages of available reference countries do not represent facility-weighted regional population coverage; high-income member states rarely submit facility-level surveys to JMP.
* **Supporting chart:** [`figures/fig4_jmp_regional_wash_comparison.png`](figures/fig4_jmp_regional_wash_comparison.png)
* **Supporting code/notebook:** [`analyses/analysis.ipynb`](analyses/analysis.ipynb) (Section 2) and [`process_all.py`](process_all.py)
* **Processed CSV file:** [`outputs/jmp_32countries_cleaned.csv`](outputs/jmp_32countries_cleaned.csv)
* **Status:** Completed

---

### Finding 5: Macro Operational Capacity Strain and Clinical Workforce Exhaustion

* **Task:** Task C - Challenge Relational Data Analysis (2018–2024)
* **Finding title:** Acute Pandemic Surges Drove High-Income ICU Occupancies to 82.5% and Staff Burnout to 71.0 Points
* **Objective:** Measure how operational pressure (ICU occupancy, bed capacity, ALOS) and clinical workforce strain evolved across pandemic phases in the 32 challenge countries, establishing operational context while maintaining data grain boundaries.
* **Dataset/source used:** Official Challenge Star Schema (country, date, health_system, fact_health_performance, workforce) queried via SQLite ([`outputs/hackathon_sustainability.db`](outputs/hackathon_sustainability.db)).
* **Calculation method:**
  1. Executed multi-table SQL queries joining 5,936 quarterly performance records with 1,484 annual Q4 workforce surveys across 28 calendar quarters (2018 Q1 to 2024 Q4).
  2. Preserved distinct data grains: quarterly performance records ($N = 5,936$ region-quarters) vs annual Q4 workforce surveys ($N = 1,484$ region-years).
  3. Segmented metrics across the 4 defined pandemic phases: Pre-Pandemic, Acute Pandemic, Recovery, and Post-Pandemic.
  4. Separately identified High-Income subgroup figures from overall all-system benchmarks.
* **Numerical results:**
  * High-Income Health Systems ($n=12$ countries, 80 health systems):
    - ICU Occupancy: Surged from **74.0%** (Pre-Pandemic) to peak at **82.5%** (Acute Pandemic); settled at **73.8%** (Post-Pandemic).
    - Healthcare Spending: Rose from **$5,710/capita** to **$6,764/capita** (+18.5%).
    - Inpatient Beds: Decreased slightly from 4.59 to 4.37 beds per 1,000 population.
    - Staff Burnout Index: Rose from 59.1 (Pre-Pandemic) to peak at **71.0** (Recovery), remaining at **65.8** (Post-Pandemic).
    - Clinical Post Vacancy Rate: Rose from **6.4%** to **9.7%** during Recovery.
  * All-System Benchmarks (All 32 countries, 212 health systems):
    - Acute Pandemic ICU Occupancy: Averaged **81.8%** (phase mean 81.81%, peak quarter 2021 Q1 at 84.36%).
    - Staff Burnout Index: Peaked at **72.3 points** in 2022 across all 212 systems.
  * Low-Income Health Systems ($n=4$ countries, 32 health systems):
    - Inpatient Bed Capacity: Severely constrained at **0.63 to 0.67 beds per 1,000 population**.
    - ICU Occupancy: Spiked from 63.0% to **77.3%** during Acute Pandemic.
    - Clinical Vacancies: Escalated to **13.9%** during Recovery.
* **Interpretation:** Operational overload and clinical workforce burnout coincided with acute pandemic surges. However, synthetic macro data establishes correlated systemic pressure, NOT a direct causal proof that burnout causes medical supply stockouts, expiry write-offs, or clinical waste. Operational support tools must automate tracking to alleviate administrative fatigue.
* **Recommended action:** Implement automated inventory auditing and First-Expired, First-Out (FEFO) alerts in the application to strip administrative logging burdens away from clinical frontline staff.
* **Relevance to SDG 12:** **SDG 12.6** (encourage organizations to adopt sustainable operational practices) and **SDG 8.8** (protect labor rights and promote safe working environments).
* **Limitations:** Challenge dataset is synthetic (centred on published real-world country benchmarks); represents quarterly macro trends and annual Q4 surveys rather than daily shift-level variability.
* **Supporting chart:** [`figures/fig5_hackathon_capacity_spend_trends.png`](figures/fig5_hackathon_capacity_spend_trends.png)
* **Supporting code/notebook:** [`analyses/analysis.ipynb`](analyses/analysis.ipynb) (Section 3) and [`process_all.py`](process_all.py)
* **Processed CSV file:** [`outputs/hackathon_capacity_waste_scenario.csv`](outputs/hackathon_capacity_waste_scenario.csv)
* **Status:** Completed

---

### Finding 6: Integrated Scenario Impact Model and Application Dividend Architecture

* **Task:** Task C - Impact Assessment & Scenario Modeling (Section C)
* **Finding title:** Digital Resource Optimization Models Divert Over 143,000 Tonnes of Waste and Save £48.1M Quarterly Across Modeled Systems
* **Objective:** Quantify the measurable impact improvements that our healthcare sustainability application can deliver by linking health system patient loads with published empirical waste and procurement benchmarks.
* **Dataset/source used:** Integrated Scenario Model ([`outputs/hackathon_capacity_waste_scenario.csv`](outputs/hackathon_capacity_waste_scenario.csv)) combining challenge bed capacity with empirical waste benchmarks (3.2 kg total waste/occupied bed-day [WHO 2022], 20% clinical share [NHS HTM 07-01]) and paired disposal tariff differentials (£335.51/tonne [NHS ERIC 2023/24]).
* **Calculation method:**
  1. Replaced ICU occupancy proxy with an explicit user-supplied general bed occupancy assumption: $\text{General Occupancy Rate} = 85.0\%$ (illustrative operational planning parameter).
  2. For each of the 212 health systems and 28 quarters, computed occupied bed-days: $\text{Population} \times \frac{\text{Beds}}{1000} \times 91.25 \times 0.85$.
  3. Calculated total waste generation ($3.2\text{ kg/bed-day}$ baseline from WHO 2022) and clinical waste ($20\%\text{ share}$ based on NHS HTM 07-01 / WHO 15–25% clinical range).
  4. Applied consistent eligible quantities across mass, cost, and carbon:
     - 20% diversion of missegregated clinical waste from incineration to alternative treatment (illustrative policy target).
     - Direct disposal tariff savings: $\text{Diverted Tonnes} \times (\pounds 885.04/t - \pounds 549.53/t) = \text{Diverted Tonnes} \times \pounds 335.51/t$ (empirical paired ERIC 2023/24).
     - Preserved source currency in GBP (£) and converted to USD at 1.28 USD/GBP.
     - Avoided carbon footprint: $\text{Diverted Tonnes} \times 0.82\text{ }tCO_2e/t$ (NHS England Greener NHS / HCWH 2021).
* **Numerical results:**
  * Quarterly Modeled Total Waste Generation: **3,583,778 Tonnes** across 212 health systems.
  * Quarterly Modeled Clinical Waste: **716,756 Tonnes** (20% share).
  * Quarterly Eligible Clinical Waste Diverted: **143,351 Tonnes** (20% diversion target).
  * Quarterly Direct Treatment Tariff Savings: **£48,095,736 GBP** (**$61,562,542 USD** at 1.28 exchange rate).
  * Quarterly Avoided Carbon Emissions: **117,548 Tonnes $CO_2e$**.
  * Settlement Distribution of Quarterly Savings:
    - Metropolitan Regions: **£15.7M GBP** ($20.1M USD); 38,360 $tCO_2e$ avoided.
    - Urban Regions: **£13.3M GBP** ($17.0M USD); 32,540 $tCO_2e$ avoided.
    - Mixed Regions: **£10.9M GBP** ($14.0M USD); 26,710 $tCO_2e$ avoided.
    - Rural Regions: **£8.1M GBP** ($10.4M USD); 19,940 $tCO_2e$ avoided.
* **Interpretation:** Resource sustainability in healthcare yields a powerful double dividend: substantial operating expenditure reductions that can be redirected into frontline clinical care, paired with measurable reductions in greenhouse gas emissions. Savings are driven strictly by the tariff differential between incineration and alternative treatment.
* **Recommended action:** Embed the core KPI telemetry modules into the central application dashboard with configurable occupancy inputs and explicit statutory segregation rules.
* **Statutory Compliance Boundary:** Waste streams requiring high-temperature incineration by law (cytotoxic/cytostatic pharmaceuticals, anatomical waste, and Category A infectious agents) MUST NEVER BE DIVERTED.
* **Relevance to SDG 12:** Directly fulfills **SDG 12.2**, **SDG 12.4**, and **SDG 12.5**.
* **Limitations:** Scenario model parameters combine empirical real-world coefficients with synthetic challenge regional population and hospital distributions; exact local pilot returns will vary based on regional hauler tariffs and facility clinical profiles.
* **Supporting chart:** [`figures/fig6_integrated_scenario_impact_assessment.png`](figures/fig6_integrated_scenario_impact_assessment.png)
* **Supporting code/notebook:** [`analyses/analysis.ipynb`](analyses/analysis.ipynb) (Section 4) and [`process_all.py`](process_all.py)
* **Processed CSV file:** [`outputs/hackathon_capacity_waste_scenario.csv`](outputs/hackathon_capacity_waste_scenario.csv)
* **Status:** Completed

---

## Part 3: Section C Impact Assessment & Measurable Sustainability Indicators

To support engineering and product integration, we have defined five auditable sustainability Key Performance Indicators (KPIs) with documented formulas and units:

```mermaid
flowchart LR
    A["Hospital Bed-Days & Inpatient Load"] --> B["Digital Resource Tracking Software"]
    B --> C1["KPI 1: Clinical Waste Diversion (Tonnes)"]
    B --> C2["KPI 2: Disposal Tariff Savings (£ / $)"]
    B --> C3["KPI 3: Expiry Reduction Rate (%)"]
    B --> C4["KPI 4: Asset Reuse Adoption (%)"]
    B --> C5["KPI 5: Carbon Emissions Abated (tCO2e)"]
```

### Proposed Application KPI Tiles:

1. **Medical Waste Diverted (Tonnes / kg)**:
   - *Formula*: $\text{Waste Diverted} = \sum (\text{Eligible Clinical Waste} \times \text{Segregation Compliance Rate})$.
   - *Target*: 20% diversion of missegregated clinical waste from incineration to alternative treatment.
   - *Application Role*: Displayed as a live counter on hospital facility dashboards.

2. **Disposal Tariff Cost Savings (£ GBP / $ USD)**:
   - *Formula*: $\text{Tariff Savings} = \text{Diverted Clinical Tonnes} \times (\pounds 885.04/t - \pounds 549.53/t) = \text{Diverted Tonnes} \times \pounds 335.51/t$.
   - *Target*: Direct expenditure reduction from avoiding unnecessary high-temperature incineration surcharges.
   - *Application Role*: Financial ROI tile for hospital financial directors and procurement leads.

3. **Reduction in Expired Medical Supplies (%)**:
   - *Formula*: $\text{Expiry Reduction} = \frac{\text{Baseline Expired Units} - \text{Current Expired Units}}{\text{Baseline Expired Units}} \times 100$.
   - *Target*: Reduce inventory expiry write-offs from baseline ~3.5% to < 1.0% via First-Expired, First-Out (FEFO) alerts.
   - *Application Role*: Pharmacy dashboard tracking batch expiry dates and automated reallocation suggestions.

4. **Circular Asset Reuse Adoption Rate (%)**:
   - *Formula*: $\text{Reuse Adoption} = \frac{\text{Active Reallocating Departments}}{\text{Total Operational Departments}} \times 100$.
   - *Target*: Increase facility circularity adoption from national baseline 44.5% toward an 85.0% target.
   - *Application Role*: Department-level portal encouraging staff to log and exchange reusable durable assets.

5. **Carbon Footprint Abatement ($tCO_2e$)**:
   - *Formula*: $\text{Carbon Avoided} = \text{Diverted Incineration Tonnes} \times 0.82\text{ }tCO_2e/\text{tonne}$.
   - *Target*: 0.82 $tCO_2e$ avoided per tonne of clinical waste diverted from high-temperature incineration.
   - *Application Role*: ESG and sustainability compliance reporting for national Net Zero regulatory frameworks.

---

## Part 4: Data Architecture Boundaries

In strict compliance with competition rules, data boundaries are maintained across all tiers:

```
+-----------------------------------------------------------------------------------------------+
|                                    DATA ARCHITECTURE BOUNDARIES                               |
+-----------------------------------------------------------------------------------------------+
|  1. EMPIRICAL REAL-WORLD DATASETS (Observed Real-World Evidence)                               |
|     • NHS ERIC 2023/24: 209 Trusts, 2,871 sites, actual reported waste tonnes & disposal £.   |
|     • WHO/UNICEF JMP 2026: Published facility surveys filtered for 32 challenge countries     |
|       (12 reporting countries, 20 unrecorded).                                                |
|                                                                                               |
|  2. SECONDARY PEER-REVIEWED RESEARCH (Global Academic & Agency Baselines)                     |
|     • WHO, World Bank, UNEP, Lancet Planetary Health published benchmarks.                    |
|                                                                                               |
|  3. SYNTHETIC COMPETITION DATASET (Hackathon Core Model)                                      |
|     • country.csv, date.csv, health_system.csv, fact_health_performance.csv, workforce.csv.   |
|     • Macro simulation of 32 countries across 2018-2024 (centred on published statistics).    |
|                                                                                               |
|  4. INTEGRATED SCENARIO IMPACT MODEL (Hypothetical Projections for Software Demo)             |
|     • Combines synthetic health system bed-days with empirical per-bed waste coefficients.     |
|     • Clearly labeled as 'Hypothetical Scenario Estimates'—no synthetic measurements invented.|
+-----------------------------------------------------------------------------------------------+
```

---

## Part 5: Deliverable Manifest & Clickable File Index

All deliverables are organized within the workspace repository:

| Deliverable Type | File Path | Description |
|---|---|---|
| **Analyst Contract Batch** | [`outputs/result_batch.json`](outputs/result_batch.json) | Validated Zod batch containing 10 analytical results and 3 prioritized recommendations. |
| **Reproducible Notebook** | [`analyses/analysis.ipynb`](analyses/analysis.ipynb) | Complete Jupyter Notebook with markdown narratives, aggregations, and rendered outputs. |
| **Automated Python Pipeline** | [`process_all.py`](process_all.py) | 1-click Python pipeline reproducing all clean datasets, SQLite schema, figures, and Zod batch. |
| **Cleaned CSV Dataset** | [`outputs/eric_sustainability_cleaned.csv`](outputs/eric_sustainability_cleaned.csv) | 209 NHS Trusts with paired clinical/domestic waste tonnes, disposal costs per tonne, and reuse savings. |
| **Cleaned CSV Dataset** | [`outputs/jmp_32countries_cleaned.csv`](outputs/jmp_32countries_cleaned.csv) | 32 reference countries with latest JMP environmental service levels, observation years, and coverage. |
| **Cleaned CSV Dataset** | [`outputs/hackathon_capacity_waste_scenario.csv`](outputs/hackathon_capacity_waste_scenario.csv) | 5,936 quarterly health system scenario records with consistent mass, cost, and carbon projections. |
| **Relational Database** | [`outputs/hackathon_sustainability.db`](outputs/hackathon_sustainability.db) | SQLite database containing the 5 official challenge tables for star schema queries. |
| **Supporting Chart 1** | [`figures/fig1_eric_waste_streams_and_costs.png`](figures/fig1_eric_waste_streams_and_costs.png) | NHS Waste Volumes & High-Temp Incineration vs Alt Treatment Cost per Tonne Disparity. |
| **Supporting Chart 2** | [`figures/fig2_eric_reuse_adoption_and_savings.png`](figures/fig2_eric_reuse_adoption_and_savings.png) | Waste Reuse Scheme Adoption by Trust Type & Reported Financial/Carbon Savings Dividends. |
| **Supporting Chart 3** | [`figures/fig3_jmp_waste_management_coverage_32countries.png`](figures/fig3_jmp_waste_management_coverage_32countries.png) | Healthcare Waste Service Ladder across 12 Reporting Challenge Countries (20 Missing Disclosed). |
| **Supporting Chart 4** | [`figures/fig4_jmp_regional_wash_comparison.png`](figures/fig4_jmp_regional_wash_comparison.png) | Basic WASH & Waste Coverage Disparities by Income Group & WHO Region (Unweighted Means). |
| **Supporting Chart 5** | [`figures/fig5_hackathon_capacity_spend_trends.png`](figures/fig5_hackathon_capacity_spend_trends.png) | Quarterly Capacity Strain, ICU Occupancy, ALOS, Health Spend, and Staff Burnout (2018–2024). |
| **Supporting Chart 6** | [`figures/fig6_integrated_scenario_impact_assessment.png`](figures/fig6_integrated_scenario_impact_assessment.png) | Scenario Model Projections: Waste Diverted (t), Tariff Savings (£M), Carbon Abatement, and KPI Architecture. |
| **Master Report** | [`REPORT.md`](REPORT.md) | This master markdown report synthesizing the entire research and analytical engagement. |

---
*End of Report.*
