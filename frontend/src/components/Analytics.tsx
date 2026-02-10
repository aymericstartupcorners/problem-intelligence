'use client';

import { useMemo } from 'react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import type { Problem } from '@/lib/types';

const CHART_COLORS = ['#e8552e', '#ff6b35', '#ff8c5a', '#ffb088', '#cc4e22', '#ffd4b8'];

interface AnalyticsProps {
  problems: Problem[];
}

export default function Analytics({ problems }: AnalyticsProps) {
  const regionData = useMemo(() => {
    const counts: Record<string, number> = {};
    problems.forEach(p => { counts[p.region] = (counts[p.region] || 0) + 1; });
    return Object.entries(counts).map(([name, value]) => ({ name, value }));
  }, [problems]);

  const industryData = useMemo(() => {
    const counts: Record<string, number> = {};
    problems.forEach(p => { counts[p.industry] = (counts[p.industry] || 0) + 1; });
    return Object.entries(counts).map(([name, value]) => ({ name, value }));
  }, [problems]);

  const budgetData = useMemo(() => {
    const ranges = [
      { name: 'Under $35k', min: 0, max: 35000 },
      { name: '$35k\u2013$45k', min: 35000, max: 45000 },
      { name: '$45k\u2013$55k', min: 45000, max: 55000 },
      { name: 'Over $55k', min: 55000, max: Infinity },
    ];
    return ranges.map(r => ({
      name: r.name,
      value: problems.filter(p => p.estimated_cost >= r.min && p.estimated_cost < r.max).length,
    }));
  }, [problems]);

  const noCodeData = useMemo(() => [
    { name: 'No-Code Feasible', value: problems.filter(p => p.no_code_feasible).length },
    { name: 'Requires Coding', value: problems.filter(p => !p.no_code_feasible).length },
  ], [problems]);

  if (problems.length === 0) return null;

  return (
    <section className="analytics-section" id="analytics">
      <div className="container">
        <h2 className="results-title">Market Analytics</h2>
        <div className="analytics-grid">
          <div className="chart-card">
            <h4>By Region</h4>
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie data={regionData} cx="50%" cy="50%" innerRadius={50} outerRadius={90} dataKey="value" paddingAngle={2}>
                  {regionData.map((_, i) => <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />)}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>

          <div className="chart-card">
            <h4>By Industry</h4>
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={industryData}>
                <XAxis dataKey="name" tick={{ fontSize: 11 }} angle={-30} textAnchor="end" height={70} />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="value" fill="#e8552e" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="chart-card">
            <h4>Budget Distribution</h4>
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie data={budgetData} cx="50%" cy="50%" outerRadius={90} dataKey="value" paddingAngle={2}>
                  {budgetData.map((_, i) => <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />)}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>

          <div className="chart-card">
            <h4>No-Code Feasibility</h4>
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie data={noCodeData} cx="50%" cy="50%" innerRadius={50} outerRadius={90} dataKey="value" paddingAngle={2}>
                  <Cell fill="#e8552e" />
                  <Cell fill="#d4cfc8" />
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </section>
  );
}
