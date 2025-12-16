export default function ResultsView({ results }) {
  return (
    <div>
      <h2>Results</h2>

      {/* LOGS */}
      <h3>Execution Logs</h3>
      {results.logs.length === 0 ? (
        <p>No logs available.</p>
      ) : (
        <pre>{JSON.stringify(results.logs, null, 2)}</pre>
      )}

      {/* DIRTY READS */}
      <h3>Dirty Reads</h3>
      {results.dirty_reads.length === 0 ? (
        <p>None</p>
      ) : (
        results.dirty_reads.map((d, i) => <p key={i}>{d}</p>)
      )}

      {/* LOST UPDATES */}
      <h3>Lost Updates</h3>
      {results.lost_updates.length === 0 ? (
        <p>None</p>
      ) : (
        results.lost_updates.map((l, i) => <p key={i}>{l}</p>)
      )}

      {/* ❌ REMOVE EVERYTHING BELOW THIS */}
      {/* No conflict descriptions here */}
      {/* No conflict serializability */}
      {/* No recoverability here */}
    </div>
  );
}
