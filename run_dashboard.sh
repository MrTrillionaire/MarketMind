#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
echo "Starting MarketMind dashboard..."
echo "Open http://localhost:8501 in your browser"
streamlit run app.py --server.port 8501
