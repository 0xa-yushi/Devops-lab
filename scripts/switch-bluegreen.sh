#!/usr/bin/env bash
# Usage: ./switch-bluegreen.sh green   (or blue to roll back instantly)
set -euo pipefail
COLOR=${1:?usage: $0 blue|green}
kubectl -n taskmanager patch svc taskmanager-live \
  -p "{\"spec\":{\"selector\":{\"app\":\"taskmanager-bg\",\"color\":\"$COLOR\"}}}"
echo "Live traffic now -> $COLOR"
