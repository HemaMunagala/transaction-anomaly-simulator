export default function FinalStateView({ results }) {
  const state = results.final_state || {};
  const writers = results.final_last_writer || {};
  const anomalies = results.final_state_anomalies || [];

  return (
    <div className="section-box">
      <h3>Final Database State</h3>

      <table className="table table-bordered">
        <thead>
          <tr>
            <th>Data Item</th>
            <th>Final Value</th>
            <th>Last Writer</th>
          </tr>
        </thead>
        <tbody>
          {Object.keys(state).length === 0 && (
            <tr><td colSpan="3">No committed writes in schedule.</td></tr>
          )}

          {Object.keys(state).map(key => (
            <tr key={key}>
              <td>{key}</td>
              <td>{state[key]}</td>
              <td>T{writers[key]}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <h4 style={{ marginTop: "20px" }}>State Anomalies</h4>
      {anomalies.length === 0 ? (
        <p>No anomalies in final state.</p>
      ) : (
        anomalies.map((a, i) => <p key={i} style={{ color: "red" }}>{a}</p>)
      )}
    </div>
  );
}
