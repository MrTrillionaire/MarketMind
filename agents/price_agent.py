import yfinance as yf, pandas as pd
from agents import llm, safe_parse_json
from state import MarketMindState, AgentSignal

def compute_rsi(prices, period=14):
    delta = prices.diff()
    gain = delta.clip(lower=0).rolling(window=period).mean()
    loss = (-delta.clip(upper=0)).rolling(window=period).mean()
    rs = gain / loss
    return round(float((100 - (100/(1+rs))).iloc[-1]), 2)

def compute_macd(prices):
    ema12 = prices.ewm(span=12, adjust=False).mean()
    ema26 = prices.ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    signal = macd.ewm(span=9, adjust=False).mean()
    return round(float(macd.iloc[-1]),4), round(float(signal.iloc[-1]),4)

def compute_bollinger(prices, period=20):
    sma = prices.rolling(window=period).mean()
    std = prices.rolling(window=period).std()
    upper = sma + (2*std); lower = sma - (2*std)
    band_range = float(upper.iloc[-1]) - float(lower.iloc[-1])
    if band_range == 0: return 0.5
    return round((prices.iloc[-1] - float(lower.iloc[-1])) / band_range, 3)

def price_agent(state: MarketMindState) -> dict:
    ticker = state["ticker"]
    yt = f"{ticker}-USD" if state["asset_type"] == "crypto" else ticker
    try:
        data = yf.download(yt, period="90d", interval="1d", progress=False, auto_adjust=True)
        if data.empty:
            return {"agent_signals": [AgentSignal(agent="price", signal="NEUTRAL", confidence=0.0, summary=f"No data for {ticker}", raw_data={})]}
        close = data["Close"].squeeze()
        cp = round(float(close.iloc[-1]),4)
        p7 = round(float(close.iloc[-7]),4)
        ch = round(((cp-p7)/p7)*100,2)
        rsi = compute_rsi(close)
        macd_l, sig_l = compute_macd(close)
        boll = compute_bollinger(close)
        raw = {"current_price":cp,"price_change_7d_pct":ch,"rsi":rsi,"macd_line":macd_l,"macd_crossover":"positive" if macd_l>sig_l else "negative","bollinger_position":boll}
        prompt = f"""Technical analyst. Analyze {ticker}:
RSI:{rsi} MACD:{raw['macd_crossover']} Bollinger:{boll} 7d change:{ch}%
JSON only: {{"signal":"BULLISH"/"BEARISH"/"NEUTRAL","confidence":0.0-1.0,"summary":"under 20 words"}}"""
        result = safe_parse_json(llm.invoke(prompt).content)
        return {"agent_signals": [AgentSignal(agent="price",signal=result["signal"],confidence=float(result["confidence"]),summary=result["summary"],raw_data=raw)]}
    except Exception as e:
        return {"agent_signals": [AgentSignal(agent="price",signal="NEUTRAL",confidence=0.0,summary=f"Error: {str(e)[:60]}",raw_data={})]}
