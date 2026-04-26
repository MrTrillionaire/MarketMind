import os, json, requests
from agents import llm, safe_parse_json
from state import MarketMindState, AgentSignal

def fetch_fred(sid, key, limit=3):
    r = requests.get("https://api.stlouisfed.org/fred/series/observations",params={"series_id":sid,"api_key":key,"file_type":"json","sort_order":"desc","limit":limit},timeout=10)
    r.raise_for_status()
    return [{"date":o["date"],"value":round(float(o["value"]),4)} for o in r.json().get("observations",[]) if o["value"]!="."]

def macro_agent(state: MarketMindState) -> dict:
    fred_key = os.getenv("FRED_API_KEY","")
    try:
        raw = {}
        if fred_key:
            for sid, name in [("FEDFUNDS","fed_rate"),("DGS10","yield_10y"),("DGS2","yield_2y")]:
                try: raw[name] = fetch_fred(sid,fred_key,2)
                except: pass
        try:
            fg = requests.get("https://api.alternative.me/fng/?limit=1",timeout=5).json()["data"][0]
            raw["fear_greed"] = int(fg["value"]); raw["fear_greed_label"] = fg["value_classification"]
        except: raw["fear_greed"] = 50
        prompt = f"""Macro analyst for {state['ticker']}:\n{json.dumps(raw,indent=2)}\nRising yields=bearish. Fear&Greed>75=sell. <25=buy.\nJSON only: {{"signal":"BULLISH"/"BEARISH"/"NEUTRAL","confidence":0.0-1.0,"summary":"under 20 words"}}"""
        result = safe_parse_json(llm.invoke(prompt).content)
        return {"agent_signals": [AgentSignal(agent="macro",signal=result["signal"],confidence=float(result["confidence"]),summary=result["summary"],raw_data=raw)]}
    except Exception as e:
        return {"agent_signals": [AgentSignal(agent="macro",signal="NEUTRAL",confidence=0.0,summary=f"Error: {str(e)[:60]}",raw_data={})]}
