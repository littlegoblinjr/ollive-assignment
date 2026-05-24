#!/bin/bash
# Start FastAPI backend on port 8000 in the background
uvicorn app.api:app --host 0.0.0.0 --port 8000 &

# Start Streamlit UI on port 7860 in the foreground (so Docker doesn't exit)
streamlit run app/ui.py --server.port 7860 --server.address 0.0.0.0
