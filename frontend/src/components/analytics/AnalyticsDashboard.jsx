
import React, { useCallback, useEffect, useState } from "react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
  Legend
} from "recharts";

import { fetchAllAnalytics } from "../../api";

const COLORS = [
  "#81745f", "#a99b84", "#c2b49c", "#6e8063",
  "#b58c63", "#8b7864", "#9b9b83", "#d0c3ae"
];

function getData(response) {
  return response?.data ?? response ?? {};
}

function getItems(response) {
  const data = getData(response);
  return Array.isArray(data) ? data : data.items || [];
}

function MetricCard({ label, value, detail }) {
  return (
    <article className="analytics-metric">
      <span>{label}</span>
      <strong>{Number(value || 0).toLocaleString()}</strong>
      <small>{detail}</small>
    </article>
  );
}

function ChartCard({ title, subtitle, children }) {
  return (
    <section className="analytics-card">
      <div className="analytics-card-heading">
        <div>
          <h3>{title}</h3>
          {subtitle && <p>{subtitle}</p>}
        </div>
      </div>
      {children}
    </section>
  );
}

function EmptyChart({ message = "No analytics data available." }) {
  return <div className="analytics-empty">{message}</div>;
}

function DistributionTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;

  return (
    <div className="analytics-tooltip">
      <strong>{label || payload[0].name}</strong>
      <p>{payload[0].value} records</p>
    </div>
  );
}

