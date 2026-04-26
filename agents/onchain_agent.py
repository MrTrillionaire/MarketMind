import json, yfinance as yf
from pycoingecko import CoinGeckoAPI
from agents import llm, safe_parse_json
from state import MarketMindState, AgentSignal

CG_IDS = {"BTC":"bitcoin","ETH":"ethereum","SOL":"solana","BNB":"binancecoin","DOGE":"dogecoin","ADA":"cardano","AVAX":"avalanche-2","XRP":"ripple","LINK":"chainlink","MATIC":"matic-network"}

def onchain_agent(state: MarketMindState) -> dict:
    ticker = state["ticker"]; atype = state["asset_type"]
    try:
        if atype == "crypto":
            cid = CG_IDS.get(ticker.upper())
            if not cid: return {"agent_signals": [AgentSignal(agent="onchain",signal="NEUTRAL",confidence=0.3,summary=f"{ticker} not supported",raw_data={})]}
            cg = CoinGeckoAPI()
            data = cg.get_coin_by_id(cid,localization=False,tickers=False,market_data=True,community_data=False,developer_data=False)
            m = data.get("market_data",{}); mc = m.get("market_cap",{}).get("usd",0); tv = m.get("total_volume",{}).get("usd",0)
            raw = {"market_cap_rank":data.get("market_cap_rank","N/A"),"price_change_24h":round(m.get("price_change_percentage_24h",0),2),"price_change_7d":round(m.get("price_change_percentage_7d",0),2),"vol_to_mcap":round(tv/mc,4) if mc>0 else 0,"ath_change":round(m.get("ath_change_percentage",{}).get("usd",0),2)}
        else:
            s = yf.Ticker(ticker); info = s.info; avg_vol = max(info.get("averageVolume",1),1)
            raw = {"volume_ratio":round(info.get("volume",0)/avg_vol,3),"market_cap":info.get("marketCap",0),"short_ratio":info.get("shortRatio",0),"beta":info.get("beta",1.0),"pe_ratio":info.get("trailingPE",0)}
        prompt = f"""Market microstructure analyst for {ticker} ({atype}):\n{json.dumps(raw,indent=2)}\nFocus on volume, activity, structural signals.\nJSON only: {{"signal":"BULLISH"/"BEARISH"/"NEUTRAL","confidence":0.0-1.0,"summary":"under 20 words"}}"""
        result = safe_parse_json(llm.invoke(prompt).content)
        return {"agent_signals": [AgentSignal(agent="onchain",signal=result["signal"],confidence=float(result["confidence"]),summary=result["summary"],raw_data=raw)]}
    except Exception as e:
        return {"agent_signals": [AgentSignal(agent="onchain",signal="NEUTRAL",confidence=0.0,summary=f"Error: {str(e)[:60]}",raw_data={})]}
