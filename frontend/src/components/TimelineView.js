import React from "react";

export default function TimelineView({ timeline }) {
  if (!timeline || timeline.length === 0) {
    return null;
  }

  return (
    <div style={{ marginTop: "20px" }}>
      <h3>Execution Timeline</h3>

      <table border="1" cellPadding="8" style={{ borderCollapse: "collapse" }}>
        <thead>
          <tr>
            <th>Step</th>
            <th>Transaction</th>
            <th>Action</th>
            <th>Key</th>
            <th>Value</th>
          </tr>
        </thead>

        <tbody>
          {timeline.map((row, index) => (
            <tr key={index}>
              <td>{row.step}</td>
              <td>T{row.tid}</td>
              <td>{row.action.toUpperCase()}</td>
              <td>{row.key}</td>
              <td>{row.value === null ? "null" : row.value}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
