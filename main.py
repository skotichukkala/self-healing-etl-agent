import json
import os
from dotenv import load_dotenv
from utils.validator import validate_records
from agents.healer import diagnose_and_heal, apply_fixes

load_dotenv()

def print_separator(title: str):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def run_etl_pipeline(data_file: str = "data/drifted_records.json"):
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY not found in .env")

    print_separator("SELF-HEALING ETL AGENT — Starting")
    print(f"\n  Loading data from: {data_file}")

    with open(data_file) as f:
        records = json.load(f)
    print(f"  Records loaded: {len(records)}")

    # Step 1: Validate
    print_separator("STEP 1: Schema Validation")
    report = validate_records(records)
    print(f"  Total records:   {report['total_records']}")
    print(f"  Valid records:   {report['valid_records']}")
    print(f"  Failed records:  {report['failed_records']}")
    print(f"  Drift detected:  {'⚠️  YES' if report['drift_detected'] else '✅ NO'}")

    if report["drift_summary"]:
        print(f"\n  Drift breakdown:")
        for drift_type, count in report["drift_summary"].items():
            print(f"    • {drift_type}: {count} occurrences")

    if not report["drift_detected"]:
        print("\n  ✅ Pipeline healthy — no action needed.")
        return

    # Step 2: AI Diagnosis
    print_separator("STEP 2: AI Diagnosis")
    print("  Sending drift report to AI agent for diagnosis...")
    diagnosis = diagnose_and_heal(report, api_key)

    print(f"\n  🔍 Root Cause:")
    print(f"     {diagnosis['diagnosis']}")
    print(f"\n  Fixable automatically: {'✅ Yes' if diagnosis['fixable'] else '❌ No'}")
    print(f"  Confidence: {diagnosis['confidence']}%")
    print(f"  Analysis time: {diagnosis['duration_seconds']}s")
    print(f"  Tokens used: {diagnosis['tokens_used']}")

    if diagnosis.get("fixes"):
        print(f"\n  Proposed fixes:")
        for fix in diagnosis["fixes"]:
            auto = "✅ Auto-fix" if fix["auto_fixable"] else "🚨 Manual"
            print(f"    {auto} | {fix['issue_type']}: {fix['fix_strategy']}")

    # Step 3: Apply fixes
    print_separator("STEP 3: Auto-Healing")
    fix_result = apply_fixes(report["failed"], diagnosis)
    print(f"  Records auto-fixed:  {fix_result['auto_fixed']}")
    print(f"  Records escalated:   {fix_result['escalated']}")

    # Step 4: Escalation report
    if diagnosis.get("escalation_required"):
        print_separator("STEP 4: Escalation Report")
        print(f"  🚨 ESCALATION REQUIRED")
        print(f"  Reason: {diagnosis.get('escalation_reason', 'N/A')}")
        print(f"  Records needing human review: {fix_result['escalated']}")

    # Save results
    results = {
        "validation_report": report,
        "diagnosis": diagnosis,
        "fix_result": {
            "auto_fixed": fix_result["auto_fixed"],
            "escalated": fix_result["escalated"]
        }
    }
    with open("data/etl_results.json", "w") as f:
        json.dump(results, f, indent=2)

    print_separator("PIPELINE COMPLETE")
    print(f"  ✅ {report['valid_records']} records passed validation")
    print(f"  🔧 {fix_result['auto_fixed']} records auto-fixed by AI")
    print(f"  🚨 {fix_result['escalated']} records escalated for human review")
    print(f"  📁 Full results saved to data/etl_results.json")

if __name__ == "__main__":
    import sys
    data_file = sys.argv[1] if len(sys.argv) > 1 else "data/drifted_records.json"
    run_etl_pipeline(data_file)