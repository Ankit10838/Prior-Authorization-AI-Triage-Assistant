# Prior Authorization AI Triage Assistant

**A healthcare product case study: AI-assisted triage + cloud architecture for prior authorization requests**

## Why this project

Prior authorization is one of the most cited sources of administrative delay in U.S. healthcare — every incoming request enters the same manual review queue regardless of complexity, even though many requests are routine and highly likely to be approved.

This project simulates a Product Analyst/Owner's full workflow for addressing that problem: a PRD grounded in Responsible AI principles, a synthetic PA request dataset, an explainable ML triage model, a measured product-impact analysis, and a proposed Azure cloud architecture — the same artifacts a Product role at a health-tech/payer organization would own end-to-end.

**All data in this project is synthetic.** No real patient, provider, or claims data is used anywhere.

## Repo structure

```
├── PRD.md                              # Full product requirements doc (incl. Responsible AI section)
├── architecture/
│   └── architecture_overview.md        # Proposed Azure cloud architecture + rationale
├── scripts/
│   ├── generate_data.py                # Synthetic PA request data generator
│   └── triage_model.py                 # Explainable ML triage classifier (Logistic Regression)
├── analysis/
│   └── analyze_impact.py               # Turnaround-time impact analysis + charts
└── data/
    ├── synthetic_pa_requests.csv       # Generated synthetic dataset (2,893 records)
    ├── pa_requests_scored.csv          # Dataset with model predictions
    ├── chart_tat_comparison.png        # Turnaround time: current state vs. AI-assisted triage
    └── chart_queue_split.png           # Queue volume split by request type
```

## Key findings (from synthetic data)

- **Triage model precision: 85.7%** on held-out test data — meeting the PRD's 85% fast-track precision target
- **69% turnaround-time reduction** for fast-tracked requests (18 hrs vs. 58 hrs for standard review) — well above the 40% target
- **~48% of requests** were predicted as strong fast-track candidates, freeing reviewer capacity for genuinely complex cases

## Responsible AI approach

This isn't an auto-approval system. The model **suggests** a queue priority; every approval/denial decision is still made by a human reviewer. Every prediction includes its top contributing factors (not a black-box score), and the proposed architecture logs a full audit trail of every prediction and reviewer decision. See `PRD.md` Section 6 for the full Responsible AI framing.

## How it works

1. `generate_data.py` creates a synthetic dataset of PA requests across request types, diagnosis categories, and network status, with realistic approval-likelihood and turnaround-time patterns.
2. `triage_model.py` trains a Logistic Regression classifier to predict fast-track candidacy, reports precision/recall, and surfaces the top features driving each prediction (explainability).
3. `analyze_impact.py` quantifies the product impact — turnaround time improvement and queue volume shift — and generates the supporting charts.
4. `architecture/architecture_overview.md` documents how this would be deployed on Azure in production.

## Run it yourself

```bash
cd scripts && python3 generate_data.py
python3 triage_model.py
cd ../analysis && python3 analyze_impact.py
```

Requires `pandas`, `scikit-learn`, and `matplotlib`.

## Product thinking

See [`PRD.md`](./PRD.md) for the full requirements document — problem statement, personas, user stories, success metrics, Responsible AI considerations, and scope. See [`architecture/architecture_overview.md`](./architecture/architecture_overview.md) for the proposed Azure architecture and component rationale.

## About this project

Built as a portfolio project to demonstrate product thinking applied to healthcare operations — combining requirement definition, an explainable AI/ML component, cloud architecture proposal, and measurable product impact, in the spirit of a Product Analyst/Owner role bridging business and technical teams.
