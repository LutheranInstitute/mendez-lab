#!/usr/bin/env bash
# Rebake ORIGIN's wind on node^0 (2 vCPU, no GPU). Yael runs this by hand. Touches nothing in nginx.
set -euo pipefail
mkdir -p ~/warp-wind && cd ~/warp-wind
python3 -m venv .venv && . .venv/bin/activate
pip install -q warp-lang numpy
curl -fsSL https://raw.githubusercontent.com/LutheranInstitute/mendez-lab/main/warp/wind/bake_wind.py -o bake_wind.py
python bake_wind.py            # ~7 s on CPU → wind.json
sha256sum wind.json
