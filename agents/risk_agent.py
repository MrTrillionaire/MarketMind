import yfinance as yf, numpy as np
from agents import llm, safe_parse_json
from state import MarketMindState, AgentSignal

def risk_agent(state: MarketMindState) -> dict:
    ticker = state["ticker"]
    yt = f"{ticker}-USD" if state["asset_type"]=="crypto" else ticker
    try:
        data = yf.download(yt,period="1y",interval="1d",progress=False,auto_adjust=True)
        if data.empty: return {"agent_signals": [AgentSignal(agent="risk",signal="NEUTRAL",confidence=0.0,summary="No data",raw_data={})]}
        close = data["Close"].squeeze(); rets = close.pct_change().dropna()
        vol = round(float(rets.std()*np.sqrt(252))*100,2)
        dd = round(float(((close - close.cummax())/close.cummax()).min())*100,2)
        sharpe = round(float((rets.mean()-0.045/252)/rets.std()*np.sqrt(252)),3) if rets.std()>0 else 0
        vol30 = round(float(rets.tail(30).std()*np.sqrt(252))*100,2)
        try:
            vix = round(float(yf.download("^VIX",period="5d",progress=False,auto_adjust=True)["Close"].iloc[-1]),1)
        except: vix = 20.0
        raw = {"annualized_vol_pct":vol,"max_drawdown_pct":dd,"sharpe_ratio":sharpe,"vix":vix,"vol_30d_pct":vol30}
        prompt = f"""Risk analyst for {ticker}: vol={vol}% dd={dd}% sharpe={sharpe} vix={vix}\nHigh vol or VIX>30=bearish. Low vol+positive sharpe=bullish.\nJSON only: {{"signal":"BULLISH"/"BEARISH"/"NEUTRAL","confidence":0.0-1.0,"summary":"under 20 words"}}"""
        result = safe_parse_json(llm.invoke(prompt).content)
        return {"agent_signals": [AgentSignal(agent="risk",signal=result["signal"],confidence=float(result["confidence"]),summary=result["summary"],raw_data=raw)]}
    except Exception as e:
        return {"agent_signals": [AgentSignal(agent="risk",signal="NEUTRAL",confidence=0.0,summary=f"Error: {str(e)[:60]}",raw_data={})]}
