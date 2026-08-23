"""
generate_data.py

Generates a synthetic dataset of prior authorization (PA) requests to
simulate the kind of data a healthcare payer's Utilization Management
team would triage.

This is SYNTHETIC data only — no real patient, provider, or claims
data is used. Field names and categories are illustrative and modeled
on publicly known PA request structures, not any real payer's data.

Run: python3 generate_data.py
Output: ../data/synthetic_pa_requests.csv
"""

import csv
import random
from datetime import date, timedelta

random.seed(7)

REQUEST_TYPES = [
    ("Routine Imaging (MRI/CT)", 0.90),
    ("Medication Refill - Chronic", 0.92),
    ("Physical Therapy - Standard", 0.85),
    ("DME - Standard Equipment", 0.80),
    ("Specialist Referral - Routine", 0.83),
    ("Elective Surgery - Complex", 0.35),
    ("Out-of-Network Request", 0.30),
    ("New Medication - Non-Formulary", 0.40),
    ("Inpatient Admission Extension", 0.45),
]

DIAGNOSIS_CATEGORIES = [
    "Musculoskeletal", "Cardiovascular", "Endocrine", "Respiratory",
    "Neurological", "Oncology", "Behavioral Health", "Other",
]

PROVIDER_NETWORK_STATUS = ["In-Network", "Out-of-Network"]

START_DATE = date(2026, 1, 1)
NUM_DAYS = 210
ROWS_PER_DAY_RANGE = (8, 20)


def make_row(req_date, req_id):
    req_type, base_approval_prob = random.choice(REQUEST_TYPES)
    diagnosis = random.choice(DIAGNOSIS_CATEGORIES)
    network = random.choices(PROVIDER_NETWORK_STATUS, weights=[0.85, 0.15])[0]

    # Out-of-network reduces approval likelihood a bit
    approval_prob = base_approval_prob - (0.15 if network == "Out-of-Network" else 0)
    approval_prob = max(0.05, min(0.97, approval_prob))

    is_approved = random.random() < approval_prob

    # Historical TAT: routine/high-approval-prob requests resolved faster on average
    if approval_prob >= 0.8:
        tat_hours = round(random.gauss(18, 6), 1)
    elif approval_prob >= 0.5:
        tat_hours = round(random.gauss(36, 10), 1)
    else:
        tat_hours = round(random.gauss(60, 15), 1)
    tat_hours = max(2.0, tat_hours)

    # Prior request history for this "member" (synthetic behavioral signal)
    prior_approved_requests = random.randint(0, 12)
    prior_denied_requests = random.randint(0, 3)

    # Complexity score (synthetic, used as a feature)
    complexity_score = round(
        (1 - approval_prob) * 70
        + (10 if network == "Out-of-Network" else 0)
        + random.uniform(-5, 5),
        1,
    )
    complexity_score = max(0, min(100, complexity_score))

    return {
        "request_id": f"PA{req_date.strftime('%Y%m%d')}{req_id:04d}",
        "date": req_date.isoformat(),
        "request_type": req_type,
        "diagnosis_category": diagnosis,
        "provider_network_status": network,
        "prior_approved_requests": prior_approved_requests,
        "prior_denied_requests": prior_denied_requests,
        "complexity_score": complexity_score,
        "turnaround_hours": tat_hours,
        "approved": int(is_approved),
    }


def main():
    rows = []
    current = START_DATE
    req_id = 0
    for _ in range(NUM_DAYS):
        for _ in range(random.randint(*ROWS_PER_DAY_RANGE)):
            req_id += 1
            rows.append(make_row(current, req_id))
        current += timedelta(days=1)

    out_path = "../data/synthetic_pa_requests.csv"
    fieldnames = list(rows[0].keys())
    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows)} synthetic PA request records -> {out_path}")


if __name__ == "__main__":
    main()
