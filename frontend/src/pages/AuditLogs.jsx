import React, { useState, useEffect } from "react";
import { api } from "../api";

export default function AuditLogs() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadLogs();
  }, []);

  const loadLogs = async () => {
    setLoading(true);
    try {
      const data = await api.getAuditLogs();
      setLogs(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const getEventBadge = (type) => {
    let style = { backgroundColor: "rgba(100, 116, 139, 0.15)", color: "var(--text-secondary)" };
    if (type.includes("CREATED")) {
      style = { backgroundColor: "rgba(16, 185, 129, 0.15)", color: "var(--color-safe)", border: "1px solid rgba(16, 185, 129, 0.3)" };
    } else if (type.includes("DELETED")) {
      style = { backgroundColor: "rgba(239, 68, 68, 0.15)", color: "var(--color-high)", border: "1px solid rgba(239, 68, 68, 0.3)" };
    } else if (type === "LEAK_DETECTED") {
      style = { backgroundColor: "rgba(245, 158, 11, 0.15)", color: "var(--color-medium)", border: "1px solid rgba(245, 158, 11, 0.3)" };
    } else if (type === "OUTPUT_HELD") {
      style = { backgroundColor: "rgba(127, 29, 29, 0.3)", color: "#f87171", border: "1px solid rgba(127, 29, 29, 0.6)" };
    } else if (type.includes("GENERATED")) {
      style = { backgroundColor: "rgba(6, 182, 212, 0.15)", color: "var(--accent-cyan)", border: "1px solid rgba(6, 182, 212, 0.3)" };
    }
    
    return (
      <span className="badge" style={{ ...style, fontSize: "0.8rem", padding: "0.2rem 0.6rem" }}>
        {type.replace("_", " ")}
      </span>
    );
  };

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Compliance Audit Logs</h1>
        <p className="page-subtitle">Historical log of security activities, system configurations, and policy enforcement.</p>
      </div>

      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1.5rem" }}>
          <div className="card-title">System Audit Log Trail</div>
          <button className="btn btn-secondary" onClick={loadLogs} style={{ padding: "0.5rem 1rem" }}>
            Refresh
          </button>
        </div>

        {loading ? (
          <div style={{ color: "var(--accent-cyan)", textAlign: "center", padding: "2rem" }}>Loading system trail...</div>
        ) : logs.length === 0 ? (
          <div style={{ color: "var(--text-muted)", textAlign: "center", padding: "2rem" }}>No compliance actions logged.</div>
        ) : (
          <div className="table-container">
            <table className="custom-table">
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>Event Type</th>
                  <th>Related ID</th>
                  <th>Description</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log.id}>
                    <td style={{ fontSize: "0.85rem", color: "var(--text-muted)", width: "200px" }}>
                      {new Date(log.timestamp).toLocaleString()}
                    </td>
                    <td style={{ width: "220px" }}>{getEventBadge(log.event_type)}</td>
                    <td style={{ fontFamily: "var(--font-mono)", fontSize: "0.85rem", color: "var(--text-secondary)", width: "120px" }}>
                      {log.related_id ? `#${log.related_id}` : "N/A"}
                    </td>
                    <td style={{ fontSize: "0.95rem" }}>{log.description}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
