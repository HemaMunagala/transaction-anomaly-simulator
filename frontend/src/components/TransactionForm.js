import React, { useState } from "react";
import axios from "axios";
import TimelineView from "./TimelineView";
import ResultsView from "./ResultsView";
import ConflictGraph from "./ConflictGraph";
import FinalStateView from "./FinalStateView";

export default function TransactionForm() {
  const [transactions, setTransactions] = useState([
    { tid: 1, operations: [], action: "read", key: "", value: "" }
  ]);

  const [globalOrder, setGlobalOrder] = useState(1);
  const [results, setResults] = useState(null);
  const [activeTab, setActiveTab] = useState("input");

  // Add transaction
  const addTransaction = () => {
    setTransactions([
      ...transactions,
      { tid: transactions.length + 1, operations: [], action: "read", key: "", value: "" }
    ]);
  };

  // Delete transaction
  const deleteTransaction = (tid) => {
    setTransactions(transactions.filter(t => t.tid !== tid));
  };

  // Add read/write operation
  const addOperation = (tid) => {
    const updated = transactions.map(t => {
      if (t.tid === tid) {
        if (!t.key) {
          alert("Please enter a key!");
          return t;
        }

        let op = {
          action: t.action,
          key: t.key,
          value: t.action === "write" ? Number(t.value) : null,
          order: globalOrder
        };

        setGlobalOrder(prev => prev + 1);

        return {
          ...t,
          operations: [...t.operations, op],
          key: "",
          value: ""
        };
      }
      return t;
    });

    setTransactions(updated);
  };

  // Add commit/abort/rollback
  const addControlOp = (tid, type) => {
    const updated = transactions.map(t => {
      if (t.tid === tid) {
        const op = {
          action: type,
          key: null,
          value: null,
          order: globalOrder
        };
        setGlobalOrder(prev => prev + 1);
        return { ...t, operations: [...t.operations, op] };
      }
      return t;
    });

    setTransactions(updated);
  };

  // Delete operation
  const deleteOperation = (tid, index) => {
    setTransactions(transactions.map(t =>
      t.tid === tid
        ? { ...t, operations: t.operations.filter((_, i) => i !== index) }
        : t
    ));
  };

  // Edit operation
  const editOperation = (tid, index, field, value) => {
    setTransactions(transactions.map(t => {
      if (t.tid === tid) {
        const ops = [...t.operations];
        ops[index] = { ...ops[index], [field]: value };
        return { ...t, operations: ops };
      }
      return t;
    }));
  };

  // Reset
  const resetAll = () => {
    setTransactions([{ tid: 1, operations: [], action: "read", key: "", value: "" }]);
    setGlobalOrder(1);
    setResults(null);
    setActiveTab("input");
  };

  // Run simulation
  const simulate = async () => {
    const flatten = [];

    transactions.forEach(t => {
      t.operations.forEach(op => {
        flatten.push({ ...op, tid: t.tid });
      });
    });

    flatten.sort((a, b) => a.order - b.order);

    const response = await axios.post("http://localhost:8000/simulate", {
      schedule: flatten
    });

    setResults(response.data);
    setActiveTab("results");
  };

  return (
    <div className="container">
      <h2>Transaction Anomaly Simulator</h2>

      {/* TABS */}
      <div className="tab-bar">
        <button className={`tab-btn ${activeTab === "input" ? "active" : ""}`} onClick={() => setActiveTab("input")}>Input</button>
        <button className={`tab-btn ${activeTab === "timeline" ? "active" : ""}`} onClick={() => setActiveTab("timeline")} disabled={!results}>Timeline</button>
        <button className={`tab-btn ${activeTab === "graph" ? "active" : ""}`} onClick={() => setActiveTab("graph")} disabled={!results}>Graph</button>
        <button className={`tab-btn ${activeTab === "results" ? "active" : ""}`} onClick={() => setActiveTab("results")} disabled={!results}>Results</button>
        <button className={`tab-btn ${activeTab === "final" ? "active" : ""}`} onClick={() => setActiveTab("final")} disabled={!results}>Final State</button>
      </div>

      {/* INPUT TAB */}
      {activeTab === "input" && (
        <div>
          {transactions.map(t => (
            <div key={t.tid} className="transaction-card">
              <div style={{ display: "flex", justifyContent: "space-between" }}>
                <h3>Transaction {t.tid}</h3>
                <button className="btn btn-danger" onClick={() => deleteTransaction(t.tid)}>Delete</button>
              </div>

              {/* Read/write input row */}
              <div className="op-input-row">
                <select
                  value={t.action}
                  onChange={(e) =>
                    setTransactions(transactions.map(tx => tx.tid === t.tid ? { ...tx, action: e.target.value } : tx))
                  }
                >
                  <option value="read">READ</option>
                  <option value="write">WRITE</option>
                </select>

                <input
                  type="text"
                  placeholder="Key"
                  value={t.key}
                  onChange={(e) =>
                    setTransactions(transactions.map(tx => tx.tid === t.tid ? { ...tx, key: e.target.value } : tx))
                  }
                />

                {t.action === "write" && (
                  <input
                    type="number"
                    placeholder="Value"
                    value={t.value}
                    onChange={(e) =>
                      setTransactions(transactions.map(tx => tx.tid === t.tid ? { ...tx, value: e.target.value } : tx))
                    }
                  />
                )}

                <button className="btn btn-primary" onClick={() => addOperation(t.tid)}>Add Op</button>
              </div>

              {/* Operations list */}
              {t.operations.map((op, index) => (
                <div key={index} style={{ display: "flex", gap: "10px", marginBottom: "8px" }}>
                  <select
                    value={op.action}
                    onChange={(e) => editOperation(t.tid, index, "action", e.target.value)}
                  >
                    <option value="read">READ</option>
                    <option value="write">WRITE</option>
                    <option value="commit">COMMIT</option>
                    <option value="abort">ABORT</option>
                    <option value="rollback">ROLLBACK</option>
                  </select>

                  {["read", "write"].includes(op.action) && (
                    <input
                      type="text"
                      value={op.key || ""}
                      onChange={(e) => editOperation(t.tid, index, "key", e.target.value)}
                    />
                  )}

                  {op.action === "write" && (
                    <input
                      type="number"
                      value={op.value || ""}
                      onChange={(e) => editOperation(t.tid, index, "value", e.target.value)}
                    />
                  )}

                  <button className="btn btn-danger" onClick={() => deleteOperation(t.tid, index)}>✕</button>
                </div>
              ))}

              {/* Control buttons */}
              <div>
                <button className="btn btn-success" onClick={() => addControlOp(t.tid, "commit")}>Commit</button>
                <button className="btn btn-warning" style={{ marginLeft: "8px" }} onClick={() => addControlOp(t.tid, "rollback")}>Rollback</button>
                <button className="btn btn-danger" style={{ marginLeft: "8px" }} onClick={() => addControlOp(t.tid, "abort")}>Abort</button>
              </div>
            </div>
          ))}

          <button className="btn btn-primary" onClick={addTransaction}>Add Transaction</button>
          <button className="btn btn-primary" style={{ marginLeft: "10px" }} onClick={simulate}>Run Simulation</button>
          <button className="btn btn-danger" style={{ marginLeft: "10px" }} onClick={resetAll}>Reset All</button>
        </div>
      )}

      {activeTab === "timeline" && results && (
        <div className="section-box">
          <TimelineView timeline={results.timeline} />
        </div>
      )}

      {activeTab === "graph" && results && (
        <div className="section-box">
              <h3 style={{ marginTop: "16px" }}>Conflicts</h3>

    {results.conflict_descriptions?.length === 0 && (
      <p>No conflicts detected.</p>
    )}

    {results.conflict_descriptions?.map((c, index) => (
      <p key={index}>{c}</p>
    ))}
          <h3>Conflict Serializability</h3>
          {results.is_conflict_serializable ? (
            <p style={{ color: "green", fontWeight: "bold" }}>
              ✓ The schedule IS conflict serializable
            </p>
          ) : (
            <p style={{ color: "red", fontWeight: "bold" }}>
              ✗ The schedule is NOT conflict serializable
            </p>
          )}

          <h3>Recoverability</h3>
          {results.is_recoverable ? (
            <p style={{ color: "green", fontWeight: "bold" }}>
              ✓ The schedule IS recoverable
            </p>
          ) : (
            <>
              <p style={{ color: "red", fontWeight: "bold" }}>
                ✗ The schedule is NOT recoverable
              </p>
              {results.recoverability_violations?.map((v, i) => (
                <p key={i}>{v}</p>
              ))}
            </>
          )}
        </div>
      )}

      {activeTab === "results" && results && (
        <div className="section-box">
          <ResultsView results={results} />
        </div>
      )}

      {activeTab === "final" && results && (
      <FinalStateView results={results} />
      )}

    </div>
  );
}
