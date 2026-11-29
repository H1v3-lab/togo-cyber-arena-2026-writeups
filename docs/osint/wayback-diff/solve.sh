#!/usr/bin/env bash
# Diff des snapshots et décodage du secret scrubbé
set -euo pipefail
DIR="${1:-./files}"
SECRET=$(grep -hoP 'recovery=\K[A-Za-z0-9+/=]+' "$DIR"/snapshot_*.html | head -1)
[[ -n "$SECRET" ]] || { echo "secret introuvable" >&2; exit 1; }
echo "$SECRET" | base64 -d
echo
