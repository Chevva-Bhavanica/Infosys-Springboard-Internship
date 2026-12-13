
const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

async function parseResponse(response) {
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const detail = data.detail;
    throw new Error(
      Array.isArray(detail)
        ? detail.map(x => x.msg).join(", ")
        : detail || "Request failed."
    );
  }

  return data;
}

export async function submitBug(form) {
  const body = new FormData();

  for (const key of [
    "title",
    "project_name",
    "programming_language",
    "severity",
    "description",
    "stack_trace",
    "error_logs"
  ]) {
    body.append(key, form[key] || "");
  }

  for (const file of form.files) {
    body.append("files", file);
  }

  return parseResponse(
    await fetch(`${API_BASE}/bugs`, {
      method: "POST",
      body
    })
  );
}

export async function fetchBugs() {
  return parseResponse(
    await fetch(`${API_BASE}/bugs?limit=20`)
  );
}

// M4.1: Analytics API functions

function buildAnalyticsQuery(filters = {}) {
  const params = new URLSearchParams();

  Object.entries(filters).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      params.set(key, value);
    }
  });

  const query = params.toString();
  return query ? `?${query}` : "";
}

async function fetchAnalytics(endpoint, filters = {}) {
  const query = buildAnalyticsQuery(filters);

  return parseResponse(
    await fetch(`${API_BASE}/analytics/${endpoint}${query}`)
  );
}

export async function fetchAnalyticsOverview(filters = {}) {
  return fetchAnalytics("overview", filters);
}

export async function fetchSeverityAnalytics(filters = {}) {
  return fetchAnalytics("severity", filters);
}

export async function fetchComponentAnalytics(filters = {}) {
  return fetchAnalytics("components", filters);
}

export async function fetchErrorAnalytics(filters = {}) {
  return fetchAnalytics("errors", filters);
}

export async function fetchRootCauseAnalytics(filters = {}) {
  return fetchAnalytics("root-causes", filters);
}

export async function fetchRemediationAnalytics(filters = {}) {
  return fetchAnalytics("remediation", filters);
}

export async function fetchTrendAnalytics(filters = {}) {
  return fetchAnalytics("trends", {
    interval: "month",
    ...filters
  });
}

export async function fetchClusterAnalytics(filters = {}) {
  return fetchAnalytics("clusters", {
    eps: 0.3,
    min_samples: 2,
    ...filters
  });
}

export async function fetchAllAnalytics(filters = {}) {
  const results = await Promise.all([
    fetchAnalyticsOverview(filters),
    fetchSeverityAnalytics(filters),
    fetchComponentAnalytics(filters),
    fetchErrorAnalytics(filters),
    fetchRootCauseAnalytics(filters),
    fetchRemediationAnalytics(filters),
    fetchTrendAnalytics(filters),
    fetchClusterAnalytics(filters)
  ]);

  return {
    overview: results[0],
    severity: results[1],
    components: results[2],
    errors: results[3],
    rootCauses: results[4],
    remediation: results[5],
    trends: results[6],
    clusters: results[7]
  };
}
