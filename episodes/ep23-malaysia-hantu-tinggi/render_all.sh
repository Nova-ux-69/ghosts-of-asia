#!/usr/bin/env bash
cd "$(dirname "$0")"
python3 render_ep23.py p1 hook setup > r1a.log 2>&1 &
python3 render_ep23.py p1 rule forest > r1b.log 2>&1 &
python3 render_ep23.py p1 mistake cliff > r1c.log 2>&1 &
python3 render_ep23.py p2 recap peek eyes > r2a.log 2>&1 &
python3 render_ep23.py p2 snap home > r2b.log 2>&1 &
python3 render_ep23.py p2 twist explain outro > r2c.log 2>&1 &
wait
