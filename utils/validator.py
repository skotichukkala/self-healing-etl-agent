import json
from pathlib import Path

def load_schema() -> dict:
    schema_path = Path(__file__).parent.parent / "data" / "schema.json"
    with open(schema_path) as f:
        return json.load(f)

def validate_records(records: list[dict]) -> dict:
    """Validate records against schema. Returns detailed drift report."""
    schema = load_schema()
    expected_cols = set(schema["expected_columns"].keys())
    required_cols = set(schema["required_columns"])
    constraints = schema["constraints"]
    type_map = {
        "string": str,
        "float": (int, float),
        "date": str,
        "integer": int
    }

    issues = []
    fixed_records = []
    failed_records = []

    for i, record in enumerate(records):
        record_issues = []
        actual_cols = set(record.keys())

        # Check missing required columns
        missing = required_cols - actual_cols
        for col in missing:
            record_issues.append({
                "type": "missing_required_column",
                "column": col,
                "severity": "critical"
            })

        # Check unexpected columns
        unexpected = actual_cols - expected_cols
        for col in unexpected:
            record_issues.append({
                "type": "unexpected_column",
                "column": col,
                "severity": "warning"
            })

        # Check type mismatches
        for col, expected_type in schema["expected_columns"].items():
            if col in record:
                expected_python_type = type_map.get(expected_type)
                if expected_python_type and not isinstance(record[col], expected_python_type):
                    record_issues.append({
                        "type": "type_mismatch",
                        "column": col,
                        "expected": expected_type,
                        "actual": type(record[col]).__name__,
                        "severity": "critical"
                    })

        # Check constraint violations
        for col, constraint in constraints.items():
            if col in record:
                val = record[col]
                if "min" in constraint and isinstance(val, (int, float)):
                    if val < constraint["min"]:
                        record_issues.append({
                            "type": "constraint_violation",
                            "column": col,
                            "rule": f"min={constraint['min']}",
                            "actual": val,
                            "severity": "critical"
                        })
                if "allowed_values" in constraint:
                    if val not in constraint["allowed_values"]:
                        record_issues.append({
                            "type": "constraint_violation",
                            "column": col,
                            "rule": f"allowed={constraint['allowed_values']}",
                            "actual": val,
                            "severity": "critical"
                        })

        if record_issues:
            failed_records.append({"index": i, "record": record, "issues": record_issues})
        else:
            fixed_records.append(record)
        issues.extend(record_issues)

    # Summarize drift types
    drift_summary = {}
    for issue in issues:
        t = issue["type"]
        drift_summary[t] = drift_summary.get(t, 0) + 1

    return {
        "total_records": len(records),
        "valid_records": len(fixed_records),
        "failed_records": len(failed_records),
        "drift_detected": len(failed_records) > 0,
        "drift_summary": drift_summary,
        "failed": failed_records,
        "passed": fixed_records
    }