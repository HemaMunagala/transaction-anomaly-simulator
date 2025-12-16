# backend/detector.py
from typing import List, Dict, Tuple


# ---------- DIRTY READ ----------

def detect_dirty_read(logs: List[str]) -> List[str]:
    """
    Detect dirty reads:
      Tj reads a value written by Ti while Ti is not committed.
      If Ti never commits (or aborts), we still treat it as dirty.

    We assume log format:
      "T1 WRITE X = 100"
      "T2 READ X -> 100"
      "T1 COMMIT"
      "T1 ABORT"
      "T1 ROLLBACK"
    """
    last_writer: Dict[str, str] = {}  # key -> "T1"
    committed = set()
    aborted = set()
    read_events = []  # (reader_tid, key, writer_tid, log_str)

    for log in logs:
        parts = log.split()
        tid = parts[0]  # e.g. "T1"

        if "WRITE" in log:
            key = parts[2]
            last_writer[key] = tid

        elif "READ" in log:
            key = parts[2]
            # if somebody wrote this key earlier
            if key in last_writer:
                writer_tid = last_writer[key]
                if writer_tid != tid:
                    read_events.append((tid, key, writer_tid, log))

        elif "COMMIT" in log:
            committed.add(tid)

        elif "ABORT" in log or "ROLLBACK" in log:
            aborted.add(tid)

    dirty_reads = []
    for reader_tid, key, writer_tid, log in read_events:
        # dirty if writer never commits, or explicitly aborts/rolls back
        if writer_tid in aborted or writer_tid not in committed:
            dirty_reads.append(
                f"{reader_tid} READ {key} (dirty read from {writer_tid})"
            )

    return dirty_reads


# ---------- LOST UPDATE ----------

def detect_lost_update(logs: List[str]) -> List[str]:
    """
    Detect lost updates: Two different transactions write the same key,
    and the later one overwrites the earlier one.
    """
    last_write: Dict[str, str] = {}  # key -> "T1"
    lost = []

    for log in logs:
        if "WRITE" not in log:
            continue

        parts = log.split()
        tid = parts[0]
        key = parts[2]

        if key in last_write:
            prev_tid = last_write[key]
            if prev_tid != tid:
                lost.append(f"Lost update: {tid} overwrote {prev_tid} on {key}")

        last_write[key] = tid

    return lost


# ---------- CONFLICT GRAPH + SERIALIZABILITY ----------

def build_conflict_graph(timeline: List[dict]) -> List[dict]:
    """
    Build a conflict graph from the execution timeline.
    Conflicts: RW, WR, WW on the same key between different transactions.

    timeline entries:
      {
        "step": int,
        "tid": int,
        "action": "read" | "write" | "commit" | "abort" | "rollback",
        "key": str | None,
        "value": ...
      }

    Returns:
      list of edges: { "from": tid1, "to": tid2, "key": key, "type": "RW"/"WR"/"WW" }
    """
    conflicts = []
    seen = set()

    for i in range(len(timeline)):
        op1 = timeline[i]
        tid1 = op1["tid"]
        action1 = op1["action"]
        key1 = op1.get("key")

        if action1 not in ("read", "write") or key1 is None:
            continue

        for j in range(i + 1, len(timeline)):
            op2 = timeline[j]
            tid2 = op2["tid"]
            action2 = op2["action"]
            key2 = op2.get("key")

            if tid1 == tid2:
                continue
            if action2 not in ("read", "write") or key2 is None:
                continue
            if key1 != key2:
                continue

            # must involve at least one write
            if not (action1 == "write" or action2 == "write"):
                continue

            if action1 == "read" and action2 == "write":
                ctype = "RW"
            elif action1 == "write" and action2 == "read":
                ctype = "WR"
            else:
                ctype = "WW"

            edge_key = (tid1, tid2, key1, ctype)
            if edge_key not in seen:
                seen.add(edge_key)
                conflicts.append({
                    "from": tid1,
                    "to": tid2,
                    "key": key1,
                    "type": ctype
                })

    return conflicts


