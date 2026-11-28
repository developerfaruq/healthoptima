import { useSyncExternalStore } from 'react';
import { useQuery } from '@tanstack/react-query';
import { healthSchema, categoryLabels } from '@healthoptima/shared';
import { LazyMotion, domAnimation, MotionConfig, m } from 'motion/react';
import {
  Activity,
  ArrowRight,
  BookOpen,
  ChevronRight,
  ClipboardList,
  Database,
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
  observed_external:
    'Planned sources include JMP facility indicators, NHS ERIC and WHO waste research. Coverage, reuse terms and competition permission are pending.',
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
function Overview() {
  return (
    <>
      <h1>Decision workspace</h1>
      <p className="intro">Choose the operational question you need to answer.</p>
      <section className="period" aria-labelledby="period-title">
        <div className="period-heading">
          <div>
            <span className="caption">Official challenge scenario</span>
            <h2 id="period-title">Pandemic shock &amp; recovery</h2>
          </div>
          <span className="year">2018 – 2024</span>
        </div>
        <div className="phases">
          {[
            ['Pre-pandemic', '2018 Q1 – 2020 Q1'],
            ['Acute pandemic', '2020 Q2 – 2021 Q3'],
            ['Recovery', '2021 Q4 – 2022 Q4'],
            ['Post-pandemic', '2023 Q1 – 2024 Q4'],
          ].map(([name, range]) => (
            <div key={name}>
              <strong>{name}</strong>
              <small>{range}</small>
            </div>
          ))}
        </div>
        <span className="period-source">
          <Database size={14} /> Synthetic official challenge data · date.csv
        </span>
      </section>
      <h2 className="group-heading">Decision pathways</h2>
      <div className="pathways">
        {workflows.map((w) => (
          <a className="path" key={w.id} href={'#' + w.id}>
            <div className={'symbol ' + w.id}>
              <w.icon size={21} />
            </div>
            <div>
              <small>{w.owner}</small>
              <h3>{w.title}</h3>
              <p>{w.question}</p>
            </div>
            <ChevronRight className="arrow" size={17} />
          </a>
        ))}
      </div>
    </>
  );
}
export function App() {
  const hash = useSyncExternalStore(subscribe, () => window.location.hash.slice(1));
  const selected = workflows.find((w) => w.id === hash);
  const page = selected?.id ?? (hash === 'evidence' ? hash : 'overview');
  const navigation = [
    { id: 'overview', title: 'Workspace overview', icon: LayoutDashboard },
    ...workflows,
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
                {selected ? (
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
                        <h3>Awaiting reviewed findings</h3>
                        <p>Results will appear after an analyst import has been reviewed.</p>
                      </div>
                    </Card>
                  </>
                ) : page === 'evidence' ? (
                  <Evidence />
                ) : (
                  <Overview />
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
