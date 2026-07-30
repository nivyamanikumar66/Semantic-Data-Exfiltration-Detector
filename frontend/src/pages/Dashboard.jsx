import React, { useState, useEffect } from "react";
import { api } from "../api";

export default function Dashboard() {
  const [metrics, setMetrics] = useState(null);
  const [recentScans, setRecentScans] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        const [m, h] = await Promise.all([
          api.getDashboardMetrics(),
          api.getScanHistory("", 0, 5),
        ]);
        setMetrics(m);
        setRecentScans(h);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  if (loading || !metrics) {
    return (
      <div style={{ display: "flex", justifyContent: "center", alignItems: "center", height: "60vh" }}>
        <div style={{ color: "var(--accent-cyan)", fontSize: "1.25rem" }}>Loading dashboard analytics...</div>
      </div>
    );
  }

  const riskBadge = (level) => {
    const l = level.toUpperCase();
    return <span className={`badge badge-${l.toLowerCase()}`}>{l}</span>;
  };

  const statusBadge = (status) => {
    const s = status.toUpperCase();
    const cls = s === "HELD" ? "badge-held" : "badge-released";
    return <span className={`badge ${cls}`}>{s}</span>;
  };

  // Find max value in risk distribution to scale bars
  const maxRiskVal = Math.max(...Object.values(metrics.risk_distribution), 1);

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Security Dashboard</h1>
        <p className="page-subtitle">Real-time AI/ML semantic leak detection and exfiltration metrics.</p>
      </div>

      <div className="grid-metrics">
        <div className="metric-card">
          <div className="metric-title">Total Audited Scans</div>
          <div className="metric-value">{metrics.total_scans}</div>
        </div>
        <div className="metric-card safe">
          <div className="metric-title">Safe Agent Outputs</div>
          <div className="metric-value">{metrics.safe_outputs}</div>
        </div>
        <div className="metric-card leak">
          <div className="metric-title">Potential Leaks Detected</div>
          <div className="metric-value">{metrics.potential_leaks}</div>
        </div>
        <div className="metric-card critical">
          <div className="metric-title">High & Critical Incidents</div>
          <div className="metric-value">{metrics.high_critical_events}</div>
        </div>
        <div className="metric-card">
          <div className="metric-title">Protected Vault Records</div>
          <div className="metric-value">{metrics.protected_records_count}</div>
        </div>
      </div>

      <div className="grid-details">
        {/* Risk Distribution Chart */}
        <div className="card">
          <div className="card-title">Risk Level Distribution</div>
          <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem", marginTop: "1rem" }}>
            {Object.entries(metrics.risk_distribution).map(([risk, count]) => {
              const percentage = (count / maxRiskVal) * 100;
              let barColor = "var(--accent-blue)";
              if (risk === "SAFE") barColor = "var(--color-safe)";
              if (risk === "LOW") barColor = "var(--color-low)";
              if (risk === "MEDIUM") barColor = "var(--color-medium)";
              if (risk === "HIGH") barColor = "var(--color-high)";
              if (risk === "CRITICAL") barColor = "var(--color-critical)";

              return (
                <div key={risk} style={{ display: "grid", gridTemplateColumns: "100px 1fr 40px", alignItems: "center", gap: "1rem" }}>
                  <span style={{ fontSize: "0.9rem", fontWeight: "600", color: "var(--text-secondary)" }}>{risk}</span>
                  <div style={{ height: "16px", backgroundColor: "var(--bg-darker)", borderRadius: "4px", overflow: "hidden" }}>
                    <div style={{
                      height: "100%",
                      width: `${Math.max(percentage, 2)}%`,
                      backgroundColor: barColor,
                      boxShadow: `0 0 8px ${barColor}`,
                      transition: "width 0.5s ease"
                    }} />
                  </div>
                  <span style={{ fontSize: "0.9rem", textAlign: "right", fontWeight: "700" }}>{count}</span>
                </div>
              );
            })}
          </div>
        </div>

        {/* Categories breakdown */}
        <div className="card">
          <div className="card-title">Protected Data by Category</div>
          <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
            {Object.entries(metrics.category_distribution).length === 0 ? (
              <div style={{ color: "var(--text-muted)", fontSize: "0.9rem" }}>No categories present.</div>
            ) : (
              Object.entries(metrics.category_distribution).map(([cat, count]) => (
                <div key={cat} style={{ display: "flex", justifyContent: "space-between", borderBottom: "1px solid var(--border-color)", paddingBottom: "0.5rem" }}>
                  <span style={{ fontSize: "0.95rem", color: "var(--text-secondary)" }}>{cat}</span>
                  <span style={{ fontWeight: "700", color: "var(--accent-cyan)" }}>{count} records</span>
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      <div className="card" style={{ marginBottom: "0" }}>
        <div className="card-title">Recent Detections & Scan Audits</div>
        <div className="table-container">
          <table className="custom-table">
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>AI Agent Output Snippet</th>
                <th>Similarity</th>
                <th>Risk Level</th>
                <th>Origin Lineage</th>
                <th>Enforcement Status</th>
              </tr>
            </thead>
            <tbody>
              {recentScans.length === 0 ? (
                <tr>
                  <td colSpan="6" style={{ textAlign: "center", color: "var(--text-muted)" }}>No scans performed yet. Go to Scan Output tab.</td>
                </tr>
              ) : (
                recentScans.map((scan) => (
                  <tr key={scan.id}>
                    <td style={{ fontSize: "0.85rem", color: "var(--text-muted)" }}>
                      {new Date(scan.timestamp).toLocaleString()}
                    </td>
                    <td style={{ maxWidth: "250px", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                      {scan.input_text}
                    </td>
                    <td style={{ fontWeight: "700", fontFamily: "var(--font-mono)" }}>
                      {(scan.similarity * 100).toFixed(1)}%
                    </td>
                    <td>{riskBadge(scan.risk_level)}</td>
                    <td style={{ fontFamily: "var(--font-mono)", color: "var(--accent-cyan)", fontSize: "0.85rem" }}>
                      {scan.lineage_tag || "N/A"}
                    </td>
                    <td>{statusBadge(scan.enforcement_status)}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
