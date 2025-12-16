# Transaction Anomaly Simulator

This project simulates interleaved transaction schedules to illustrate concurrency anomalies such as dirty reads and lost updates, and evaluates properties like conflict serializability and recoverability.

## Repository Contents
- `report/` : Final project report and figures
- `backend/` : FastAPI backend (scheduler + anomaly detector)
- `frontend/` : React frontend UI

## How to Run (example)
### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

###Frontend
cd frontend
npm install
npm start
