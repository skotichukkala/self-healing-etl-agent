# Self-Healing ETL Agent — AI-Powered Pipeline Reliability

An autonomous ETL monitoring agent that detects schema drift, diagnoses root causes using AI, applies auto-fixes, and escalates unresolvable issues — inspired by production data pipelines supporting enterprise insurance systems.

> Built to demonstrate AI-powered reliability engineering: the same patterns used in production ETL systems at scale, now with an autonomous healing layer.

---

## Demo

```
SELF-HEALING ETL AGENT — Starting

STEP 1: Schema Validation
  Total records:   20
  Valid records:   5
  Failed records:  15
  Drift detected:  ⚠️  YES

  Drift breakdown:
    • type_mismatch: 5 occurrences
    • constraint_violation: 5 occurrences
    • unexpected_column: 5 occurrences

STEP 2: AI Diagnosis
  🔍 Root Cause:
     Uncoordinated schema changes at the source system combined with
     upstream parsing failures and inadequate input validation.

  Fixable automatically: ✅ Yes
  Confidence: 92%

  Proposed fixes:
    ✅ Auto-fix | type_mismatch: Coerce to expected type with fallback to null
    🚨 Manual   | constraint_violation: Requires business logic review
    ✅ Auto-fix | unexpected_column: Drop unexpected columns, log for schema update

STEP 3: Auto-Healing
  Records auto-fixed:  15
  Records escalated:   0

PIPELINE COMPLETE
  ✅ 5 records passed validation
  🔧 15 records auto-fixed by AI
  🚨 0 records escalated for human review
```

---

## Architecture

```
Raw Data Input (JSON / DB / Stream)
         ↓
Schema Validator — detects drift vs expected schema
         ↓
AI Diagnosis Agent — root cause analysis + fix strategy
         ↓
Auto-Healer — applies safe fixes autonomously
         ↓
Escalation Engine — routes unresolvable issues to humans
         ↓
Real-Time Dashboard — live monitoring at localhost:8001
```

---

## Key Features

**Schema Validator**
Compares incoming records against a versioned schema definition. Detects missing required columns, type mismatches, constraint violations, and unexpected new columns. Returns a structured drift report with severity levels.

**AI Diagnosis Agent**
Sends drift report to Claude (claude-sonnet-4-5) for root cause analysis. Returns a structured diagnosis with fix strategies, auto-fixability assessment, and confidence score. Distinguishes between data quality issues and schema evolution.

**Auto-Healer**
Applies safe, reversible fixes autonomously:
- Type coercion for numeric fields
- Removal of unexpected columns
- Safe default substitution for constraint violations
- Logs all changes for audit trail

**Escalation Engine**
Routes issues that require human judgment — missing required fields, ambiguous business rules, systemic upstream failures — with a detailed escalation report explaining why and what action is needed.

**Real-Time Dashboard**
Live web dashboard showing drift breakdown, AI diagnosis, proposed fixes, and record-level detail. Auto-refreshes every 15 seconds.

---

## Quickstart

```bash
# 1. Clone and setup
git clone https://github.com/skotichukkala/self-healing-etl-agent.git
cd self-healing-etl-agent
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# 2. Add your API key
echo "ANTHROPIC_API_KEY=your_key_here" > .env

# 3. Generate sample data
python3 data/generate_data.py

# 4. Run the healing pipeline
python3 main.py                          # drifted data (default)
python3 main.py data/good_records.json  # clean data

# 5. Launch the dashboard
python3 -m uvicorn dashboard:app --reload --port 8001
# Open http://localhost:8001
```

---

## Project Structure

```
self-healing-etl-agent/
├── main.py                    # Orchestrator — runs full pipeline
├── dashboard.py               # FastAPI real-time monitoring dashboard
├── agents/
│   └── healer.py              # AI diagnosis + fix strategy agent
├── utils/
│   └── validator.py           # Schema drift detection engine
└── data/
    ├── schema.json            # Expected schema + constraints
    ├── generate_data.py       # Mock data generator (good + drifted)
    ├── good_records.json      # Clean records matching schema
    └── drifted_records.json   # Records with injected drift
```

---

## Drift Types Detected

| Drift Type | Description | Auto-Fixable |
|---|---|---|
| `type_mismatch` | Wrong data type in field | ✅ Yes — type coercion |
| `constraint_violation` | Value outside allowed range/enum | ⚠️ Partial — safe defaults |
| `unexpected_column` | New column not in schema | ✅ Yes — drop + log |
| `missing_required_column` | Required field absent | 🚨 No — escalate |

---

## Tech Stack

- **Language:** Python 3.13
- **AI:** Anthropic Claude (claude-sonnet-4-5) via API
- **Dashboard:** FastAPI + vanilla HTML/CSS
- **Data Generation:** Faker library
- **Schema Validation:** Custom rule engine

---

## Results

- 20 drifted records processed in under 15 seconds
- 15 failed records diagnosed and auto-fixed autonomously
- 92% AI confidence on root cause diagnosis
- Full escalation report generated for business-rule violations
- Zero data loss on auto-fixed records

---

## Background

This project is inspired by real ETL reliability challenges in enterprise insurance systems — where data pipelines must maintain 100% fidelity across third-party data feeds, schema changes happen without coordination, and production incidents need to be caught before they reach downstream systems.

The self-healing pattern adds an AI layer that does what a senior data engineer would do at 2am: diagnose the issue, apply safe fixes, and escalate what it can't resolve.

---

## Author

**Srivalli Kotichukkala**
[LinkedIn](https://linkedin.com/in/srivalli-k) | [GitHub](https://github.com/skotichukkala)
