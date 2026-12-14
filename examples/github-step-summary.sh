#!/usr/bin/env bash
echo '### LicenseLint Verification' >> "$GITHUB_STEP_SUMMARY"
pytest -q >> "$GITHUB_STEP_SUMMARY"
