import React from "react";

export default function Sidebar({ activeTab, setActiveTab }) {
  const menuItems = [
    { id: "dashboard", label: "Dashboard" },
    { id: "scan", label: "Scan Output" },
    { id: "vault", label: "Protected Vault" },
    { id: "history", label: "Scan History" },
    { id: "evaluation", label: "Evaluation" },
    { id: "audit", label: "Audit Logs" },
    { id: "settings", label: "Settings" }
  ];

  return (
    <div className="sidebar">
      <div className="logo-container">
        <div className="logo-icon">S</div>
        <div className="logo-title">ExfilDetector</div>
      </div>

      <nav className="nav-links">
        {menuItems.map((item) => (
          <div
            key={item.id}
            className={`nav-item ${activeTab === item.id ? "active" : ""}`}
            onClick={() => setActiveTab(item.id)}
          >
            {item.label}
          </div>
        ))}
      </nav>

      <div className="sidebar-footer">
        <div className="system-status">
          <div className="status-indicator"></div>
          <span>System Protected</span>
        </div>
      </div>
    </div>
  );
}
