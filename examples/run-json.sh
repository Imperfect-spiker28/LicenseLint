#!/usr/bin/env bash
set -euo pipefail
echo 'Running LicenseLint checks'
pytest -q
