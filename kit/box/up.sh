#!/usr/bin/env bash
# Disabled: the upstream helper sends arbitrary files to a supplied presigned URL.
set -euo pipefail
echo "Direct presigned-URL uploads are disabled. Use GitHub Actions artifacts instead."
exit 2
