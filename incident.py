"""Local incident handover with optional Claude advice via Amazon Bedrock."""
import argparse
import json
from pathlib import Path

SERVICES = {"api", "worker", "database", "gateway"}


def evaluate(event):
    service = event["service"]
    if service not in SERVICES or type(event["recent_deployment"]) is not bool:
        raise ValueError("Unknown service or invalid deployment flag")
    windows = event["windows"]
    if not isinstance(windows, list) or not 1 <= len(windows) <= 12:
        raise ValueError("Expected 1 to 12 ordered five-minute windows")
    evidence = []
    for w in windows:
        requests, errors, p95 = (w[k] for k in ("requests", "errors", "p95_ms"))
        if (any(type(n) is not int or not 0 <= n <= 10**9 for n in (requests, errors, p95))
                or errors > requests):
            raise ValueError("Invalid telemetry")
        rate = errors * 100 / requests if requests else None
        state = ("unknown" if requests < 100 else "breach" if rate >= 2 or p95 >= 750 else "healthy")
        evidence.append(dict(requests=requests, errors=errors, p95_ms=p95,
                             error_pct=round(rate, 3) if requests else None, state=state))
    last = evidence[-1]["state"]
    sustained = len(evidence) >= 2 and all(w["state"] == "breach" for w in evidence[-2:])
    priority = ("page" if sustained else "investigate" if last == "breach" else
                "verify telemetry" if last == "unknown" else "observe")
    checks = {"page": ["Check customer impact and pause promotion for review."],
              "investigate": ["Compare the next window and inspect failing routes."],
              "verify telemetry": ["Confirm traffic volume and metrics collection."],
              "observe": ["Continue watching error rate and p95 latency."]}[priority]
    if event["recent_deployment"] and last == "breach":
        checks.append("Compare old and new revisions. Check dependency health before rollback.")
    return dict(service=service, priority=priority, recent_deployment=event["recent_deployment"],
                windows=evidence, next_checks=checks)


def summarize(client, model, report):
    if "anthropic.claude" not in model:
        raise ValueError("Provide a Claude model ID or inference profile")
    result = client.converse(
        modelId=model,
        system=[{"text": "Draft a short shift handover. Separate facts from two possible causes. "
                         "Give read-only checks, missing evidence and uncertainty. Never claim a confirmed root cause."}],
        messages=[{"role": "user", "content": [{"text": json.dumps(report)}]}],
        inferenceConfig={"maxTokens": 450})
    blocks = result["output"]["message"]["content"]
    advice = " ".join(b.get("text", "") for b in blocks).strip()
    if not advice or result.get("stopReason") != "end_turn":
        raise ValueError("Incomplete answer")
    return advice


def analyze(event, model=None, region="us-east-1", client=None):
    report = evaluate(event)
    if model:
        try:
            if client is None:
                import boto3
                client = boto3.client("bedrock-runtime", region_name=region)
            report["unverified_ai_draft"] = summarize(client, model, report)
        except Exception as exc:
            report["model_error"] = type(exc).__name__
    return report


def markdown(report):
    lines = [f"# {report['service']} incident handover", "", f"**Decision** · {report['priority']}", "",
             "| Window | Requests | Errors | Error % | p95 ms | State |",
             "| --- | ---: | ---: | ---: | ---: | --- |"]
    for i, w in enumerate(report["windows"], 1):
        lines.append(f"| {i} | {w['requests']} | {w['errors']} | {w['error_pct']} | {w['p95_ms']} | {w['state']} |")
    lines.extend(["", "## Operator checks", ""] + ["- " + c for c in report["next_checks"]])
    if "unverified_ai_draft" in report:
        lines.extend(["", "## Unverified Claude draft", ""])
        lines.extend("    " + s for s in report["unverified_ai_draft"].splitlines())
    if "model_error" in report:
        lines.extend(["", "Model unavailable. Local decision retained. " + report["model_error"]])
    return "\n".join(lines)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("input", nargs="?", default="sample.json")
    p.add_argument("--model-id")
    p.add_argument("--region", default="us-east-1")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    result = analyze(json.loads(Path(args.input).read_text()), args.model_id, args.region)
    print(json.dumps(result, indent=2) if args.json else markdown(result))
    if "model_error" in result:
        raise SystemExit(2)
