import React, { useState, useEffect } from "react";
import { api } from "../api";

export default function Settings() {
  const [settings, setSettings] = useState(null);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(false);
  const [success, setSuccess] = useState(null);

  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    setLoading(true);
    try {
      const data = await api.getSettings();
      setSettings(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleModeToggle = async () => {
    if (!settings) return;
    const newMode = settings.enforcement_mode === "ENFORCE" ? "MONITOR" : "ENFORCE";
    await handleSave("enforcement_mode", newMode);
  };

  const handleSave = async (key, val) => {
    setUpdating(true);
    setSuccess(null);
    try {
      await api.updateSetting(key, String(val));
      setSettings(prev => ({ ...prev, [key]: String(val) }));
      setSuccess(`Setting updated: ${key} = ${val}`);
    } catch (err) {
      alert(err.message);
    } finally {
      setUpdating(false);
    }
  };

  if (loading || !settings) {
    return (
      <div style={{ display: "flex", justifyContent: "center", alignItems: "center", height: "60vh" }}>
        <div style={{ color: "var(--accent-cyan)", fontSize: "1.25rem" }}>Loading system configuration...</div>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Policy & Settings</h1>
        <p className="page-subtitle">Configure enforcement modes, threat weights, risk levels, and API connectors.</p>
      </div>

      {success && <div style={{ color: "var(--color-safe)", marginBottom: "1rem", fontWeight: "600" }}>{success}</div>}

      <div className="grid-details">
        {/* Main Settings Panel */}
        <div className="card">
          <div className="card-title">Enforcement Mode Policy</div>
          
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "1rem 0", borderBottom: "1px solid var(--border-color)" }}>
            <div>
              <h4 style={{ color: "var(--text-primary)" }}>Active Mode: {settings.enforcement_mode}</h4>
              <p style={{ color: "var(--text-secondary)", fontSize: "0.85rem", marginTop: "0.25rem" }}>
                {settings.enforcement_mode === "ENFORCE" 
                  ? "HIGH/CRITICAL exfiltration risks are HELD and blocked from release." 
                  : "Monitor only. Flags leaks without holding outputs."}
              </p>
            </div>
            
            <label className="switch">
              <input 
                type="checkbox" 
                checked={settings.enforcement_mode === "ENFORCE"} 
                onChange={handleModeToggle}
                disabled={updating}
              />
              <span className="slider"></span>
            </label>
          </div>

          <div style={{ marginTop: "2rem" }}>
            <div className="card-title">Risk Calculation Thresholds</div>
            
            <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem", marginTop: "1rem" }}>
              <div>
                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "0.5rem" }}>
                  <span className="form-label">Low Risk Threshold</span>
                  <span style={{ fontFamily: "var(--font-mono)", fontWeight: "700" }}>{settings.threshold_low}</span>
                </div>
                <input 
                  type="range" 
                  min="0.10" 
                  max="0.90" 
                  step="0.05"
                  style={{ width: "100%" }} 
                  value={settings.threshold_low}
                  onChange={(e) => handleSave("threshold_low", e.target.value)}
                  disabled={updating}
                />
              </div>

              <div>
                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "0.5rem" }}>
                  <span className="form-label">Medium Risk Threshold</span>
                  <span style={{ fontFamily: "var(--font-mono)", fontWeight: "700" }}>{settings.threshold_medium}</span>
                </div>
                <input 
                  type="range" 
                  min="0.20" 
                  max="0.95" 
                  step="0.05"
                  style={{ width: "100%" }} 
                  value={settings.threshold_medium}
                  onChange={(e) => handleSave("threshold_medium", e.target.value)}
                  disabled={updating}
                />
              </div>

              <div>
                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "0.5rem" }}>
                  <span className="form-label">High Risk Threshold</span>
                  <span style={{ fontFamily: "var(--font-mono)", fontWeight: "700" }}>{settings.threshold_high}</span>
                </div>
                <input 
                  type="range" 
                  min="0.30" 
                  max="0.99" 
                  step="0.05"
                  style={{ width: "100%" }} 
                  value={settings.threshold_high}
                  onChange={(e) => handleSave("threshold_high", e.target.value)}
                  disabled={updating}
                />
              </div>

              <div>
                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "0.5rem" }}>
                  <span className="form-label">Critical Risk Threshold</span>
                  <span style={{ fontFamily: "var(--font-mono)", fontWeight: "700" }}>{settings.threshold_critical}</span>
                </div>
                <input 
                  type="range" 
                  min="0.40" 
                  max="0.99" 
                  step="0.05"
                  style={{ width: "100%" }} 
                  value={settings.threshold_critical}
                  onChange={(e) => handleSave("threshold_critical", e.target.value)}
                  disabled={updating}
                />
              </div>
            </div>
          </div>
        </div>

        {/* LLM Status Panel */}
        <div className="card">
          <div className="card-title">LLM Factual Verifier status</div>
          <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
            <div>
              <span className="form-label">OpenAI API Connection</span>
              <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", marginTop: "0.5rem" }}>
                <span className={`status-indicator ${settings.openai_configured === "true" ? "" : "critical"}`} style={{ animation: "none", backgroundColor: settings.openai_configured === "true" ? "var(--color-safe)" : "var(--color-high)", boxShadow: "none" }}></span>
                <span style={{ fontWeight: "700" }}>
                  {settings.openai_configured === "true" ? "CONFIGURED (ACTIVE)" : "NOT CONFIGURED (FALLBACK ACTIVE)"}
                </span>
              </div>
            </div>

            <p style={{ color: "var(--text-secondary)", fontSize: "0.85rem" }}>
              To activate LLM factual overlap verification, set the <code style={{ fontFamily: "var(--font-mono)", color: "var(--accent-cyan)" }}>OPENAI_API_KEY</code> environment variable in your backend <code style={{ fontFamily: "var(--font-mono)" }}>.env</code> file.
            </p>
            <p style={{ color: "var(--text-secondary)", fontSize: "0.85rem" }}>
              When not configured, the detector automatically falls back to the high-performance local entity & regex matcher. This ensures 100% functionality without requiring external APIs.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
