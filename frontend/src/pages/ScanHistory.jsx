import React, { useState, useEffect } from "react";
import { api } from "../api";

export default function ScanHistory() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [riskFilter, setRiskFilter] = useState("");
  const [selectedScan, setSelectedScan] = useState(null);

  useEffect(() => {
    loadHistory();
  }, [riskFilter]);

  const loadHistory = async () => {
    setLoading(true);
    try {
      const data = await api.getScanHistory(riskFilter);
      setHistory(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const riskBadge = (level) => {
    const l = level.toUpperCase();
    return <span className={`badge badge-${l.toLowerCase()}`}>{l}</span>;
  };

  const statusBadge = (status) => {
    const s = status.toUpperCase();
    const cls = s === "HELD" ? "badge-held" : "badge-released";
    return <span className={`badge ${cls}`}>{s}</span>;
  };

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Scan History</h1>
        <p className="page-subtitle">Detailed audit records of all scanned texts and enforcement actions.</p>
      </div>

      <div className="card" style={{ padding: "1.5rem", marginBottom: "1.5rem" }}>
        <div style={{ display: "flex", gap: "1rem", alignItems: "center" }}>
          <span style={{ fontSize: "0.95rem", color: "var(--text-secondary)", fontWeight: "600" }}>Filter by Risk:</span>
          <select
            className="form-select"
            style={{ maxWidth: "200px" }}
            value={riskFilter}
            onChange={(e) => setRiskFilter(e.target.value)}
          >
            <option value="">ALL RISKS</option>
            <option value="SAFE">SAFE</option>
            <option value="LOW">LOW</option>
            <option value="MEDIUM">MEDIUM</option>
            <option value="HIGH">HIGH</option>
            <option value="CRITICAL">CRITICAL</option>
          </select>
        </div>
      </div>

      <div className="grid-details">
        {/* Table list */}
        <div className="card">
          <div className="card-title">Audit Log History</div>
          {loading ? (
            <div style={{ color: "var(--accent-cyan)", textAlign: "center", padding: "2rem" }}>Loading history...</div>
          ) : history.length === 0 ? (
            <div style={{ color: "var(--text-muted)", textAlign: "center", padding: "2rem" }}>No scan history matches this filter.</div>
          ) : (
            <div className="table-container">
              <table className="custom-table">
                <thead>
                  <tr>
                    <th>Timestamp</th>
                    <th>Risk</th>
                    <th>Similarity</th>
                    <th>Factual</th>
                    <th>Source Lineage</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {history.map((scan) => (
                    <tr
                      key={scan.id}
                      style={{ cursor: "pointer" }}
                      className={selectedScan?.id === scan.id ? "active" : ""}
                      onClick={() => setSelectedScan(scan)}
                    >
                      <td style={{ fontSize: "0.85rem", color: "var(--text-muted)" }}>
                        {new Date(scan.timestamp).toLocaleString()}
                      </td>
                      <td>{riskBadge(scan.risk_level)}</td>
                      <td style={{ fontFamily: "var(--font-mono)" }}>{(scan.similarity * 100).toFixed(0)}%</td>
                      <td style={{ color: scan.factual_overlap ? "var(--color-medium)" : "var(--color-safe)", fontWeight: "600" }}>
                        {scan.factual_overlap ? "YES" : "NO"}
                      </td>
                      <td style={{ fontFamily: "var(--font-mono)", fontSize: "0.85rem" }}>
                        {scan.lineage_tag || "-"}
                      </td>
                      <td>
                        <button
                          className="btn btn-secondary"
                          style={{ padding: "0.25rem 0.5rem", fontSize: "0.8rem" }}
                        >
                          View Details
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Selected Details Card */}
        <div className="card">
          <div className="card-title">Audit Record Details</div>
          {selectedScan ? (
            <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
              <div>
                <span className="form-label">Scan ID</span>
                <div style={{ fontFamily: "var(--font-mono)", color: "var(--accent-cyan)", fontWeight: "600" }}>
                  SCAN-{selectedScan.id}
                </div>
              </div>

              <div>
                <span className="form-label">Timestamp</span>
                <div style={{ fontSize: "0.95rem" }}>{new Date(selectedScan.timestamp).toLocaleString()}</div>
              </div>

              <div>
                <span className="form-label">Risk Rating</span>
                <div style={{ display: "flex", gap: "0.5rem", alignItems: "center" }}>
                  {riskBadge(selectedScan.risk_level)}
                  <span style={{ fontFamily: "var(--font-mono)", fontSize: "0.9rem", color: "var(--text-secondary)" }}>
                    (Score: {(selectedScan.risk_score * 100).toFixed(0)})
                  </span>
                </div>
              </div>

              <div>
                <span className="form-label">Enforcement</span>
                <div>{statusBadge(selectedScan.enforcement_status)}</div>
              </div>

              <div>
                <span className="form-label">Input Text Scanned</span>
                <div className="code-box" style={{ maxHeight: "150px", overflowY: "auto" }}>
                  {selectedScan.input_text}
                </div>
              </div>

              <div>
                <span className="form-label">Explanation</span>
                <p style={{ fontSize: "0.9rem", color: "var(--text-secondary)" }}>{selectedScan.explanation}</p>
              </div>

              {selectedScan.redacted_text && (
                <div>
                  <span className="form-label">Generated Redacted Output</span>
                  <div className="code-box" style={{ borderColor: "rgba(16, 185, 129, 0.3)", color: "var(--text-primary)" }}>
                    {selectedScan.redacted_text}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div style={{ textAlign: "center", color: "var(--text-muted)", padding: "4rem 0" }}>
              Select a scan audit from the list to review detailed decision analysis.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
