# 📈 MarketMind — AI Stock & Crypto Analyst

A Streamlit dashboard where **5 AI agents analyze any stock or crypto ticker simultaneously** using LangGraph's parallel fan-out pattern.

## Agents
| Agent | What it does |
|-------|-------------|
| 🕯️ Price Agent | RSI, MACD, Bollinger Bands via yfinance |
| 📰 Sentiment Agent | News headlines via NewsAPI |
| ⛓️ On-Chain Agent | CoinGecko (crypto) / yfinance (stocks) |
| 🌍 Macro Agent | FRED API + Fear & Greed Index |
| ⚠️ Risk Agent | Volatility, VIX, Sharpe ratio, drawdown |
| 🧠 Synthesis Agent | Reads all 5 → BUY / HOLD / SELL verdict |

## Tech Stack
- **LangGraph** — parallel fan-out orchestration
- **Groq (llama-3.3-70b)** — free, fast LLM inference
- **Streamlit** — dashboard UI
- **yfinance / CoinGecko / FRED** — market data

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/marketmind.git
cd marketmind
```

### 2. Create virtual environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Add API keys
```bash
cp .env.example .env
# Edit .env and fill in your keys
```

Get free keys at:
- [Groq](https://console.groq.com) — GROQ_API_KEY
- [NewsAPI](https://newsapi.org) — NEWS_API_KEY
- [FRED](https://fred.stlouisfed.org/docs/api/api_key.html) — FRED_API_KEY

### 4. Run
```bash
streamlit run app.py
```
Then open `http://localhost:8501`, type a ticker (BTC, NVDA, AAPL), click Analyze.

## Architecture
LangGraph StateGraph fans out to all 5 agents in parallel (single superstep). All agents write to `agent_signals` using `operator.add` reducer to prevent race conditions. Synthesis agent reads all 5 results after fan-in.
