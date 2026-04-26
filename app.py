import streamlit as st, sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
from dotenv import load_dotenv
load_dotenv()

st.set_page_config(page_title="MarketMind", page_icon="🧠", layout="wide")
st.markdown("""<style>
[data-testid="stAppViewContainer"]{background:#0d0d1a}
.stTextInput input{background:#111125!important;color:#e0e0ff!important;border:1px solid #333!important;font-family:monospace}
.big-buy{color:#00ff88;font-size:3rem;font-weight:900}
.big-sell{color:#ff3333;font-size:3rem;font-weight:900}
.big-hold{color:#ffaa00;font-size:3rem;font-weight:900}
.agent-box{background:#111125;border:1px solid #222250;border-radius:8px;padding:14px;margin:4px 0}
</style>""", unsafe_allow_html=True)

st.markdown("## 🧠 MarketMind — Parallel Multi-Agent Analyst")
st.markdown("*5 AI agents fire simultaneously · Powered by Groq llama-3.3-70b (free)*")
st.divider()

col1, col2 = st.columns([4,1])
with col1:
    ticker = st.text_input("", placeholder="Enter ticker: BTC  ETH  NVDA  AAPL  SOL  TSLA ...", label_visibility="collapsed")
with col2:
    run = st.button("⚡ Analyze", type="primary", use_container_width=True)

if run and ticker:
    from graph import analyze
    with st.spinner(f"🔀 All 5 agents analyzing {ticker.upper()} in parallel..."):
        t0 = time.time()
        result = analyze(ticker)
        elapsed = time.time() - t0

    verdict = result.get("final_verdict","HOLD")
    conf    = result.get("final_confidence",0.5)
    reason  = result.get("final_reasoning","")
    signals = result.get("agent_signals",[])

    st.divider()
    c1,c2,c3 = st.columns(3)
    with c1:
        st.markdown("**VERDICT**")
        css = {"BUY":"big-buy","SELL":"big-sell","HOLD":"big-hold"}.get(verdict,"big-hold")
        st.markdown(f'<div class="{css}">{verdict}</div>', unsafe_allow_html=True)
        st.caption(f"⏱ {elapsed:.1f}s · ~5x faster than sequential")
    with c2:
        st.markdown("**CONFIDENCE**")
        st.markdown(f"### {conf:.0%}")
        st.progress(conf)
    with c3:
        st.markdown("**REASONING**")
        st.info(reason)

    st.divider()
    st.markdown("#### Agent Breakdown")
    cols = st.columns(5)
    COLORS = {"BULLISH":"#00ff88","BEARISH":"#ff3333","NEUTRAL":"#888"}
    for i, sig in enumerate(signals):
        with cols[i%5]:
            c = COLORS.get(sig["signal"],"#888")
            st.markdown(f"""<div class="agent-box">
<div style="font-size:10px;color:#666;text-transform:uppercase">{sig['agent']}</div>
<div style="color:{c};font-size:1.2rem;font-weight:bold">{sig['signal']}</div>
<div style="font-size:11px;color:#aaa">{sig['confidence']:.0%} confidence</div>
<div style="background:{c};width:{sig['confidence']*100:.0f}%;height:3px;margin:6px 0;border-radius:2px"></div>
<div style="font-size:10px;color:#777">{sig['summary']}</div>
</div>""", unsafe_allow_html=True)

    with st.expander("📊 Raw Data from All Agents"):
        for sig in signals:
            st.markdown(f"**{sig['agent'].upper()}**")
            st.json(sig.get("raw_data",{}))
