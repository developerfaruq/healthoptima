import { useEffect, useRef } from 'react';
import { init, use } from 'echarts/core';
import { LineChart, ScatterChart } from 'echarts/charts';
import { GridComponent, TooltipComponent } from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';
import type { Intelligence } from '@healthoptima/shared';

use([LineChart, ScatterChart, GridComponent, TooltipComponent, CanvasRenderer]);

type Props =
  | { table: Intelligence['tables'][number]; group: string; surveys?: never }
  | { surveys: Intelligence['surveys']; table?: never; group?: never };

export default function IntelligenceChart({ table, group, surveys }: Props) {
  const host = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!host.current) return;
    const chart = init(host.current);
    const common = {
      animation: !window.matchMedia('(prefers-reduced-motion: reduce)').matches,
      animationDuration: 180,
      grid: { left: 58, right: 24, top: 24, bottom: 52 },
      color: ['#147e70', '#92552e', '#315b9d', '#8b3b81', '#5d701c', '#b04444'],
    };
    if (table) {
      const rows = table.rows.filter((r) => group === '' || group === r.group);
      const periods = [...new Set(rows.map((r) => r.period))];
      const groups = [...new Set(rows.map((r) => r.group))];
      chart.setOption({
        ...common,
        tooltip: { trigger: 'axis', confine: true },
        xAxis: { type: 'category', data: periods, axisLabel: { hideOverlap: true } },
        yAxis: { type: 'value', scale: true },
        series: groups.map((name) => {
          const values = new Map(
            rows.filter((r) => r.group === name).map((r) => [r.period, r.value]),
          );
          return {
            name,
            type: 'line',
            symbolSize: 6,
            data: periods.map((period) => {
              const value = values.get(period);
              return value === undefined ? null : Number(value.toFixed(3));
            }),
          };
        }),
      });
    } else {
      chart.setOption({
        ...common,
        tooltip: { trigger: 'item', confine: true, renderMode: 'richText' },
        xAxis: { type: 'value', name: 'Vacancies (%)', nameLocation: 'middle', nameGap: 30 },
        yAxis: { type: 'value', name: 'Burnout (points)', nameLocation: 'middle', nameGap: 36 },
        series: [
          {
            type: 'scatter',
            symbolSize: 7,
            itemStyle: { opacity: 0.55 },
            data: surveys.flatMap((s) =>
              s.vacancy_rate_pct === null || s.burnout_index === null
                ? []
                : [
                    {
                      name: s.system_code + ' · ' + s.year,
                      value: [s.vacancy_rate_pct, s.burnout_index],
                    },
                  ],
            ),
          },
        ],
      });
    }
    const observer = new ResizeObserver(() => chart.resize());
    observer.observe(host.current);
    return () => {
      observer.disconnect();
      chart.dispose();
    };
  }, [table, group, surveys]);
  return (
    <div
      ref={host}
      className="trend"
      role="img"
      aria-label={
        table
          ? table.title + '. Values in the evidence table.'
          : 'Vacancy versus burnout. Values in the paired survey table.'
      }
    />
  );
}
