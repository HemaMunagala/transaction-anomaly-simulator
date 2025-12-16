# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .models import SimulationRequest
from .scheduler import Scheduler
from .database import reset_database
from .detector import (
    detect_dirty_read,
    detect_lost_update,
    build_conflict_graph,
    conflict_descriptions,
    detect_cycle,
    detect_recoverability
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in dev, allow all; restrict in prod if needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
def compute_final_state(schedule):
    db = {}  # in-memory database
    last_writer = {}  # track which transaction last wrote each key
    transaction_status = {}  # commit / abort

    # First pass: determine commit/abort outcomes
    for op in schedule:
        if op['action'] == 'commit':
            transaction_status[op['tid']] = "commit"
        elif op['action'] in ('abort', 'rollback'):
            transaction_status[op['tid']] = "abort"

    # Second pass: apply writes from committed transactions only
    for op in schedule:
        if op['action'] == 'write':
            tid = op['tid']
            key = op['key']
            val = op['value']

            # If transaction aborted, we DO NOT keep its writes
            if transaction_status.get(tid) == "abort":
                continue

            db[key] = val
            last_writer[key] = tid

    # Identify inconsistent values (values written by aborted tx but read by committed tx)
    anomalies = []

    for op in schedule:
        if op['action'] == 'read':
            tid = op['tid']
            key = op['key']

            writer = last_writer.get(key)

            if writer and transaction_status.get(writer) == "abort":
                anomalies.append(
                    f"Data item {key} was read by T{tid} from aborted T{writer} (dirty read)."
                )

    return db, last_writer, anomalies

@app.post("/simulate")
def simulate(request: SimulationRequest):
    # reset the mock database for each run
    reset_database()

    scheduler = Scheduler()
    logs = scheduler.execute(request.schedule)

    # anomaly detection
    dirty_reads = detect_dirty_read(logs)
    lost_updates = detect_lost_update(logs)

    # conflict graph + serializability
    conflicts = build_conflict_graph(scheduler.timeline)
    conflict_text = conflict_descriptions(conflicts)
    has_cycle = detect_cycle(conflicts)
    is_conflict_serializable = not has_cycle

    # recoverability
    is_recoverable, rec_violations = detect_recoverability(logs)
    # compute final db state
    final_state, last_writer, final_state_anomalies = compute_final_state(scheduler.timeline)

    return {
        "logs": logs,
        "timeline": scheduler.timeline,
        "dirty_reads": dirty_reads,
        "lost_updates": lost_updates,
        "conflicts": conflicts,
        "conflict_descriptions": conflict_text,
        "has_cycle": has_cycle,
        "is_conflict_serializable": is_conflict_serializable,
        "is_recoverable": is_recoverable,
        "recoverability_violations": rec_violations,
        "final_state": final_state,
        "final_last_writer": last_writer,
        "final_state_anomalies": final_state_anomalies
    }
