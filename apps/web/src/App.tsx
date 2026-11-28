import { WasteSimulator } from './features/WasteSimulator';
import { Workforce } from './features/Workforce';
import { Executive } from './features/Executive';
import { useSyncExternalStore } from 'react';
import { useQuery } from '@tanstack/react-query';
import { healthSchema, categoryLabels } from '@healthoptima/shared';
import { LazyMotion, domAnimation, MotionConfig, m } from 'motion/react';
import {
  Activity,
  ArrowRight,
  BookOpen,
  ClipboardList,
  Layers,
  LayoutDashboard,
  PanelTop,
  Waves,
} from 'lucide-react';
import { Card } from '@/components/ui/card';
import { workflows } from './workflows';

const sourceNotes = {
  official_synthetic:
    'Fictional healthcare regions and simulated performance, spending and workforce records. Source: competition CSVs, 2018–2024.',
  published_estimate:
    'WHO/UNICEF JMP publishes estimates of facility service coverage. Local extracts are held pending redistribution clearance.',
  observed_external:
    'NHS ERIC reports estates, waste, water and energy indicators. The local extract retains the reporting scope, units and experimental flags. Redistribution clearance is pending.',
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
  const hash = useSyncExternalStore(subscribe, () => window.location.hash.slice(1));
  const selected = workflows.find((w) => w.id === hash);
  const page =
    selected?.id === 'capacity'
      ? 'overview'
      : (selected?.id ?? (hash === 'evidence' ? hash : 'overview'));
  const navigation = [
    { id: 'overview', title: 'Executive overview', icon: LayoutDashboard },
    ...workflows.filter((w) => w.id !== 'capacity'),
    { id: 'evidence', title: 'Evidence guide', icon: BookOpen },
  ];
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
            <div className="nav-label">Workspace</div>
            <nav aria-label="Workspace">
              {navigation.map((n) => (
                <a key={n.id} href={'#' + n.id} aria-current={page === n.id ? 'page' : undefined}>
                  <n.icon size={17} />
                  {n.title}
                </a>
              ))}
            </nav>
            <div className="team">
              <Activity size={20} />
              <div>
                <strong>ImpactForge</strong>
                <small>Engineering a sustainable future</small>
              </div>
            </div>
          </aside>
          <div className="canvas">
            <header>
              <span>
                <PanelTop size={16} />
                Operations intelligence
              </span>
              <Status />
            </header>
            <main id="content" tabIndex={-1}>
              <m.div
                key={page}
                initial={{ opacity: 0.75 }}
                animate={{ opacity: 1 }}
                transition={{ duration: 0.16 }}
              >
                {selected?.id === 'resources' ? (
                  <WasteSimulator />
                ) : selected?.id === 'workforce' ? (
                  <Workforce />
                ) : selected && selected.id !== 'capacity' ? (
                  <>
                    <a href="#overview" className="back">
                      Workspace overview
                    </a>
                    <h1>{selected.title}</h1>
                    <p className="intro">{selected.question}</p>
                    <Card className="detail">
                      <span className="caption">{selected.owner}</span>
                      <h2>Decision workflow</h2>
                      <ol>
                        {selected.steps.map((step) => (
                          <li key={step}>{step}</li>
                        ))}
                      </ol>
                      <h3>Evidence needed</h3>
                      <p>{selected.evidence}</p>
                      <h3>Interpretation</h3>
                      <p>{selected.limitation}</p>
                    </Card>
                    <Card className="empty">
                      <ClipboardList size={23} />
                      <div>
                        <h3>Planned analysis</h3>
                        <p>This decision pathway is documented for a later release.</p>
                      </div>
                    </Card>
                  </>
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
