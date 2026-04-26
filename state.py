import operator
from typing import Annotated, Optional
from typing_extensions import TypedDict

class AgentSignal(TypedDict):
    agent: str
    signal: str        # BULLISH / BEARISH / NEUTRAL
    confidence: float  # 0.0 to 1.0
    summary: str
    raw_data: dict

class MarketMindState(TypedDict):
    ticker: str
    asset_type: str    # "stock" or "crypto"
    agent_signals: Annotated[list, operator.add]
    final_verdict: Optional[str]
    final_confidence: Optional[float]
    final_reasoning: Optional[str]