export default function AnalyticsDashboard() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [lastUpdated, setLastUpdated] = useState("");

  const [filters, setFilters] = useState({
    source: "",
    severity: "",
    component: "",
    priority: "",
    exception_type: "",
    start_date: "",
    end_date: ""
  });

  const loadAnalytics = useCallback(async (activeFilters = {}) => {
  setLoading(true);
  setError("");

  try {
    const result = await fetchAllAnalytics(activeFilters);
    setAnalytics(result);
    setLastUpdated(new Date().toLocaleString());
  } catch (err) {
    setError(err.message || "Unable to load analytics.");
  } finally {
    setLoading(false);
  }
}, []);

  useEffect(() => {
    loadAnalytics();
  }, [loadAnalytics]);

  function updateFilter(key, value) {
    setFilters(previous => ({ ...previous, [key]: value }));
  }

  function applyFilters(event) {
    event.preventDefault();
    loadAnalytics(filters);
  }

  function resetFilters() {
    const cleared = {
      source: "",
      severity: "",
      component: "",
      priority: "",
      exception_type: "",
      start_date: "",
      end_date: ""
    };

    setFilters(cleared);
    loadAnalytics(cleared);
  }

  if (loading && !analytics) {
    return (
      <section className="analytics-loading">
        <div className="analytics-spinner" />
        <h2>Loading defect analytics</h2>
        <p>Collecting insights from submitted and historical bugs...</p>
      </section>
    );
  }

  const overview = getData(analytics?.overview);
  const severity = getItems(analytics?.severity);
  const components = getItems(analytics?.components);
  const errors = getItems(analytics?.errors);
  const rootCauses = getItems(analytics?.rootCauses);
  const trends = getItems(analytics?.trends);
  const clustersData = getData(analytics?.clusters);
  const clusters = clustersData.items || [];

  const remediationData = getData(analytics?.remediation);
  const remediationItems =
    remediationData.items ||
    remediationData.components ||
    [];

  const sourceBreakdown = overview.source_breakdown || {};

  const errorOptions = [...new Set(
    errors.map(item => item.exception_type).filter(Boolean)
  )];

  const componentOptions = [...new Set(
    components.map(item => item.name).filter(Boolean)
  )];

  return (
    <section className="analytics-dashboard">
      <div className="analytics-header">
        <div>
          <div className="section-kicker">M4.1 | DEFECT PATTERN ANALYTICS</div>
          <h1>Defect Analytics</h1>
          <p>
            Understand defect distribution, recurring errors and patterns
            across your software projects.
          </p>
        </div>

        <button
          className="analytics-refresh"
          onClick={() => loadAnalytics(filters)}
          disabled={loading}
        >
          {loading ? "Refreshing..." : "Refresh"}
        </button>
      </div>

      {error && (
        <div className="analytics-error">
          <strong>Analytics could not be loaded</strong>
          <p>{error}</p>
          <button onClick={() => loadAnalytics(filters)}>Try again</button>
        </div>
      )}

      <form className="analytics-filters" onSubmit={applyFilters}>
        <div className="analytics-filter-heading">
          <div>
            <h3>Filter analytics</h3>
            <p>Choose criteria to refine the results.</p>
          </div>
          <button type="button" onClick={resetFilters}>
            Clear filters
          </button>
        </div>

        <div className="analytics-filter-grid">
          <label>
            Source
            <select
              value={filters.source}
              onChange={e => updateFilter("source", e.target.value)}
            >
              <option value="">All sources</option>
              <option value="submitted">Submitted bugs</option>
              <option value="historical">Historical bugs</option>
            </select>
          </label>

          <label>
            Severity
            <select
              value={filters.severity}
              onChange={e => updateFilter("severity", e.target.value)}
            >
              <option value="">All severities</option>
              <option value="Critical">Critical</option>
              <option value="High">High</option>
              <option value="Medium">Medium</option>
              <option value="Low">Low</option>
              <option value="major">Major (historical)</option>
              <option value="normal">Normal (historical)</option>
              <option value="minor">Minor (historical)</option>
              <option value="enhancement">Enhancement (historical)</option>
            </select>
          </label>

          <label>
            Component
            <select
              value={filters.component}
              onChange={e => updateFilter("component", e.target.value)}
            >
              <option value="">All components</option>
              {componentOptions.map(item => (
                <option key={item} value={item}>{item}</option>
              ))}
            </select>
          </label>

          <label>
            Priority
            <select
              value={filters.priority}
              onChange={e => updateFilter("priority", e.target.value)}
            >
              <option value="">All priorities</option>
              <option value="P1">P1</option>
              <option value="P2">P2</option>
              <option value="P3">P3</option>
              <option value="P4">P4</option>
            </select>
          </label>

          <label>
            Exception type
            <select
              value={filters.exception_type}
              onChange={e => updateFilter("exception_type", e.target.value)}
            >
              <option value="">All error types</option>
              {errorOptions.map(item => (
                <option key={item} value={item}>{item}</option>
              ))}
            </select>
          </label>

          <label>
            Start date
            <input
              type="date"
              value={filters.start_date}
              onChange={e => updateFilter("start_date", e.target.value)}
            />
          </label>

          <label>
            End date
            <input
              type="date"
              value={filters.end_date}
              onChange={e => updateFilter("end_date", e.target.value)}
            />
          </label>
        </div>

        <button className="analytics-apply" type="submit" disabled={loading}>
          Apply filters
        </button>
      </form>

      <div className="analytics-section-heading">
        <div>
          <h2>Platform overview</h2>
          <p>Summary of the bug records currently included in the analysis.</p>
        </div>
        {lastUpdated && <small>Updated: {lastUpdated}</small>}
      </div>

      <div className="analytics-metrics">
        <MetricCard
          label="Total bugs"
          value={overview.total_bugs}
          detail="All selected records"
        />
        <MetricCard
          label="Submitted bugs"
          value={overview.submitted_bugs}
          detail="Platform submissions"
        />
        <MetricCard
          label="Historical bugs"
          value={overview.historical_bugs}
          detail="Historical dataset"
        />
        <MetricCard
          label="Duplicate bugs"
          value={overview.duplicate_bugs}
          detail="Flagged as duplicates"
        />
        <MetricCard
          label="Analyzed bugs"
          value={overview.analyzed_bugs}
          detail="Agent analysis records"
        />
      </div>

      <div className="analytics-source-strip">
        <strong>Source breakdown</strong>
        <span>Submitted: {sourceBreakdown.submitted ?? 0}</span>
        <span>Historical: {sourceBreakdown.historical ?? 0}</span>
        <span>Clustered: {clustersData.total_bugs_clustered ?? 0}</span>
      </div>

      <div className="analytics-section-heading">
        <div>
          <h2>Defect distribution</h2>
          <p>Severity and component-level distribution.</p>
        </div>
      </div>

      <div className="analytics-chart-grid">
        <ChartCard title="Severity distribution" subtitle="Bug count by severity">
          {severity.length ? (
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie
                  data={severity}
                  dataKey="count"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  outerRadius={95}
                  label={({ name, percent }) =>
                    `${name} ${(percent * 100).toFixed(0)}%`
                  }
                >
                  {severity.map((item, index) => (
                    <Cell key={item.name} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip content={<DistributionTooltip />} />
              </PieChart>
            </ResponsiveContainer>
          ) : <EmptyChart />}
        </ChartCard>

        <ChartCard title="Component distribution" subtitle="Frequently affected components">
          {components.length ? (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={components} layout="vertical" margin={{ left: 15, right: 20 }}>
                <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                <XAxis type="number" />
                <YAxis
                  type="category"
                  dataKey="name"
                  width={105}
                  tick={{ fontSize: 10 }}
                />
                <Tooltip />
                <Bar dataKey="count" fill="#81745f" radius={[0, 5, 5, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : <EmptyChart />}
        </ChartCard>
      </div>

      <div className="analytics-section-heading">
        <div>
          <h2>Error and root cause analysis</h2>
          <p>Recurring exceptions and identified root cause hypotheses.</p>
        </div>
      </div>

      <div className="analytics-chart-grid">
        <ChartCard title="Error patterns" subtitle="Detected exception types">
          {errors.length ? (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={errors}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="exception_type" tick={{ fontSize: 9 }} interval={0} />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" fill="#9b7860" radius={[5, 5, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : <EmptyChart />}
        </ChartCard>

        <ChartCard title="Root cause patterns" subtitle="Frequency of agent-generated hypotheses">
          {rootCauses.length ? (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={rootCauses} layout="vertical" margin={{ left: 15, right: 15 }}>
                <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                <XAxis type="number" allowDecimals={false} />
                <YAxis
                  type="category"
                  dataKey="category"
                  width={125}
                  tick={{ fontSize: 9 }}
                />
                <Tooltip />
                <Bar dataKey="count" fill="#718466" radius={[0, 5, 5, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : <EmptyChart />}
        </ChartCard>
      </div>

      <ChartCard
        title="Monthly defect trends"
        subtitle="Historical and submitted bug records by month"
      >
        {trends.length ? (
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={trends}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="period" tick={{ fontSize: 9 }} />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Legend />
              <Line
                type="monotone"
                dataKey="count"
                name="Bug count"
                stroke="#718466"
                strokeWidth={2}
                dot={false}
              />
            </LineChart>
          </ResponsiveContainer>
        ) : <EmptyChart />}
      </ChartCard>

      <div className="analytics-section-heading">
        <div>
          <h2>Remediation insights</h2>
          <p>Recommendations produced by the diagnosis pipeline.</p>
        </div>
      </div>

      <ChartCard
        title="Remediation patterns"
        subtitle={`${remediationData.total_recommendations ?? 0} recommendations recorded`}
      >
        {remediationItems.length ? (
          <div className="analytics-list">
            {remediationItems.map((item, index) => (
              <article key={item.component || item.title || index}>
                <div>
                  <strong>{item.component || item.title || "Recommendation"}</strong>
                  <span>
                    {item.recommendation_count ?? item.count ?? 0} recommendations
                  </span>
                </div>
                {item.examples?.length > 0 && (
                  <ul>
                    {item.examples.slice(0, 4).map((example, i) => (
                      <li key={i}>
                        {typeof example === "string"
                          ? example
                          : example.title || example.recommendation || JSON.stringify(example)}
                      </li>
                    ))}
                  </ul>
                )}
              </article>
            ))}
          </div>
        ) : (
          <EmptyChart message="No remediation recommendations available for these filters." />
        )}
      </ChartCard>

      <div className="analytics-section-heading">
        <div>
          <h2>Semantic bug clusters</h2>
          <p>
            Similarity-based groups identified using sentence embeddings
            and DBSCAN clustering.
          </p>
        </div>
      </div>

      <div className="cluster-summary">
        <div>
          <span>Bugs clustered</span>
          <strong>{clustersData.total_bugs_clustered ?? 0}</strong>
        </div>
        <div>
          <span>Identified clusters</span>
          <strong>{clustersData.total_clusters ?? clusters.length}</strong>
        </div>
        <div>
          <span>Algorithm</span>
          <strong>{clustersData.algorithm || "DBSCAN"}</strong>
        </div>
      </div>

      {clusters.length ? (
        <div className="cluster-grid">
          {clusters.map(cluster => (
            <article className="cluster-card" key={cluster.cluster_id}>
              <div className="cluster-card-heading">
                <span>{cluster.cluster_id}</span>
                <strong>{cluster.bug_count} bugs</strong>
              </div>
              <h3>{cluster.label}</h3>

              <p>
                Components: {(cluster.common_components || []).join(", ") || "Not identified"}
              </p>

              <p>
                Exceptions: {(cluster.common_exceptions || []).join(", ") || "Not identified"}
              </p>

              <div className="cluster-sources">
                {Object.entries(cluster.source_breakdown || {}).map(([key, value]) => (
                  <span key={key}>{key}: {value}</span>
                ))}
              </div>

              {cluster.representative_bugs?.length > 0 && (
                <details>
                  <summary>Representative bugs</summary>
                  <ul>
                    {cluster.representative_bugs.map((bug, index) => (
                      <li key={index}>
                        {bug.title || bug.summary || bug.bug_id || "Bug record"}
                      </li>
                    ))}
                  </ul>
                </details>
              )}
            </article>
          ))}
        </div>
      ) : (
        <EmptyChart message="No semantic clusters available for these filters." />
      )}

      <p className="analytics-disclaimer">
        Analytics represent patterns in the available submitted and historical
        records. Semantic clusters indicate similarity, not confirmed common
        root causes. Historical records and repeated test submissions should
        be interpreted in their dataset context.
      </p>
    </section>
  );
}
