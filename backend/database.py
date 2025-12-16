# backend/database.py

# Simple in-memory mock database
DATA_STORE = {}


def reset_database():
    """Clear the in-memory store."""
    global DATA_STORE
    DATA_STORE = {}


def read_value(key: str):
    """Return the current value for key (or None)."""
    return DATA_STORE.get(key)


def write_value(key: str, value: int):
    """Write a value for a key."""
    DATA_STORE[key] = value


def delete_key(key: str):
    """Delete a key from the store (used on rollback/abort)."""
    if key in DATA_STORE:
        del DATA_STORE[key]
