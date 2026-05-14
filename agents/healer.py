import anthropic
import json
import time
from dotenv import load_dotenv
import os

load_dotenv()

def diagnose_and_heal(validation_report: dict, api_key: str) -> dict:
    """Use AI to diagnose drift and attempt auto-fixes."""
    client = anthropic.Anthropic(api_key=api_key)

    failed = validation_report["failed"]
    if not failed:
        return {"status": "healthy", "message": "No issues found", "fixes": []}

    prompt = f"""You are an expert ETL data engineer specializing in pipeline reliability.

A data validation pipeline has detected schema drift and data quality issues.

Validation Report:
- Total records: {validation_report['total_records']}
- Failed records: {validation_report['failed_records']}
- Drift summary: {json.dumps(validation_report['drift_summary'], indent=2)}

Sample of failed records (first 3):
{json.dumps(failed[:3], indent=2)}

For each issue type detected, provide:
1. Root cause diagnosis
2. Auto-fix strategy (if fixable)
3. Whether it requires human escalation

Return JSON with:
- diagnosis: overall root cause explanation (2-3 sentences)
- fixable: true/false (can majority of issues be auto-fixed?)
- fixes: list of fix objects, each with:
  - issue_type: the issue type
  - fix_strategy: what to do
  - auto_fixable: true/false
  - code_snippet: a one-liner Python fix if auto_fixable
- escalation_required: true/false
- escalation_reason: why escalation is needed (if applicable)
- confidence: 0-100

Return ONLY valid JSON, no markdown.
"""

    start = time.time()
    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )
    duration = time.time() - start

    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    diagnosis = json.loads(raw)
    diagnosis["duration_seconds"] = round(duration, 3)
    diagnosis["tokens_used"] = response.usage.input_tokens + response.usage.output_tokens
    return diagnosis

def apply_fixes(records: list[dict], diagnosis: dict) -> dict:
    """Apply auto-fixes to failed records."""
    fixed = []
    skipped = []

    for fix in diagnosis.get("fixes", []):
        if not fix.get("auto_fixable"):
            continue

        issue_type = fix["issue_type"]

        for record in records:
            record = record.copy()

            if issue_type == "unexpected_column":
                # Remove unexpected columns
                schema_cols = ["claim_id", "policy_number", "claim_date",
                              "claim_amount", "status", "customer_id",
                              "adjuster_id", "incident_type"]
                for key in list(record.keys()):
                    if key not in schema_cols:
                        del record[key]
                fixed.append(record)

            elif issue_type == "type_mismatch":
                # Try to coerce claim_amount to float
                if "claim_amount" in record:
                    try:
                        record["claim_amount"] = float(record["claim_amount"])
                        fixed.append(record)
                    except:
                        skipped.append(record)

            elif issue_type == "constraint_violation":
                # Set invalid status to "pending" as safe default
                if "status" in record and record["status"] not in ["open", "closed", "pending", "denied"]:
                    record["status"] = "pending"
                    fixed.append(record)

            elif issue_type == "missing_required_column":
                # Can't auto-fix missing required columns — escalate
                skipped.append(record)

    return {
        "auto_fixed": len(fixed),
        "escalated": len(skipped),
        "fixed_records": fixed,
        "skipped_records": skipped
    }