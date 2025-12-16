import React from "react";

export default function ConflictGraph({ results }) {
  if (!results || !results.conflicts || results.conflicts.length === 0) {
    return (
      <div style={{ marginTop: "20px" }}>
        <h3>Conflict Graph</h3>
        <p>No conflicts detected.</p>
      </div>
    );
  }

  const { conflicts, timeline, has_cycle } = results;

  // Collect unique transaction IDs (from timeline so nodes exist even if no outgoing edge)
  const tidsSet = new Set();
  if (timeline) {
    timeline.forEach(op => tidsSet.add(op.tid));
  }
  conflicts.forEach(c => {
    tidsSet.add(c.from);
    tidsSet.add(c.to);
  });
  const tids = Array.from(tidsSet).sort((a, b) => a - b);

  const width = 600;
  const height = 200;
  const margin = 60;
  const nodeWidth = 70;
  const nodeHeight = 40;

  const count = tids.length;
  const spacing = count > 1
    ? (width - 2 * margin) / (count - 1)
    : 0;

  // map tid -> position
  const positions = {};
  tids.forEach((tid, index) => {
    const x = margin + index * spacing;
    const y = height / 2;
    positions[tid] = { x, y };
  });

  const edgeColor = (type) => {
    switch (type) {
      case "RW": return "#1f77b4"; // blue
      case "WR": return "#ff7f0e"; // orange
      case "WW": return "#d62728"; // red
      default: return "#555";
    }
  };

  return (
    <div style={{ marginTop: "30px" }}>
      <h3>Conflict Graph (Precedence Graph)</h3>
      {has_cycle && (
        <p style={{ color: "red", fontWeight: "bold" }}>
          Cycle detected: schedule is NOT conflict-serializable.
        </p>
      )}

      <svg width={width} height={height} style={{ border: "1px solid #ccc" }}>
        <defs>
          <marker
            id="arrowhead"
            markerWidth="10"
            markerHeight="7"
            refX="10"
            refY="3.5"
            orient="auto"
          >
            <polygon points="0 0, 10 3.5, 0 7" fill="#555" />
          </marker>
        </defs>

        {/* Edges */}
        {conflicts.map((edge, i) => {
          const from = positions[edge.from];
          const to = positions[edge.to];

          if (!from || !to) return null;

          const dx = to.x - from.x;
          const dy = to.y - from.y;

          // start and end slightly outside the node boxes
          const offset = nodeWidth / 2;
          const x1 = from.x + (dx > 0 ? offset : -offset);
          const y1 = from.y;
          const x2 = to.x + (dx > 0 ? -offset : offset);
          const y2 = to.y;

          return (
            <g key={i}>
              <line
                x1={x1}
                y1={y1}
                x2={x2}
                y2={y2}
                stroke={edgeColor(edge.type)}
                strokeWidth="2"
                markerEnd="url(#arrowhead)"
              />
              {/* edge label in the middle */}
              <text
                x={(x1 + x2) / 2}
                y={(y1 + y2) / 2 - 5}
                fontSize="10"
                textAnchor="middle"
                fill={edgeColor(edge.type)}
              >
                {edge.type}
              </text>
            </g>
          );
        })}

        {/* Nodes */}
        {tids.map((tid) => {
          const { x, y } = positions[tid];
          return (
            <g key={tid}>
              <rect
                x={x - nodeWidth / 2}
                y={y - nodeHeight / 2}
                width={nodeWidth}
                height={nodeHeight}
                rx="8"
                ry="8"
                fill="#f9f9f9"
                stroke="#333"
                strokeWidth="1.5"
              />
              <text
                x={x}
                y={y}
                textAnchor="middle"
                alignmentBaseline="middle"
                fontSize="14"
              >
                T{tid}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
