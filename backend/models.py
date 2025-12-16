# backend/models.py
from pydantic import BaseModel
from typing import List, Optional


class Operation(BaseModel):
    """
    One operation in the schedule.

    action:
        - 'read'
        - 'write'
        - 'commit'
        - 'abort'
        - 'rollback'
    """
    tid: int
    action: str
    key: Optional[str] = None   # only for read/write
    value: Optional[int] = None # only for write
    order: int                  # global order from frontend


class SimulationRequest(BaseModel):
    """
    Full simulation request from the frontend.
    """
    schedule: List[Operation]
