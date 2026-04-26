#!/bin/bash
# MarketMind Setup — run this once
echo ""
echo "=== MarketMind Setup ==="
echo ""

# Check Python
if ! command -v python3 &>/dev/null; then
  echo "ERROR: Python 3 not found. Install from https://python.org"
  exit 1
fi
echo "✓ Python found"

# Collect keys
echo ""
echo "Enter your API keys (press Enter to skip for now):"
read -rp "Groq API key (gsk_...): " GROQ_KEY
read -rp "NewsAPI key: " NEWS_KEY
read -rp "FRED API key: " FRED_KEY

# Write .env
cat > .env << ENVEOF
GROQ_API_KEY=${GROQ_KEY}
NEWS_API_KEY=${NEWS_KEY}
FRED_API_KEY=${FRED_KEY}
ENVEOF
chmod 600 .env
echo "✓ .env file created"

# Create venv
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip -q
pip install -q langgraph langchain-groq langchain-core yfinance newsapi-python pycoingecko fredapi streamlit python-dotenv pandas numpy requests ta rich
echo "✓ Dependencies installed"

echo ""
echo "Setup complete!"
echo ""
echo "To start the dashboard: ./run_dashboard.sh"
echo "To analyze from terminal: ./analyze.sh BTC"
