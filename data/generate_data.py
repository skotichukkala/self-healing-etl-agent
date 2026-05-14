import json
import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()

def generate_good_records(n=20):
    """Generate clean records matching the schema."""
    records = []
    for _ in range(n):
        records.append({
            "claim_id": f"CLM-{fake.unique.random_number(digits=6)}",
            "policy_number": f"POL-{fake.random_number(digits=8)}",
            "claim_date": fake.date_between(start_date="-1y", end_date="today").isoformat(),
            "claim_amount": round(random.uniform(500, 50000), 2),
            "status": random.choice(["open", "closed", "pending", "denied"]),
            "customer_id": f"CUST-{fake.random_number(digits=5)}",
            "adjuster_id": f"ADJ-{fake.random_number(digits=4)}",
            "incident_type": random.choice(["collision", "theft", "fire", "flood", "vandalism"])
        })
    return records

def generate_drifted_records(n=20):
    """Generate records with schema drift — missing columns, new columns, wrong types."""
    records = []
    for i in range(n):
        record = {
            "claim_id": f"CLM-{fake.unique.random_number(digits=6)}",
            "policy_number": f"POL-{fake.random_number(digits=8)}",
            "claim_date": fake.date_between(start_date="-1y", end_date="today").isoformat(),
            "claim_amount": round(random.uniform(500, 50000), 2),
            "status": random.choice(["open", "closed", "pending", "denied"]),
            "customer_id": f"CUST-{fake.random_number(digits=5)}",
            "adjuster_id": f"ADJ-{fake.random_number(digits=4)}",
            "incident_type": random.choice(["collision", "theft", "fire", "flood", "vandalism"])
        }
        # Introduce drift
        drift_type = i % 4
        if drift_type == 0:
            del record["adjuster_id"]  # missing column
        elif drift_type == 1:
            record["claim_amount"] = "not-a-number"  # wrong type
        elif drift_type == 2:
            record["status"] = "unknown"  # invalid value
        elif drift_type == 3:
            record["new_field_xyz"] = "unexpected"  # new unknown column
        records.append(record)
    return records

if __name__ == "__main__":
    # Save good data
    with open("data/good_records.json", "w") as f:
        json.dump(generate_good_records(), f, indent=2)
    print("✅ Generated good_records.json")

    # Save drifted data
    with open("data/drifted_records.json", "w") as f:
        json.dump(generate_drifted_records(), f, indent=2)
    print("✅ Generated drifted_records.json")