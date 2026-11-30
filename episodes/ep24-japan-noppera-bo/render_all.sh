#!/usr/bin/env bash
cd "$(dirname "$0")"
(python3 render_ep24.py p1 hook setup rule moat mistake cliff > r1.log 2>&1) &
(python3 render_ep24.py p2 recap glass soba run > r2a.log 2>&1) &
(python3 render_ep24.py p2 twist explain outro > r2b.log 2>&1) &
wait
