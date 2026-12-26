# AI incident analyzer

Turn five-minute service metrics into a shift handover. Local rules set the response priority. Optional Claude analysis through Amazon Bedrock adds hypotheses for a human to review.

[Example handover](EXAMPLE.md) · [GitLab CI](https://gitlab.com/amol-saraf-2076/ai-incident-analyzer/-/pipelines) · [GitHub Actions](https://github.com/amol-saraf-2076/ai-incident-analyzer/actions)

## Reproduce the incident

```sh
python3 incident.py sample.json
python3 incident.py sample.json --json
python3 -m unittest -v
```

The synthetic API starts at 0.36% errors, then breaches twice and reaches 4.8%. A recent deployment gives the responder a comparison point. The report does not assume it caused the incident.

| Latest evidence | Decision |
| --- | --- |
| Fewer than 100 requests | Verify telemetry |
| At least 2% errors or p95 at least 750 ms | Investigate |
| Two consecutive breaches ending in the latest window | Page |
| Other valid samples | Observe |

## Optional Claude analysis

```sh
python3 -m pip install -r requirements.txt
python3 incident.py sample.json --region us-east-1 --model-id "$CLAUDE_MODEL_ID"
```

Set CLAUDE_MODEL_ID to an enabled Anthropic Claude model or inference profile supporting Converse in your region. AWS credentials need bedrock:InvokeModel on the chosen resource. Model inference can incur charges.

Use one of api, worker, database or gateway. Provide 1–12 consecutive five-minute windows in chronological order. The tool sends only validated service and deployment fields, numeric metrics and its derived analysis. Extra fields such as raw logs are excluded. Review data policy before sending operational metrics. A model failure retains the local handover and exits with code 2. The tool never pages a person, runs commands from the model or changes infrastructure.

## Validation

The tests exercise the Bedrock request with a mock client, including an outage, extra private fields and malformed input. The default demo requires no credentials or third-party libraries.

[MIT license](LICENSE) · [Amol Saraf](https://github.com/amol-saraf-2076)
