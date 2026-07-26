#!/bin/bash
set -e

# Launch FastAPI
uvicorn app.main:app --host 127.0.0.1 --port 8000 &

PORT="${PORT:-8080}"

if [ -f "app/frontend.py" ]; then
    streamlit run app/frontend.py --server.port "$PORT" --server.address 0.0.0.0
else
    streamlit run frontend.py --server.port "$PORT" --server.address 0.0.0.0
fi