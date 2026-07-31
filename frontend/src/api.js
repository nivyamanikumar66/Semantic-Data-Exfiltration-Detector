const API_BASE_URL = "http://localhost:8000";

export const api = {
  // Dashboard
  getDashboardMetrics: async () => {
    const res = await fetch(`${API_BASE_URL}/dashboard/metrics`);
    if (!res.ok) throw new Error("Failed to load dashboard metrics");
    return res.json();
  },

  // Scan
  scanOutput: async (inputText) => {
    const res = await fetch(`${API_BASE_URL}/scan/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ input_text: inputText }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || "Scan failed");
    }

    return res.json();
  },

  getScanHistory: async (riskLevel = "", skip = 0, limit = 100) => {
    const params = new URLSearchParams();

    if (riskLevel) {
      params.set("risk_level", riskLevel);
    }

    params.set("skip", String(skip));
    params.set("limit", String(limit));

    const url = `${API_BASE_URL}/scan/history?${params.toString()}`;

    const res = await fetch(url);

    if (!res.ok) {
      throw new Error("Failed to load scan history");
    }

    return res.json();
  },

  // Vault
  getVault: async () => {
    const res = await fetch(`${API_BASE_URL}/vault/`);

    if (!res.ok) {
      throw new Error("Failed to load protected vault");
    }

    return res.json();
  },

  // PDF Upload + Text Extraction
  uploadVaultPdf: async (file) => {
    const formData = new FormData();

    formData.append("file", file);

    const res = await fetch(
      `${API_BASE_URL}/vault/extract-pdf`,
      {
        method: "POST",
        body: formData,
      }
    );

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));

      throw new Error(
        err.detail || "Failed to extract PDF"
      );
    }

    return res.json();
  },

  createVaultRecord: async (record) => {
    const res = await fetch(`${API_BASE_URL}/vault/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(record),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));

      throw new Error(
        err.detail || "Failed to create vault record"
      );
    }

    return res.json();
  },

  updateVaultRecord: async (id, record) => {
    const res = await fetch(
      `${API_BASE_URL}/vault/${id}`,
      {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(record),
      }
    );

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));

      throw new Error(
        err.detail || "Failed to update vault record"
      );
    }

    return res.json();
  },

  deleteVaultRecord: async (id) => {
    const res = await fetch(
      `${API_BASE_URL}/vault/${id}`,
      {
        method: "DELETE",
      }
    );

    if (!res.ok) {
      throw new Error("Failed to delete vault record");
    }

    return true;
  },

  // Audit Logs
  getAuditLogs: async () => {
    const res = await fetch(
      `${API_BASE_URL}/audit/logs`
    );

    if (!res.ok) {
      throw new Error("Failed to load audit logs");
    }

    return res.json();
  },

  // Evaluation
  runEvaluation: async () => {
    const res = await fetch(
      `${API_BASE_URL}/evaluation/run`,
      {
        method: "POST",
      }
    );

    if (!res.ok) {
      throw new Error("Failed to run evaluation suite");
    }

    return res.json();
  },

  // Settings
  getSettings: async () => {
    const res = await fetch(
      `${API_BASE_URL}/settings/`
    );

    if (!res.ok) {
      throw new Error("Failed to load settings");
    }

    return res.json();
  },

  updateSetting: async (key, value) => {
    const res = await fetch(
      `${API_BASE_URL}/settings/${key}`,
      {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ value }),
      }
    );

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));

      throw new Error(
        err.detail || "Failed to update setting"
      );
    }

    return res.json();
  },
};