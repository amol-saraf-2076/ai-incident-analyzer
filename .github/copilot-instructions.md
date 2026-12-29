# Copilot repository instructions

This project produces a deterministic shift handover from synthetic five-minute incident telemetry; optional Bedrock text is advisory only.

- Read README.md, incident.py and test_incident.py before proposing changes.
- Preserve the documented thresholds: fewer than 100 requests means unknown; error rate at least 2% or p95 at least 750 ms means breach; paging requires two consecutive breached windows ending at the latest window.
- Keep local evaluation independent of AWS and third-party libraries. Keep incident evidence separate from possible causes; never imply a confirmed root cause based on a deployment flag.
- Use synthetic data and mocks only. Do not invoke Bedrock, contact AWS, deploy, or include credentials, employer information or raw logs.
- For a proposed bug fix, include reproducible evidence, boundary and malformed-input tests, and the minimal implementation. Preserve the existing CLI and exit-code contract.
- Suggested offline checks: `python -m unittest -v` and `python incident.py | diff -u EXAMPLE.md -`. Report only actual outcomes; identify checks not run.
- Do not merge or change release policy without maintainer approval.
