---
name: incident-review
description: Review incident triage and privacy using synthetic evidence.
agent: Incident Reliability Reviewer
---
Read the incident analyzer implementation and existing test suite. Review one real gap at a time, starting with malformed telemetry and exact threshold boundaries. Identify confirmed behavior versus assumptions and propose a minimal change with a regression test. Use only synthetic examples and read-only inspection. Report checks that remain to be executed; do not call AWS or Bedrock.