def conflict_descriptions(conflicts: List[dict]) -> List[str]:
    """
    Turn conflict edges into human-readable descriptions.
    """
    descriptions = []

    for edge in conflicts:
        tid1 = edge["from"]
        tid2 = edge["to"]
        key = edge["key"]
        ctype = edge["type"]

        if ctype == "RW":
            a1, a2 = "READ", "WRITE"
        elif ctype == "WR":
            a1, a2 = "WRITE", "READ"
        else:  # "WW"
            a1, a2 = "WRITE", "WRITE"

        descriptions.append(
            f"{a1}({key}) in T{tid1} is in conflict with {a2}({key}) in T{tid2}"
        )

    return descriptions


def detect_cycle(conflicts: List[dict]) -> bool:
    """
    Detect whether the conflict graph has a cycle.
    If yes -> NOT conflict-serializable.
    """

    # build adjacency list: tid -> set of tids
    graph = {}
    for edge in conflicts:
        u = edge["from"]
        v = edge["to"]
        graph.setdefault(u, set()).add(v)
        graph.setdefault(v, set())  # ensure node exists

    visited = set()
    stack = set()

    def dfs(node):
        visited.add(node)
        stack.add(node)
        for nei in graph.get(node, []):
            if nei not in visited:
                if dfs(nei):
                    return True
            elif nei in stack:
                return True
        stack.remove(node)
        return False

    for node in graph:
        if node not in visited:
            if dfs(node):
                return True

    return False


# ---------- RECOVERABILITY ----------

def detect_recoverability(logs: List[str]) -> (bool, List[str]):
    """
    A schedule is recoverable if no transaction Tj commits
    before Ti commits, if Tj has read from Ti.

    Non-recoverable pattern:
      Ti WRITE X
      ...
      Tj READ X (from Ti)
      ...
      Tj COMMIT
      ...
      Ti COMMIT / ABORT / never commits

    Returns:
      (is_recoverable, [violation messages])
    """
    last_writer: Dict[str, str] = {}  # key -> writer_tid string "T1"
    read_from_edges: List[Tuple[str, str, str]] = []  # (writer_tid, reader_tid, key)
    commit_index: Dict[str, int] = {}  # tid -> commit step index
    aborted = set()

    # First pass: track writers, reads, commit order, aborts
    for idx, log in enumerate(logs):
        parts = log.split()
        tid = parts[0]

        if "WRITE" in log:
            key = parts[2]
            last_writer[key] = tid

        elif "READ" in log:
            key = parts[2]
            if key in last_writer:
                writer_tid = last_writer[key]
                if writer_tid != tid:
                    read_from_edges.append((writer_tid, tid, key))

        elif "COMMIT" in log:
            commit_index[tid] = idx

        elif "ABORT" in log or "ROLLBACK" in log:
            aborted.add(tid)

    violations = []

    # Evaluate recoverability
    for writer_tid, reader_tid, key in read_from_edges:
        # if reader never commits, no recoverability issue from that pair
        if reader_tid not in commit_index:
            continue

        reader_commit = commit_index[reader_tid]

        # if writer aborted at any time, and reader committed, it's bad
        if writer_tid in aborted:
            violations.append(
                f"Non-recoverable: {reader_tid} commits after reading {key} from {writer_tid}, "
                f"which later aborted/rolled back."
            )
            continue

        # if writer never commits -> also non-recoverable
        if writer_tid not in commit_index:
            violations.append(
                f"Non-recoverable: {reader_tid} commits after reading {key} from {writer_tid}, "
                f"which never committed."
            )
            continue

        writer_commit = commit_index[writer_tid]
        if reader_commit < writer_commit:
            violations.append(
                f"Non-recoverable: {reader_tid} commits before {writer_tid} commits, "
                f"after reading {key} from it."
            )

    is_recoverable = (len(violations) == 0)
    return is_recoverable, violations