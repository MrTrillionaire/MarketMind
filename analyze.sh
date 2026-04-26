#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
python3 cli_run.py "${1:-BTC}"
