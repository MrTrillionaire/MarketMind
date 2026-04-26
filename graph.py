from langgraph.graph import StateGraph, END
from state import MarketMindState
from agents.price_agent import price_agent
from agents.sentiment_agent import sentiment_agent
from agents.onchain_agent import onchain_agent
from agents.macro_agent import macro_agent
from agents.risk_agent import risk_agent
from agents.synthesis_agent import synthesis_agent

CRYPTO_TICKERS = {"BTC","ETH","SOL","BNB","DOGE","ADA","AVAX","DOT","MATIC","LINK","XRP","LTC","PEPE","WIF","BONK"}

def orchestrator(state: MarketMindState) -> dict:
    ticker = state["ticker"].upper().strip()
    asset_type = "crypto" if ticker in CRYPTO_TICKERS else "stock"
    return {"ticker": ticker, "asset_type": asset_type, "agent_signals": []}

def build_graph():
    b = StateGraph(MarketMindState)
    b.add_node("orchestrator", orchestrator)
    b.add_node("price_agent", price_agent)
    b.add_node("sentiment_agent", sentiment_agent)
    b.add_node("onchain_agent", onchain_agent)
    b.add_node("macro_agent", macro_agent)
    b.add_node("risk_agent", risk_agent)
    b.add_node("synthesis_agent", synthesis_agent)
    b.set_entry_point("orchestrator")
    # Fan-out: all 5 agents run simultaneously
    for agent in ["price_agent","sentiment_agent","onchain_agent","macro_agent","risk_agent"]:
        b.add_edge("orchestrator", agent)
        b.add_edge(agent, "synthesis_agent")
    b.add_edge("synthesis_agent", END)
    return b.compile()

graph = build_graph()

def analyze(ticker: str) -> dict:
    return graph.invoke({"ticker": ticker, "agent_signals": []})
