#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p vendor
# Explicit opt-in: source checkout only; model weights and dependencies need separate validation.
python3 doctor.py
if [[ "${1:-}" != "--fetch" ]]; then
  echo "Use --fetch to clone upstream sources. No paid services are created."
  exit 0
fi
python3 -c 'import json; d=json.load(open("engines.json")); print("\n".join(e["id"]+" "+e["repo"] for e in d["engines"]))' | while read -r id repo; do
  if [[ ! -d "vendor/$id/.git" ]]; then git clone --depth 1 "$repo" "vendor/$id"; fi
  git -C "vendor/$id" rev-parse HEAD
done
python3 doctor.py
