# backend/scheduler.py
from typing import List
from .models import Operation
from .database import read_value, write_value, delete_key


class Scheduler:
    def __init__(self):
        self.logs: List[str] = []
        self.timeline = []
        self.step = 1
        # keys written but not yet committed per transaction
        self.uncommitted_writes = {}  # tid -> set(keys)

    def _add_timeline_entry(self, tid, action, key=None, value=None):
        self.timeline.append({
            "step": self.step,
            "tid": tid,
            "action": action,  # 'read','write','commit','abort','rollback'
            "key": key,
            "value": value,
        })
        self.step += 1

    def run_operation(self, op: Operation):
        tid = op.tid
        action = op.action.lower()

        # ---------------- READ ----------------
        if action == "read":
            value = read_value(op.key)
            self.logs.append(f"T{tid} READ {op.key} -> {value}")
            self._add_timeline_entry(tid, "read", key=op.key, value=value)

        # ---------------- WRITE ----------------
        elif action == "write":
            write_value(op.key, op.value)
            self.logs.append(f"T{tid} WRITE {op.key} = {op.value}")

            if tid not in self.uncommitted_writes:
                self.uncommitted_writes[tid] = set()
            self.uncommitted_writes[tid].add(op.key)

            self._add_timeline_entry(tid, "write", key=op.key, value=op.value)

        # ---------------- COMMIT ----------------
        elif action == "commit":
            self.logs.append(f"T{tid} COMMIT")
            # once committed, its writes are no longer "uncommitted"
            if tid in self.uncommitted_writes:
                del self.uncommitted_writes[tid]

            self._add_timeline_entry(tid, "commit")

        # ---------------- ABORT ----------------
        elif action == "abort":
            self.logs.append(f"T{tid} ABORT")

            # rollback uncommitted writes (simple model: delete those keys)
            if tid in self.uncommitted_writes:
                for key in self.uncommitted_writes[tid]:
                    delete_key(key)
                del self.uncommitted_writes[tid]

            self._add_timeline_entry(tid, "abort")

        # ---------------- ROLLBACK ----------------
        elif action == "rollback":
            self.logs.append(f"T{tid} ROLLBACK")

            if tid in self.uncommitted_writes:
                for key in self.uncommitted_writes[tid]:
                    delete_key(key)
                del self.uncommitted_writes[tid]

            self._add_timeline_entry(tid, "rollback")

        # ignore anything else silently

    def execute(self, schedule: List[Operation]):
        """
        Execute operations in the global order given by op.order.
        """
        # sort by global order received from the frontend
        sorted_schedule = sorted(schedule, key=lambda op: op.order)

        for op in sorted_schedule:
            self.run_operation(op)

        return self.logs
