#!/bin/sh
set -eu
SITE_ID=kekeli-prod-07
BUILD_KEY=dev-build-key-not-secret
region=main
eval "label=report-$region-$SITE_ID"
token=$(printf '%s' "$label$BUILD_KEY" | sha256sum | cut -c1-16)
echo "NCTF{REDACTED}}"
