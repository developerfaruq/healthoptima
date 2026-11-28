import { useEffect, useRef } from 'react';
import { init, use } from 'echarts/core';
import { LineChart } from 'echarts/charts';
import { GridComponent, TooltipComponent } from 'echarts/components';
import { SVGRenderer } from 'echarts/renderers';
import { metrics, type CapacityReview, type Metric } from '@healthoptima/shared';
use([LineChart, GridComponent, TooltipComponent, SVGRenderer]);
export default function Trend({ review, metric }: { review: CapacityReview; metric: Metric }) {
  const host = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!host.current) return;
    const chart = init(host.current, undefined, { renderer: 'svg' });
    const labels = review.series.map((q) => q.period);
    chart.setOption({
      animation: false,
      color: ['#167762', '#8a633a'],
      grid: { left: 48, top: 16, right: 15, bottom: 34 },
      tooltip: {
        trigger: 'axis',
        confine: true,
        valueFormatter: (v: number) => v.toFixed(2) + ' ' + metrics[metric].unit,
      },
      xAxis: {
        type: 'category',
        data: labels,
        boundaryGap: false,
        axisTick: { show: false },
        axisLabel: { color: '#4c6562', hideOverlap: true },
      },
      yAxis: {
        type: 'value',
        scale: true,
        axisLabel: { color: '#4c6562' },
        splitLine: { lineStyle: { color: '#e2e9e5' } },
      },
      series: [
        {
          name: metrics[metric].label,
          type: 'line',
          showSymbol: true,
          symbolSize: 5,
          lineStyle: { width: 3 },
          data: review.series.map((q) => q[metric]),
        },
        {
          name: '2019 mean',
          type: 'line',
          symbol: 'none',
          lineStyle: { type: 'dashed' },
          data: labels.map(() => review.baseline[metric]),
        },
      ],
    });
    const observer = new ResizeObserver(() => chart.resize());
    observer.observe(host.current);
    return () => {
      observer.disconnect();
      chart.dispose();
    };
  }, [metric, review]);
  return (
    <div
      ref={host}
      className="trend"
      role="img"
      aria-label={`${metrics[metric].label} by quarter in ${metrics[metric].unit}. Values are in the quarterly evidence table.`}
    />
  );
}
