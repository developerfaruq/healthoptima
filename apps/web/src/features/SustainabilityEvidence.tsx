import { categoryLabels } from '@healthoptima/shared';
import { Card } from '@/components/ui/card';

const ericRelease =
  'https://digital.nhs.uk/data-and-information/publications/statistical/estates-returns-information-collection/summary-page-and-dataset-for-eric-2023-24';
const jmpRelease = 'https://washdata.org/reports/jmp-2026-wash-hcf';

// Deliberately limited to the reviewed competition publication list.
const eric = [
  [
    'Clinical waste incineration',
    '£885.04 per tonne',
    '1,608 paired site returns · 38,908.08 tonnes',
  ],
  [
    'Alternative clinical waste treatment',
    '£549.53 per tonne',
    '1,415 paired site returns · 61,260.50 tonnes',
  ],
  ['Trusts with a waste reuse scheme', '44.5%', '93 yes out of 209 trusts with a yes/no response'],
] as const;

const jmp = [
  ['Water', 85, 84, 52],
  ['Sanitation', 40, 73, 48],
  ['Hygiene', 72, 67, 46],
  ['Environmental cleaning', 59, 54, 40],
  ['Health care waste management', 71, 79, 52],
] as const;

export function SustainabilityEvidence() {
  return (
    <>
      <h1>Sustainability intelligence</h1>
      <p className="intro">
        Use published external evidence for context when reviewing local waste and resource
        decisions.
      </p>
      <Card className="panel">
        <span className="source-tag">{categoryLabels.observed_external}</span>
        <h2>NHS England estates returns</h2>
        <p>England · 1 April 2023 to 31 March 2024</p>
        <div className="table-scroll">
          <table>
            <caption>Reviewed NHS ERIC waste and reuse measures</caption>
            <thead>
              <tr>
                <th>Measure</th>
                <th>Reported result</th>
                <th>Reporting coverage</th>
              </tr>
            </thead>
            <tbody>
              {eric.map(([metric, value, coverage]) => (
                <tr key={metric}>
                  <th scope="row">{metric}</th>
                  <td>{value}</td>
                  <td>{coverage}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p>
          Cost ratios divide total reported costs by total tonnes within each stream. Each pair has
          a nonnegative cost and positive tonnage. The streams have different coverage. These
          aggregate ratios cannot establish local tariffs, savings or diversion eligibility.
        </p>
        <p>
          Reuse adoption is a self-reported trust questionnaire measure. Review and calculations by
          Avni, Team ImpactForge.
        </p>
        <p>
          Contains information from NHS England, licenced under the current version of the{' '}
          <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">
            Open Government Licence
          </a>
          . <a href={ericRelease}>NHS ERIC 2023/24 release and data quality notes</a>
        </p>
      </Card>
      <Card className="panel">
        <span className="source-tag">{categoryLabels.published_estimate}</span>
        <h2>WHO/UNICEF JMP facility services</h2>
        <p>Global estimates for 2025 from the August 2026 report.</p>
        <div className="table-scroll">
          <table>
            <caption>
              Basic services in health care facilities, with indicator coverage in the 2026 update
            </caption>
            <thead>
              <tr>
                <th>Service</th>
                <th>Estimated global facility coverage</th>
                <th>Countries, areas and territories with estimates</th>
                <th>Share of world population in those areas</th>
              </tr>
            </thead>
            <tbody>
              {jmp.map(([service, value, countries, population]) => (
                <tr key={service}>
                  <th scope="row">{service}</th>
                  <td>{value}%</td>
                  <td>{countries} of 237</td>
                  <td>{population}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p>
          Facility coverage is the JMP estimate. The population column describes data availability.
          The report aggregates country estimates using population weights and imputes missing
          values for global estimation.
        </p>
        <p>
          Figures from the <a href={jmpRelease}>WHO and UNICEF 2026 progress report</a>, Figure 2
          and Table 1. This excerpt is available under{' '}
          <a href="https://creativecommons.org/licenses/by-nc-sa/3.0/igo/">CC BY-NC-SA 3.0 IGO</a>.
          WHO and UNICEF do not endorse HealthOptima.
        </p>
      </Card>
      <Card className="panel">
        <h2>Apply evidence locally</h2>
        <p>
          The external sources use different populations and periods from the synthetic capacity and
          workforce data. Enter assessed quantities and local rates for hypothetical resource
          scenarios.
        </p>
        <a href="#resources">Open the intervention simulator</a>
      </Card>
    </>
  );
}
