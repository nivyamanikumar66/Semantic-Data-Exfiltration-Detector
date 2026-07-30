import React, { useState } from "react";
import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import ScanOutput from "./pages/ScanOutput";
import ProtectedVault from "./pages/ProtectedVault";
import ScanHistory from "./pages/ScanHistory";
import Evaluation from "./pages/Evaluation";
import AuditLogs from "./pages/AuditLogs";
import Settings from "./pages/Settings";

export default function App() {
  const [activeTab, setActiveTab] = useState("dashboard");

  const renderContent = () => {
    switch (activeTab) {
      case "dashboard":
        return <Dashboard />;
      case "scan":
        return <ScanOutput />;
      case "vault":
        return <ProtectedVault />;
      case "history":
        return <ScanHistory />;
      case "evaluation":
        return <Evaluation />;
      case "audit":
        return <AuditLogs />;
      case "settings":
        return <Settings />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <div className="app-container">
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />
      <main className="main-content">
        {renderContent()}
      </main>
    </div>
  );
}
