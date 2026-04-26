#!/usr/bin/env python3
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotenv import load_dotenv
load_dotenv()
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

console = Console()

def run(ticker):
    from graph import analyze
    console.print(f"\n[bold cyan]Analyzing: {ticker.upper()}[/bold cyan]")
    console.print("[dim]⚡ [PARALLEL EXECUTION — all 5 agents firing simultaneously][/dim]\n")
    t0 = time.time()
    result = analyze(ticker)
    elapsed = time.time()-t0
    signals = result.get("agent_signals",[])
    table = Table(box=box.SIMPLE,show_header=False,padding=(0,2))
    table.add_column("Agent",style="dim",width=18)
    table.add_column("Signal",width=12)
    table.add_column("Detail",style="dim")
    COLORS = {"BULLISH":"green","BEARISH":"red","NEUTRAL":"yellow"}
    for sig in signals:
        c = COLORS.get(sig["signal"],"white")
        table.add_row(f"{sig['agent'].title()} Agent",f"[{c}]→ {sig['signal']}[/{c}]",sig["summary"])
    console.print(table)
    verdict = result.get("final_verdict","HOLD")
    conf = result.get("final_confidence",0.5)
    reason = result.get("final_reasoning","")
    vc = {"BUY":"green","SELL":"red","HOLD":"yellow"}.get(verdict,"white")
    console.print(Panel(f"[bold {vc}]→ {verdict} ({conf:.0%} confidence)[/bold {vc}]\n[dim]{reason}[/dim]\n\n[dim]Time: {elapsed:.1f}s[/dim]",title="[bold]Final Verdict[/bold]",border_style=vc))

if __name__ == "__main__":
    ticker = sys.argv[1] if len(sys.argv)>1 else input("Ticker: ").strip()
    run(ticker)
