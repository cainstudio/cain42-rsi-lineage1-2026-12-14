#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -I REPRO_KIT/verify_lineage1_offline.py
