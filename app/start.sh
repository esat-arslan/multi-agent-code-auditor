#!/bin/bash
set -e

# Start FastAPI backend internally on port 8000
uvicorn app.main:app --host 127.0.0.1 --port 8000 &

# Start Streamlit frontend on Render's externally routed PORT
PORT="${PORT:-8080}"
streamlit run app/frontend.py --server.port $PORT --server.address 0.0.0.0