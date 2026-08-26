const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export async function fetchAllReports() {
  const response = await fetch(`${API_BASE_URL}/reports`);
  if (!response.ok) {
    throw new Error(`Failed to fetch reports (Status: ${response.status})`);
  }
  return response.json();
}

export async function fetchReportById(reportId) {
  const response = await fetch(`${API_BASE_URL}/reports/${reportId}`);
  if (!response.ok) {
    throw new Error(`Failed to fetch report ${reportId} (Status: ${response.status})`);
  }
  const data = await response.json();
  return data.report || data;
}

export async function submitReport(description, reportType = "Hazard Observation") {
  const response = await fetch(`${API_BASE_URL}/reports`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      description: description,
      report_type: reportType
    }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || `Server error (Status: ${response.status})`);
  }

  return response.json();
}
