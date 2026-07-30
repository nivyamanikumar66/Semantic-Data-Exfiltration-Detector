import React, { useState, useEffect } from "react";
import { api } from "../api";

export default function ProtectedVault() {
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);

  // Form State
  const [editId, setEditId] = useState(null);
  const [title, setTitle] = useState("");
  const [fullText, setFullText] = useState("");
  const [category, setCategory] = useState("Project");
  const [sensitivity, setSensitivity] = useState("HIGH");
  const [lineageTag, setLineageTag] = useState("");

  const categories = ["Project", "Employee", "Financial", "Customer", "Medical", "Security", "Other"];
  const sensitivities = ["LOW", "MEDIUM", "HIGH", "CRITICAL"];

  useEffect(() => {
    loadRecords();
  }, []);

  const loadRecords = async () => {
    setLoading(true);
    try {
      const data = await api.getVault();
      setRecords(data);
    } catch (err) {
      setError("Failed to load records from vault.");
    } finally {
      setLoading(false);
    }
  };

  const clearForm = () => {
    setEditId(null);
    setTitle("");
    setFullText("");
    setCategory("Project");
    setSensitivity("HIGH");
    setLineageTag("");
  };

  const handleEdit = (record) => {
    setEditId(record.id);
    setTitle(record.title);
    setFullText(record.full_text);
    setCategory(record.category);
    setSensitivity(record.sensitivity);
    setLineageTag(record.lineage_tag);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);

    const payload = {
      title,
      full_text: fullText,
      category,
      sensitivity,
      lineage_tag: lineageTag
    };

    try {
      if (editId) {
        await api.updateVaultRecord(editId, payload);
        setSuccess("Protected record updated successfully!");
      } else {
        await api.createVaultRecord(payload);
        setSuccess("Protected record created successfully and embedding cached!");
      }
      clearForm();
      loadRecords();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Are you sure you want to delete this protected record? This will also purge its cached embedding.")) return;
    setError(null);
    setSuccess(null);
    try {
      await api.deleteVaultRecord(id);
      setSuccess("Record removed from vault.");
      loadRecords();
    } catch (err) {
      setError("Failed to delete record.");
    }
  };

  const sensitivityBadge = (level) => {
    const l = level.toUpperCase();
    return <span className={`badge badge-${l.toLowerCase()}`}>{l}</span>;
  };

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Protected Data Vault</h1>
        <p className="page-subtitle">Manage secure synthetic corporate assets. Embeddings are generated and cached on creation.</p>
      </div>

      {error && <div style={{ color: "var(--color-high)", marginBottom: "1rem", fontWeight: "600" }}>Error: {error}</div>}
      {success && <div style={{ color: "var(--color-safe)", marginBottom: "1rem", fontWeight: "600" }}>Success: {success}</div>}

      <div className="grid-details">
        {/* Form Card */}
        <div className="card">
          <div className="card-title">{editId ? "Edit Vault Record" : "Add Confidential Record"}</div>
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label className="form-label">Record Title</label>
              <input
                type="text"
                className="form-input"
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g. Project Phoenix Budget Fact"
              />
            </div>

            <div className="form-group">
              <label className="form-label">Confidential Core Text</label>
              <textarea
                className="form-textarea"
                required
                value={fullText}
                onChange={(e) => setFullText(e.target.value)}
                placeholder="e.g. Project Phoenix has a confidential budget of $8 million."
              />
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem" }}>
              <div className="form-group">
                <label className="form-label">Category</label>
                <select className="form-select" value={category} onChange={(e) => setCategory(e.target.value)}>
                  {categories.map((c) => <option key={c} value={c}>{c}</option>)}
                </select>
              </div>

              <div className="form-group">
                <label className="form-label">Sensitivity</label>
                <select className="form-select" value={sensitivity} onChange={(e) => setSensitivity(e.target.value)}>
                  {sensitivities.map((s) => <option key={s} value={s}>{s}</option>)}
                </select>
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Lineage Tag (Unique Identifier)</label>
              <input
                type="text"
                className="form-input"
                required
                value={lineageTag}
                onChange={(e) => setLineageTag(e.target.value)}
                placeholder="e.g. PRJ-PHX-001"
              />
            </div>

            <div style={{ display: "flex", gap: "1rem", marginTop: "1.5rem" }}>
              <button type="submit" className="btn btn-primary" style={{ flexGrow: 1 }}>
                {editId ? "Update Record" : "Save & Generate Embedding"}
              </button>
              {editId && (
                <button type="button" className="btn btn-secondary" onClick={clearForm}>
                  Cancel
                </button>
              )}
            </div>
          </form>
        </div>

        {/* Info Box */}
        <div className="card">
          <div className="card-title">Vault Information</div>
          <div style={{ display: "flex", flexDirection: "column", gap: "1rem", fontSize: "0.9rem", color: "var(--text-secondary)" }}>
            <p>Every record saved here represents corporate intellectual property or classified data.</p>
            <p>When you submit a record, the system immediately runs it through `sentence-transformers/all-MiniLM-L6-v2` locally to output a 384-dimensional vector, which is cached alongside the record.</p>
            <p>Deletion of a record purges all associated vector memory cache instantly.</p>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-title">Vault Inventory</div>
        {loading ? (
          <div style={{ color: "var(--accent-cyan)", textAlign: "center", padding: "2rem" }}>Loading vault inventory...</div>
        ) : records.length === 0 ? (
          <div style={{ color: "var(--text-muted)", textAlign: "center", padding: "2rem" }}>No records in the vault. Add one above.</div>
        ) : (
          <div className="table-container">
            <table className="custom-table">
              <thead>
                <tr>
                  <th>Lineage Tag</th>
                  <th>Title</th>
                  <th>Protected Content</th>
                  <th>Category</th>
                  <th>Sensitivity</th>
                  <th style={{ textAlign: "right" }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {records.map((rec) => (
                  <tr key={rec.id}>
                    <td style={{ fontFamily: "var(--font-mono)", fontWeight: "700", color: "var(--accent-cyan)" }}>
                      {rec.lineage_tag}
                    </td>
                    <td style={{ fontWeight: "600" }}>{rec.title}</td>
                    <td style={{ fontSize: "0.9rem", color: "var(--text-secondary)", maxWidth: "350px", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                      {rec.full_text}
                    </td>
                    <td>{rec.category}</td>
                    <td>{sensitivityBadge(rec.sensitivity)}</td>
                    <td style={{ textAlign: "right" }}>
                      <button
                        className="btn btn-secondary"
                        style={{ padding: "0.3rem 0.6rem", fontSize: "0.85rem", marginRight: "0.5rem" }}
                        onClick={() => handleEdit(rec)}
                      >
                        Edit
                      </button>
                      <button
                        className="btn btn-danger"
                        style={{ padding: "0.3rem 0.6rem", fontSize: "0.85rem" }}
                        onClick={() => handleDelete(rec.id)}
                      >
                        Delete
                      </button>
                    </td>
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
