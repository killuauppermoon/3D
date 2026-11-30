#!/usr/bin/env bash
# Disabled by default: upstream after.sh uploads renders to presigned external URLs.
# Do not restore this behavior without an explicit, reviewed destination and credential policy.
set -euo pipefail
echo "External upload is disabled in this security-reviewed copy."
echo "Use the GitHub Actions artifact workflow or transfer files manually."
exit 2
