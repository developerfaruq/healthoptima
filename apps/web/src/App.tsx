import { SustainabilityEvidence } from './features/SustainabilityEvidence';
import { Inventory } from './features/Inventory';
import { WasteSimulator } from './features/WasteSimulator';
import { IntelligencePage } from './features/Intelligence';
import { Executive } from './features/Executive';
import { useEffect, useSyncExternalStore } from 'react';
import { useQuery } from '@tanstack/react-query';
import { healthSchema, categoryLabels, demoNotice, modeResponseSchema } from '@healthoptima/shared';
import { LazyMotion, domAnimation, MotionConfig, m } from 'motion/react';
import {
  Activity,
  ArrowRight,
  BookOpen,
  Landmark,
  HeartPulse,
  UsersRound,
  Leaf,
  Package,
  Layers,
  LayoutDashboard,
  PanelTop,
  Waves,
} from 'lucide-react';
import { Card } from '@/components/ui/card';
import { getJson } from './features/query';

const sourceNotes = {
  demo_synthetic: demoNotice,
  official_synthetic:
    'Fictional healthcare regions and simulated performance, spending and workforce records. Source: competition CSVs, 2018–2024.',
  published_estimate:
    'WHO/UNICEF JMP publishes estimates of facility service coverage. Official mode cites selected global estimates from the licensed 2026 report.',
  observed_external:
    'NHS ERIC reports estates, waste, water and energy indicators. Official mode shows selected reviewed results with reporting scope and Open Government Licence attribution.',
  user_operational:
    'Aggregate records supplied by an operator, such as stock quantities, expiry dates and lead times. Public demonstrations require cleared inputs.',
  hypothetical:
    'Calculated outcomes under stated assumptions. Each estimate must show the formula, input sources, units and limitations.',
};
function subscribe(fn: () => void) {
  window.addEventListener('hashchange', fn);
  return () => window.removeEventListener('hashchange', fn);
}
function Status() {
  const query = useQuery({
    queryKey: ['health'],
    queryFn: async ({ signal }) => {
      const response = await fetch('/api/health', { signal });
      if (!response.ok || healthSchema.parse(await response.json()).status !== 'ok')
        throw new Error('Service unavailable');
      return true;
    },
  });
  return (
    <div className="service" role="status">
      <span className={query.isSuccess ? 'dot online' : 'dot'} />
      {query.isPending
        ? 'Checking service'
        : query.isError
          ? 'Service unavailable'
          : 'Service connected'}
      {query.isError && <button onClick={() => void query.refetch()}>Retry</button>}
    </div>
  );
}
function Evidence() {
  return (
    <>
      <h1>Evidence guide</h1>
      <p className="intro">Check the origin of a finding before using it in a decision.</p>
      <Card className="panel">
        <h2>Measurement rules</h2>
        <p>
          Operations data use one record per illustrative region and quarter. Workforce uses one Q4
          survey per region and year. Peer series average regions within each country, then give
          each country equal weight.
        </p>
        <p>
          Elective waits summarize regional medians. Spending is annualized USD per person. Source
          records lack patient-level and bed-level denominators.
        </p>
        <p>
          Team ImpactForge aligns the waste and inventory workflows with SDG 12, Responsible
          Consumption and Production.
        </p>
      </Card>
      <div className="sources">
        {(Object.keys(sourceNotes) as (keyof typeof sourceNotes)[]).map((key) => (
          <Card className="source-card" key={key}>
            <h2>{categoryLabels[key]}</h2>
            <p>{sourceNotes[key]}</p>
          </Card>
        ))}
      </div>
    </>
  );
}
export function App() {
  const config = useQuery({
    queryKey: ['configuration'],
    queryFn: async ({ signal }) => modeResponseSchema.parse(await getJson('config', signal)),
    staleTime: Infinity,
  });
  const hash = useSyncExternalStore(subscribe, () => window.location.hash.slice(1));
  const intelligence = [
    { id: 'recovery', view: 'recovery', title: 'Capacity & recovery', icon: Activity },
    { id: 'benchmark', view: 'benchmark', title: 'Country benchmarking', icon: Landmark },
    { id: 'expenditure', view: 'expenditure', title: 'Expenditure intelligence', icon: Landmark },
    { id: 'workforce', view: 'workforce', title: 'Workforce intelligence', icon: UsersRound },
    { id: 'disease', view: 'disease', title: 'Disease trends', icon: HeartPulse },
  ] as const;
  const navigation = [
    [
      'Healthcare intelligence',
      [{ id: 'overview', title: 'Executive overview', icon: LayoutDashboard }, ...intelligence],
    ],
    [
      'Resource optimization',
      [
        { id: 'sustainability', title: 'Sustainability intelligence', icon: Leaf },
        { id: 'resources', title: 'Intervention simulator', icon: Activity },
        { id: 'inventory', title: 'Inventory review', icon: Package },
      ],
    ],
    ['Reporting', [{ id: 'evidence', title: 'Evidence & methodology', icon: BookOpen }]],
  ] as const;
  const requested = hash === 'capacity' ? 'recovery' : hash;
  const page = navigation.some(([, items]) => items.some((n) => n.id === requested))
    ? requested
    : 'overview';
  const selected = intelligence.find((item) => item.id === page);
  useEffect(() => {
    if (!hash) return;
    window.scrollTo(0, 0);
    document.getElementById('content')?.focus({ preventScroll: true });
  }, [hash]);
  return (
    <MotionConfig reducedMotion="user">
      <LazyMotion features={domAnimation}>
        <a
          className="skip"
          href="#content"
          onClick={(e) => {
            e.preventDefault();
            document.getElementById('content')?.focus();
          }}
        >
          Skip to content
        </a>
        <div className="app">
          <aside>
            <a href="#overview" className="brand">
              <span className="brand-mark">
                <Waves size={24} />
              </span>
              HealthOptima
            </a>
            <label className="mobile-navigation">
              Workspace
              <select
                value={page}
                onChange={(event) => {
                  window.location.hash = event.target.value;
                }}
              >
                {navigation.map(([label, items]) => (
                  <optgroup label={label} key={label}>
                    {items.map((item) => (
                      <option value={item.id} key={item.id}>
                        {item.title}
                      </option>
                    ))}
                  </optgroup>
                ))}
              </select>
            </label>
            <nav aria-label="Workspace">
              {navigation.map(([label, items]) => (
                <div className="nav-group" key={label}>
                  <div className="nav-label">{label}</div>
                  {items.map((n) => (
                    <a
                      key={n.id}
                      href={'#' + n.id}
                      aria-current={page === n.id ? 'page' : undefined}
                    >
                      <n.icon size={17} />
                      {n.title}
                    </a>
                  ))}
                </div>
              ))}
            </nav>
            <div className="team">
              <Activity size={20} />
              <div>
                <strong>Team ImpactForge</strong>
                <small>10Alytics Global Hackathon</small>
              </div>
            </div>
          </aside>
          <div className="canvas">
            <header>
              <span>
                <PanelTop size={16} />
                <span className="workspace-title">Operations intelligence</span>
                <span className="sdg-label" title="Responsible consumption and production">
                  SDG 12
                </span>
              </span>
              <Status />
            </header>
            {config.data?.mode === 'demo' && (
              <div className="demo-notice" role="note">
                <strong>Demonstration data</strong> <span>{demoNotice}</span>
              </div>
            )}
            <main id="content" tabIndex={-1}>
              <m.div
                key={page}
                initial={{ opacity: 0.75 }}
                animate={{ opacity: 1 }}
                transition={{ duration: 0.16 }}
              >
                {selected ? (
                  <IntelligencePage view={selected.view} title={selected.title} />
                ) : page === 'resources' ? (
                  <WasteSimulator />
                ) : page === 'inventory' ? (
                  <Inventory />
                ) : page === 'sustainability' ? (
                  config.data?.mode === 'official' ? (
                    <SustainabilityEvidence />
                  ) : (
                    <>
                      <h1>Sustainability intelligence</h1>
                      <Card className="panel">
                        <h2>External evidence available in official mode</h2>
                        <p>Use the independent demonstration scenario tools here.</p>
                        <a href="#resources">Open the intervention simulator</a>
                      </Card>
                    </>
                  )
                ) : page === 'evidence' ? (
                  <Evidence />
                ) : (
                  <Executive />
                )}
                {page !== 'evidence' && (
                  <a href="#evidence" className="guide">
                    <Layers size={17} />
                    Read the evidence guide
                    <ArrowRight size={16} />
                  </a>
                )}
              </m.div>
            </main>
          </div>
        </div>
      </LazyMotion>
    </MotionConfig>
  );
}
