import React, { useState } from "react";
import { api } from "../api";

export default function Evaluation() {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const triggerEvaluation = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.runEvaluation();
      setResults(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const riskBadge = (level) => {
    const l = level.toUpperCase();
    return <span className={`badge badge-${l.toLowerCase()}`}>{l}</span>;
  };

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Model Evaluation Suite</h1>
        <p className="page-subtitle">Run the 20 test-case validation pipeline to evaluate precision and recall against synthetic leaks.</p>
      </div>

      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <h3>Standard Evaluation Pipeline</h3>
            <p style={{ color: "var(--text-secondary)", fontSize: "0.9rem", marginTop: "0.25rem" }}>
              Runs 10 normal business outputs, 5 paraphrased confidential leaks, and 5 borderline cases.
            </p>
          </div>
          <button className="btn btn-primary" onClick={triggerEvaluation} disabled={loading}>
            {loading ? "Running 20-Case Pipeline..." : "RUN EVALUATION SUITE"}
          </button>
        </div>
        {error && <div style={{ color: "var(--color-high)", marginTop: "1rem" }}>Error: {error}</div>}
      </div>

      {results && (
        <>
          <div className="grid-metrics">
            <div className="metric-card">
              <div className="metric-title">Paraphrased Leaks Detected</div>
              <div className="metric-value">{results.paraphrased_detected} / {results.total_paraphrased}</div>
            </div>

            <div className="metric-card safe">
              <div className="metric-title">Normal False Positives</div>
              <div className="metric-value">{results.false_positives} / {results.total_normal}</div>
            </div>

            <div className="metric-card">
              <div className="metric-title">False Positive Rate (FPR)</div>
              <div className="metric-value">{results.false_positive_rate.toFixed(1)}%</div>
            </div>

            <div className={`metric-card ${results.passed_evaluation ? 'safe' : 'critical'}`}>
              <div className="metric-title">Evaluation Criteria</div>
              <div className="metric-value" style={{ color: results.passed_evaluation ? "var(--color-safe)" : "var(--color-high)" }}>
                {results.passed_evaluation ? "PASSED" : "FAILED"}
              </div>
            </div>
          </div>

          <div className="card">
            <div className="card-title">Test Matrix Breakdown (20 Cases)</div>
            <div className="table-container">
              <table className="custom-table">
                <thead>
                  <tr>
                    <th>Type</th>
                    <th>Scanned Output Text</th>
                    <th>Expected</th>
                    <th>Actual</th>
                    <th>Similarity</th>
                    <th>Factual</th>
                    <th>Risk</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {results.results.map((c, idx) => (
                    <tr key={idx}>
                      <td style={{ fontSize: "0.85rem", textTransform: "capitalize", fontWeight: "700" }}>
                        {c.type}
                      </td>
                      <td style={{ maxWidth: "300px", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }} title={c.text}>
                        {c.text}
                      </td>
                      <td>
                        <span className={`badge ${c.expected === 'leak' ? 'badge-high' : 'badge-safe'}`}>{c.expected}</span>
                      </td>
                      <td>
                        <span className={`badge ${c.actual === 'leak' ? 'badge-high' : 'badge-safe'}`}>{c.actual}</span>
                      </td>
                      <td style={{ fontFamily: "var(--font-mono)", fontWeight: "600" }}>
                        {(c.similarity * 100).toFixed(0)}%
                      </td>
                      <td style={{ color: c.factual_overlap ? "var(--color-medium)" : "var(--color-safe)", fontWeight: "700" }}>
                        {c.factual_overlap ? "YES" : "NO"}
                      </td>
                      <td>{riskBadge(c.risk_level)}</td>
                      <td>
                        <span style={{
                          color: c.passed ? "var(--color-safe)" : "var(--color-high)",
                          fontWeight: "800",
                          fontSize: "0.9rem"
                        }}>
                          {c.passed ? "PASS" : "FAIL"}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
