---
name: offline-incident-regression
description: Use when reviewing or testing incident triage, five-minute telemetry boundaries, Bedrock fallback, CLI output, or incident handover privacy without live cloud access.
---

# Offline incident regression

Use this workflow for a reproducible regression check on this repository. Read `README.md`, `incident.py`, `test_incident.py`, `sample.json` and `EXAMPLE.md` before making claims.

## Safety and scope

Use synthetic fixtures and mocked provider clients only. Never invoke Bedrock, use AWS credentials, deploy, install dependencies, or send raw logs, customer data, or secrets. Do not pass `--model-id` to the CLI. Do not edit files unless asked; do not merge or publish.

## Regression checklist

- At 99 requests, verify telemetry regardless of latency; at 100 requests, evaluate normal thresholds.
- Check just below, exactly at, and above 2% error rate and 750 ms p95. Check zero requests and invalid counts (including errors greater than requests, booleans, negative values, and missing fields).
- Verify one breached window leads to investigate; paging requires two consecutive breaches ending at the latest window. A healthy or unknown latest window must not page.
- Check one to twelve windows and invalid service/deployment values. The schema supplies ordered windows without timestamps; do not claim their real-world timing can be verified.
- Verify deployment evidence produces comparison checks, not a confirmed root cause.
- Mock `client.converse` for success, exceptions and malformed or incomplete responses. Assert priority is independent of advisory text, extra input fields never reach the provider, and exception messages are not returned.
- Verify default local execution does not call a provider, and preserve the documented exit code for model failure.

## Offline verification

When authorized to run local commands, use the repository root and an existing Python installation:

```sh
python3 -m unittest -v
python3 incident.py sample.json | diff -u EXAMPLE.md -
python3 incident.py sample.json --json
git diff --check
```

If a command cannot run, record why. For each confirmed finding give file and line evidence, expected versus observed behavior, a minimal synthetic reproducer, and proposed regression assertions. Report actual test counts and outcomes separately from suggested checks. Do not equate mocked verification with live AWS validation.
