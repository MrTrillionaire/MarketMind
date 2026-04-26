from agents import llm, safe_parse_json
from state import MarketMindState

WEIGHTS = {"price":0.30,"sentiment":0.20,"onchain":0.20,"macro":0.15,"risk":0.15}

def synthesis_agent(state: MarketMindState) -> dict:
    signals = state.get("agent_signals",[])
    try:
        summary = ""; score = 0.0
        for sig in signals:
            n=sig["agent"]; s=sig["signal"]; c=sig["confidence"]; w=WEIGHTS.get(n,0.2)
            val = 1.0 if s=="BULLISH" else (-1.0 if s=="BEARISH" else 0.0)
            score += val*c*w
            summary += f"{n.upper():12} → {s:8} ({c:.0%})\n"
        prompt = f"""Synthesis agent for {state['ticker']}. Five agents reported:\n{summary}\nWeighted score: {score:.3f}\nMake final decision.\nJSON only: {{"verdict":"BUY"/"HOLD"/"SELL","confidence":0.0-1.0,"reasoning":"2-3 sentences"}}"""
        result = safe_parse_json(llm.invoke(prompt).content)
        return {"final_verdict":result["verdict"],"final_confidence":float(result["confidence"]),"final_reasoning":result["reasoning"]}
    except Exception as e:
        return {"final_verdict":"HOLD","final_confidence":0.5,"final_reasoning":f"Synthesis error: {str(e)[:80]}"}
