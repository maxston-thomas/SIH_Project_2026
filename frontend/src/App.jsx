import React, { useState, useEffect } from 'react';
import { fetchAllReports, fetchReportById, submitReport } from './api';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [reports, setReports] = useState([]);
  const [selectedReportId, setSelectedReportId] = useState(null);
  const [selectedReportDetail, setSelectedReportDetail] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Form State for Submit Report (Page 2)
  const [inputDescription, setInputDescription] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [submitResult, setSubmitResult] = useState(null);
  const [submitError, setSubmitError] = useState(null);

  // Search State for All Reports (Page 3)
  const [searchQuery, setSearchQuery] = useState('');

  // Load all reports from API
  const loadReports = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchAllReports();
      setReports(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.message || 'Failed to connect to backend API');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadReports();
  }, []);

  // Open Report Details (Page 4)
  const handleOpenDetail = async (reportId) => {
    setSelectedReportId(reportId);
    setActiveTab('detail');
    setLoading(true);
    setError(null);
    try {
      const detail = await fetchReportById(reportId);
      setSelectedReportDetail(detail);
    } catch (err) {
      setError(err.message || `Failed to load report ${reportId}`);
    } finally {
      setLoading(false);
    }
  };

  // Submit Safety Report
  const handleSubmitReport = async (e) => {
    e.preventDefault();
    if (!inputDescription.trim()) return;

    setSubmitting(true);
    setSubmitError(null);
    setSubmitResult(null);

    try {
      const res = await submitReport(inputDescription.trim());
      setSubmitResult(res.report || res);
      loadReports(); // Refresh dashboard metrics
    } catch (err) {
      setSubmitError(err.message || 'Report submission failed');
    } finally {
      setSubmitting(false);
    }
  };

  // Helper for frequency ranking
  const getFrequencyMap = (arr, key) => {
    const counts = {};
    arr.forEach(item => {
      const val = item[key];
      if (val && val !== 'Not specified') {
        counts[val] = (counts[val] || 0) + 1;
      }
    });
    return Object.entries(counts).sort((a, b) => b[1] - a[1]);
  };

  // Dashboard Metric Computations
  const totalCount = reports.length;
  const sifCount = reports.filter(r => r.sif_prediction === 1 || r.sif_potential === true).length;
  const nonSifCount = totalCount - sifCount;
  const sifPercentage = totalCount > 0 ? ((sifCount / totalCount) * 100).toFixed(1) : '0.0';

  const lsrFrequency = getFrequencyMap(reports, 'life_saving_rule');
  const activityFrequency = getFrequencyMap(reports, 'activity');
  const locationFrequency = getFrequencyMap(reports, 'location');
  const hazardFrequency = getFrequencyMap(reports, 'hazard');
  const barrierFailureFrequency = getFrequencyMap(reports, 'barrier_failure');

  // Search Filter
  const filteredReports = reports.filter(r => {
    const q = searchQuery.toLowerCase();
    return (
      (r.report_id && r.report_id.toLowerCase().includes(q)) ||
      (r.description && r.description.toLowerCase().includes(q)) ||
      (r.hazard && r.hazard.toLowerCase().includes(q)) ||
      (r.life_saving_rule && r.life_saving_rule.toLowerCase().includes(q))
    );
  });

  return (
    <div>
      {/* Professional HSE Header */}
      <header className="header">
        <h1>HSE Safety Intelligence Application</h1>
        <div style={{ fontSize: '13px', opacity: 0.9 }}>Operational Precursor & Risk Dashboard</div>
      </header>

      {/* Navigation Bar */}
      <nav className="nav-tabs">
        <button
          className={`nav-tab ${activeTab === 'dashboard' ? 'active' : ''}`}
          onClick={() => { setActiveTab('dashboard'); loadReports(); }}
        >
          Dashboard
        </button>
        <button
          className={`nav-tab ${activeTab === 'analyze' ? 'active' : ''}`}
          onClick={() => setActiveTab('analyze')}
        >
          Submit Safety Report
        </button>
        <button
          className={`nav-tab ${activeTab === 'reports' ? 'active' : ''}`}
          onClick={() => { setActiveTab('reports'); loadReports(); }}
        >
          All Reports ({reports.length})
        </button>
        {selectedReportId && (
          <button
            className={`nav-tab ${activeTab === 'detail' ? 'active' : ''}`}
            onClick={() => setActiveTab('detail')}
          >
            Report Details ({selectedReportId})
          </button>
        )}
      </nav>

      {/* Main Container */}
      <main className="container">
        {error && (
          <div className="panel" style={{ borderColor: '#fca5a5', backgroundColor: '#fef2f2', color: '#991b1b' }}>
            <strong>Connection Warning:</strong> {error}
          </div>
        )}

        {/* PAGE 1 — DASHBOARD */}
        {activeTab === 'dashboard' && (
          <div>
            {/* Decision-Useful Top Metrics */}
            <div className="metrics-grid">
              <div className="metric-card">
                <div className="metric-title">Total Reports</div>
                <div className="metric-value">{totalCount}</div>
              </div>
              <div className="metric-card">
                <div className="metric-title">SIF-Potential Reports</div>
                <div className="metric-value" style={{ color: '#b91c1c' }}>{sifCount}</div>
              </div>
              <div className="metric-card">
                <div className="metric-title">Non-SIF Reports</div>
                <div className="metric-value" style={{ color: '#15803d' }}>{nonSifCount}</div>
              </div>
              <div className="metric-card">
                <div className="metric-title">SIF-Precursor %</div>
                <div className="metric-value">{sifPercentage}%</div>
              </div>
            </div>

            <div className="grid-2">
              {/* 1. Life-Saving Rule Distribution */}
              <div className="panel">
                <h2 className="panel-title">1. Life-Saving Rule Distribution</h2>
                <table>
                  <thead>
                    <tr>
                      <th>Life-Saving Rule</th>
                      <th>Number of Reports</th>
                    </tr>
                  </thead>
                  <tbody>
                    {lsrFrequency.length > 0 ? (
                      lsrFrequency.map(([rule, count]) => (
                        <tr key={rule}>
                          <td><strong>{rule}</strong></td>
                          <td>{count}</td>
                        </tr>
                      ))
                    ) : (
                      <tr><td colSpan="2" style={{ color: '#6b7280' }}>No report data available</td></tr>
                    )}
                  </tbody>
                </table>
              </div>

              {/* Recurring Precursor Breakdown (2, 3, 4, 5) */}
              <div className="panel">
                <h2 className="panel-title">Recurring Precursor Patterns</h2>

                <h3 style={{ fontSize: '13px', color: '#4b5563', marginTop: '4px', marginBottom: '4px' }}>2. Recurring Activities</h3>
                <table>
                  <tbody>
                    {activityFrequency.slice(0, 3).map(([val, count]) => (
                      <tr key={val}><td>{val}</td><td style={{ width: '60px', fontWeight: 'bold' }}>{count}</td></tr>
                    ))}
                    {activityFrequency.length === 0 && <tr><td style={{ color: '#9ca3af' }}>No activities recorded</td></tr>}
                  </tbody>
                </table>

                <h3 style={{ fontSize: '13px', color: '#4b5563', marginTop: '12px', marginBottom: '4px' }}>3. Recurring Locations</h3>
                <table>
                  <tbody>
                    {locationFrequency.slice(0, 3).map(([val, count]) => (
                      <tr key={val}><td>{val}</td><td style={{ width: '60px', fontWeight: 'bold' }}>{count}</td></tr>
                    ))}
                    {locationFrequency.length === 0 && <tr><td style={{ color: '#9ca3af' }}>No locations recorded</td></tr>}
                  </tbody>
                </table>

                <h3 style={{ fontSize: '13px', color: '#4b5563', marginTop: '12px', marginBottom: '4px' }}>4. Recurring Hazards</h3>
                <table>
                  <tbody>
                    {hazardFrequency.slice(0, 3).map(([val, count]) => (
                      <tr key={val}><td>{val}</td><td style={{ width: '60px', fontWeight: 'bold' }}>{count}</td></tr>
                    ))}
                    {hazardFrequency.length === 0 && <tr><td style={{ color: '#9ca3af' }}>No hazards recorded</td></tr>}
                  </tbody>
                </table>

                <h3 style={{ fontSize: '13px', color: '#4b5563', marginTop: '12px', marginBottom: '4px' }}>5. Recurring Barrier Failures</h3>
                <table>
                  <tbody>
                    {barrierFailureFrequency.slice(0, 3).map(([val, count]) => (
                      <tr key={val}><td>{val}</td><td style={{ width: '60px', fontWeight: 'bold' }}>{count}</td></tr>
                    ))}
                    {barrierFailureFrequency.length === 0 && <tr><td style={{ color: '#9ca3af' }}>No barrier failures recorded</td></tr>}
                  </tbody>
                </table>
              </div>
            </div>

            {/* 6. Recent Reports Table */}
            <div className="panel">
              <h2 className="panel-title">6. Recent Reports</h2>
              <table>
                <thead>
                  <tr>
                    <th>Report ID</th>
                    <th>SIF Status</th>
                    <th>Hazard</th>
                    <th>Life-Saving Rule</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {reports.slice(0, 5).map(r => (
                    <tr key={r.report_id}>
                      <td><strong>{r.report_id}</strong></td>
                      <td>
                        {r.sif_prediction === 1 || r.sif_potential ? (
                          <span className="badge badge-sif">SIF POTENTIAL: YES</span>
                        ) : (
                          <span className="badge badge-non-sif">SIF POTENTIAL: NO</span>
                        )}
                      </td>
                      <td>{r.hazard || 'Not specified'}</td>
                      <td>{r.life_saving_rule || 'Not specified'}</td>
                      <td>
                        <button
                          style={{ padding: '4px 8px', fontSize: '12px', cursor: 'pointer' }}
                          onClick={() => handleOpenDetail(r.report_id)}
                        >
                          View Details
                        </button>
                      </td>
                    </tr>
                  ))}
                  {reports.length === 0 && (
                    <tr><td colSpan="5" style={{ textAlign: 'center', color: '#6b7280' }}>No safety reports recorded yet</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* PAGE 2 — SUBMIT / ANALYZE REPORT */}
        {activeTab === 'analyze' && (
          <div className="panel">
            <h2 className="panel-title">Submit Safety Report</h2>
            <form onSubmit={handleSubmitReport}>
              <label style={{ display: 'block', fontWeight: '600', marginBottom: '8px' }}>
                Safety Report Narrative:
              </label>
              <textarea
                value={inputDescription}
                onChange={(e) => setInputDescription(e.target.value)}
                placeholder="Enter safety incident description or hazard observation text..."
                required
              />
              <button
                type="submit"
                className="btn-primary"
                disabled={submitting || !inputDescription.trim()}
              >
                {submitting ? 'Processing Report...' : 'Submit Report'}
              </button>
            </form>

            {submitError && (
              <div style={{ marginTop: '16px', color: '#b91c1c', fontWeight: '600' }}>
                Error: {submitError}
              </div>
            )}

            {submitResult && (
              <div style={{ marginTop: '24px', paddingTop: '16px', borderTop: '2px solid #d0d7de' }}>
                <h3 style={{ fontSize: '16px', fontWeight: '700', marginBottom: '16px' }}>Report Analysis Summary</h3>
                
                <div className="details-grid">
                  <div className="details-label">SIF Potential:</div>
                  <div className="details-value">
                    {submitResult.sif_prediction === 1 || submitResult.sif_potential ? (
                      <span className="badge badge-sif">YES</span>
                    ) : (
                      <span className="badge badge-non-sif">NO</span>
                    )}
                  </div>

                  <div className="details-label">Activity:</div>
                  <div className="details-value">{submitResult.activity || 'Not specified'}</div>

                  <div className="details-label">Location:</div>
                  <div className="details-value">{submitResult.location || 'Not specified'}</div>

                  <div className="details-label">Hazard:</div>
                  <div className="details-value">{submitResult.hazard || 'Not specified'}</div>

                  <div className="details-label">Exposure:</div>
                  <div className="details-value">{submitResult.exposure || 'Not specified'}</div>

                  <div className="details-label">Barrier:</div>
                  <div className="details-value">{submitResult.barrier || 'Not specified'}</div>

                  <div className="details-label">Barrier Failure:</div>
                  <div className="details-value">{submitResult.barrier_failure || 'Not specified'}</div>

                  <div className="details-label">Root Cause:</div>
                  <div className="details-value">{submitResult.root_cause || 'Not specified'}</div>

                  <div className="details-label">Life-Saving Rule:</div>
                  <div className="details-value">
                    <strong>{submitResult.life_saving_rule || 'Not specified'}</strong>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* PAGE 3 — ALL REPORTS */}
        {activeTab === 'reports' && (
          <div className="panel">
            <h2 className="panel-title">Reports List</h2>

            <input
              type="text"
              className="search-input"
              placeholder="Search reports by ID, description, hazard, or LSR..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />

            <table>
              <thead>
                <tr>
                  <th>Report ID</th>
                  <th>Description</th>
                  <th>SIF Potential</th>
                  <th>Hazard</th>
                  <th>Life-Saving Rule</th>
                </tr>
              </thead>
              <tbody>
                {filteredReports.map(r => (
                  <tr
                    key={r.report_id}
                    style={{ cursor: 'pointer' }}
                    onClick={() => handleOpenDetail(r.report_id)}
                  >
                    <td><strong>{r.report_id}</strong></td>
                    <td style={{ maxWidth: '350px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                      {r.description}
                    </td>
                    <td>
                      {r.sif_prediction === 1 || r.sif_potential ? (
                        <span className="badge badge-sif">YES</span>
                      ) : (
                        <span className="badge badge-non-sif">NO</span>
                      )}
                    </td>
                    <td>{r.hazard || 'Not specified'}</td>
                    <td>{r.life_saving_rule || 'Not specified'}</td>
                  </tr>
                ))}
                {filteredReports.length === 0 && (
                  <tr><td colSpan="5" style={{ textAlign: 'center', color: '#6b7280' }}>No matching reports found</td></tr>
                )}
              </tbody>
            </table>
          </div>
        )}

        {/* PAGE 4 — REPORT DETAILS */}
        {activeTab === 'detail' && selectedReportDetail && (
          <div className="panel">
            <button
              onClick={() => setActiveTab('reports')}
              style={{ marginBottom: '16px', padding: '6px 12px', cursor: 'pointer' }}
            >
              &larr; Back to Reports List
            </button>

            <h2 className="panel-title">Report Details: {selectedReportDetail.report_id}</h2>

            {/* Section 1: Original Report */}
            <div style={{ marginBottom: '24px' }}>
              <h3 style={{ fontSize: '14px', fontWeight: '700', color: '#1e3a8a', marginBottom: '8px' }}>
                1. Original Report
              </h3>
              <div style={{ padding: '12px', backgroundColor: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '4px' }}>
                {selectedReportDetail.description}
              </div>
            </div>

            {/* Section 2: SIF Potential */}
            <div style={{ marginBottom: '24px' }}>
              <h3 style={{ fontSize: '14px', fontWeight: '700', color: '#1e3a8a', marginBottom: '8px' }}>
                2. SIF Potential
              </h3>
              <div className="details-grid">
                <div className="details-label">SIF Potential:</div>
                <div className="details-value">
                  {selectedReportDetail.sif_prediction === 1 || selectedReportDetail.sif_potential ? (
                    <span className="badge badge-sif">YES</span>
                  ) : (
                    <span className="badge badge-non-sif">NO</span>
                  )}
                </div>
              </div>
            </div>

            {/* Section 3: Safety Information */}
            <div style={{ marginBottom: '24px' }}>
              <h3 style={{ fontSize: '14px', fontWeight: '700', color: '#1e3a8a', marginBottom: '8px' }}>
                3. Safety Information
              </h3>
              <div className="details-grid">
                <div className="details-label">Activity:</div>
                <div className="details-value">{selectedReportDetail.activity || 'Not specified'}</div>
                <div className="details-label">Location:</div>
                <div className="details-value">{selectedReportDetail.location || 'Not specified'}</div>
                <div className="details-label">Hazard:</div>
                <div className="details-value">{selectedReportDetail.hazard || 'Not specified'}</div>
                <div className="details-label">Exposure:</div>
                <div className="details-value">{selectedReportDetail.exposure || 'Not specified'}</div>
                <div className="details-label">Barrier:</div>
                <div className="details-value">{selectedReportDetail.barrier || 'Not specified'}</div>
                <div className="details-label">Barrier Failure:</div>
                <div className="details-value">{selectedReportDetail.barrier_failure || 'Not specified'}</div>
                <div className="details-label">Root Cause:</div>
                <div className="details-value">{selectedReportDetail.root_cause || 'Not specified'}</div>
              </div>
            </div>

            {/* Section 4: Life-Saving Rule */}
            <div style={{ marginBottom: '24px' }}>
              <h3 style={{ fontSize: '14px', fontWeight: '700', color: '#1e3a8a', marginBottom: '8px' }}>
                4. Life-Saving Rule
              </h3>
              <div className="details-grid">
                <div className="details-label">Life-Saving Rule:</div>
                <div className="details-value">
                  <strong>{selectedReportDetail.life_saving_rule || 'Not specified'}</strong>
                </div>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
