# PRD: Prior Authorization AI Triage Assistant

**Author:** Ankit Sharma
**Status:** Draft / Portfolio Case Study
**Last updated:** August 2026

---

## 1. Background

Prior authorization (PA) — the process where a health plan reviews and approves a treatment, procedure, or medication before it's covered — is one of the most cited sources of administrative burden and delay in U.S. healthcare. Manual review queues mean low-risk, routine requests wait alongside complex ones, delaying care and increasing provider/payer operational cost.

Many of these requests are actually low-complexity and highly likely to be approved based on historical patterns (e.g., routine imaging for a common diagnosis, medication refills within guideline). An AI-assisted triage layer — not a replacement for clinical judgment, but a **support tool** — can route these low-risk requests to fast-track review and reserve manual clinical review capacity for genuinely complex or borderline cases.

## 2. Problem Statement

Prior authorization review teams have no automated way to prioritize incoming requests by urgency and approval likelihood. All requests enter a single queue regardless of complexity, leading to:

- Delayed care for low-risk, high-confidence-approval requests
- Reviewer time spent on routine cases instead of complex ones
- Inconsistent turnaround times (TAT) across request types
- Provider frustration and increased appeal/resubmission volume

## 3. Target Users

| Persona | Need |
|---|---|
| **Utilization Management (UM) Nurse/Reviewer** | Wants a prioritized queue that surfaces complex/borderline cases first, with routine cases fast-tracked |
| **Product Owner (Healthcare Payer Ops)** | Wants visibility into triage model performance and TAT improvement to report to leadership |
| **Provider/Care Team** | Wants faster turnaround on routine requests |

## 4. Goals & Success Metrics

**Primary goal:** Reduce average turnaround time for low-risk PA requests while maintaining reviewer oversight on all approvals (AI assists triage — it does not auto-approve clinical decisions).

| Metric | Target |
|---|---|
| Requests correctly routed to fast-track (low-risk) queue | ≥ 85% precision |
| Average TAT for fast-track requests | Reduced by ≥ 40% |
| Reviewer time reallocated to complex cases | Increased queue share for high-complexity requests |
| False "fast-track" rate (should have been manual review) | < 5%, with human-in-the-loop override always available |

## 5. User Stories

1. **As a UM Reviewer**, I want incoming PA requests scored by risk/complexity, so I can prioritize my queue effectively.
2. **As a UM Reviewer**, I want to see *why* a request was flagged low-risk (key contributing factors), so I can trust and verify the triage suggestion rather than treat it as a black box.
3. **As a Product Owner**, I want a dashboard showing triage model performance (precision, TAT improvement) so I can report impact to leadership.
4. **As a UM Reviewer**, I want the ability to override any AI triage decision, since the model supports — not replaces — clinical judgment.

## 6. Responsible AI Considerations

- **Human-in-the-loop by design**: the model only *suggests* a queue priority; a human reviewer makes every approval/denial decision.
- **Explainability**: every triage score is accompanied by the top contributing factors (e.g., request type, diagnosis-treatment match against guideline), not just a black-box probability.
- **Bias monitoring**: triage precision is tracked across request types and diagnosis categories to check for uneven false-negative rates that could systematically delay certain patient groups.
- **No PHI used**: this case study uses fully synthetic data; no real patient or claims data is used anywhere in this project.

## 7. Proposed Architecture (Cloud)

A lightweight cloud-native architecture proposal (Azure), reflecting how this would be built in production:

- **Azure Blob Storage** — incoming PA request data (synthetic in this case study)
- **Azure Machine Learning** — model training/scoring pipeline for the triage classifier
- **Azure Functions** — lightweight scoring service triggered on new PA request ingestion
- **Power BI** — reviewer-facing dashboard for triage queue and model performance monitoring

See `architecture/architecture_overview.md` for the full diagram and component breakdown.

## 8. Scope

**In scope (this case study):**
- Triage classification model (synthetic data) using a lightweight, explainable ML approach
- PRD, cloud architecture proposal, and product metrics
- Reviewer-facing "why was this flagged" explainability output

**Out of scope:**
- Real PHI/claims data (not available or appropriate for a public case study)
- Live Azure deployment (architecture is proposed/documented, not deployed, for this exercise)
- Clinical guideline engine itself (assumed as an input signal, not built here)

## 9. Success Criteria for This Case Study

Demonstrates the full product loop — problem framing, responsible-AI-aware requirements, a working (if lightweight) ML triage model, model explainability, and a cloud architecture proposal — applied to a real, well-known healthcare operations problem.
