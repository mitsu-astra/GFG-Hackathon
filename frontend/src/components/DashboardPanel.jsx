import React from "react";
import ChartRenderer from "./ChartRenderer";
import "./DashboardPanel.css";

export default function DashboardPanel({ charts }) {
  if (!charts || charts.length === 0) {
    return (
      <div className="dashboard-panel">
        <div className="no-data">No charts yet. Ask a question to get started!</div>
      </div>
    );
  }

  return (
    <div className="dashboard-panel">
      <div className="dashboard-grid">
        {charts.map((chart, idx) => (
          <div className="chart-card" key={idx}>
            <div className="chart-card-header">
              <h3>{chart.title || `Chart ${idx + 1}`}</h3>
              <span className="chart-type-badge">{chart.type}</span>
            </div>
            <ChartRenderer chart={chart} />
          </div>
        ))}
      </div>
    </div>
  );
}
