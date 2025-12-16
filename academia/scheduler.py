# Example excerpt from scheduler.py (early implementation)
import threading
import time

# Shared data store for simulation (e.g., a simple in-memory key-value store)
data_store = {"x": 100}

class Transaction:
    """Represents a database transaction with a sequence of operations."""
    def __init__(self, tid, operations):
        self.tid = tid
        self.operations = operations  # list of tuples: ("action", key, value_or_none)
        self.committed = False

    def run(self):
        """Execute all operations in this transaction sequentially."""
        for action, key, value in self.operations:
            if action == "read":
                result = data_store.get(key)
                print(f"Transaction {self.tid}: READ {key} -> {result}")
            elif action == "write":
                data_store[key] = value
                print(f"Transaction {self.tid}: WRITE {key} = {value}")
            time.sleep(0.1)  # simulate delay per operation
        # After executing all operations:
        self.committed = True
        print(f"Transaction {self.tid}: COMMIT")

class Scheduler:
    """Runs transactions concurrently (no concurrency control for now)."""
    def __init__(self):
        self.transactions = []

    def add_transaction(self, transaction):
        self.transactions.append(transaction)

    def execute_transactions_concurrently(self):
        # Start each transaction in a separate thread (no locks, anomalies possible)
        threads = []
        for tx in self.transactions:
            thread = threading.Thread(target=tx.run)
            threads.append(thread)
            thread.start()
            print(f"Scheduler: Started Transaction {tx.tid}")
        # Wait for all threads to finish
        for thread in threads:
            thread.join()
        print("Scheduler: All transactions complete.")

# Example usage: two transactions that will produce a lost update anomaly
t1_ops = [("read", "x", None),    # T1 reads x (100)
          ("write", "x", 50)]     # T1 writes x = 50
t2_ops = [("read", "x", None),    # T2 reads x (100, initially)
          ("write", "x", 50)]     # T2 writes x = 50

T1 = Transaction(tid=1, operations=t1_ops)
T2 = Transaction(tid=2, operations=t2_ops)

scheduler = Scheduler()
scheduler.add_transaction(T1)
scheduler.add_transaction(T2)
scheduler.execute_transactions_concurrently()

print(f"Final value of x: {data_store['x']}")  # likely 50 due to lost update