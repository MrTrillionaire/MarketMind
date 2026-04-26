import os
from datetime import datetime, timedelta
from newsapi import NewsApiClient
from agents import llm, safe_parse_json
from state import MarketMindState, AgentSignal

CRYPTO_NAMES = {"BTC":"Bitcoin","ETH":"Ethereum","SOL":"Solana","BNB":"Binance Coin","DOGE":"Dogecoin","ADA":"Cardano","AVAX":"Avalanche","XRP":"Ripple","LINK":"Chainlink"}

def sentiment_agent(state: MarketMindState) -> dict:
    ticker = state["ticker"]; atype = state["asset_type"]
    try:
        newsapi = NewsApiClient(api_key=os.getenv("NEWS_API_KEY"))
        query = CRYPTO_NAMES.get(ticker,ticker) if atype=="crypto" else ticker
        from_date = (datetime.now()-timedelta(days=3)).strftime("%Y-%m-%d")
        resp = newsapi.get_everything(q=query,from_param=from_date,language="en",sort_by="relevancy",page_size=10)
        headlines = [a["title"] for a in resp.get("articles",[]) if a.get("title") and a["title"]!="[Removed]"][:10]
        if not headlines:
            return {"agent_signals": [AgentSignal(agent="sentiment",signal="NEUTRAL",confidence=0.3,summary="No recent news",raw_data={"headline_count":0})]}
        hl_text = "\n".join(f"- {h}" for h in headlines)
        prompt = f"""Financial sentiment analyst. Rate sentiment for {ticker}:\n{hl_text}\nJSON only: {{"signal":"BULLISH"/"BEARISH"/"NEUTRAL","confidence":0.0-1.0,"summary":"under 20 words","positive_count":number,"negative_count":number}}"""
        result = safe_parse_json(llm.invoke(prompt).content)
        return {"agent_signals": [AgentSignal(agent="sentiment",signal=result["signal"],confidence=float(result["confidence"]),summary=result["summary"],raw_data={"headline_count":len(headlines),"positive":result.get("positive_count",0),"negative":result.get("negative_count",0),"sample":headlines[0]})]}
    except Exception as e:
        return {"agent_signals": [AgentSignal(agent="sentiment",signal="NEUTRAL",confidence=0.0,summary=f"Error: {str(e)[:60]}",raw_data={})]}
