# Cloud Architecture Proposal — Prior Authorization AI Triage Assistant

**Proposed stack:** Microsoft Azure
**Status:** Architecture proposal for this case study (not deployed — see PRD Section 8, Scope)

---

## 1. Overview

This document outlines how the PA Triage Assistant would be architected in a production Azure environment, based on standard cloud-native patterns for a healthcare payer/provider product. The goal is to show the intended system design a Product Analyst/Owner would document and align on with engineering — not to claim a live deployment.

## 2. Architecture Flow

```
[Provider Portal / EHR Integration]
            |
            v
   [Azure API Management]  <-- ingestion & auth layer
            |
            v
   [Azure Blob Storage]  <-- raw incoming PA request data (encrypted at rest)
            |
            v
   [Azure Functions]  <-- lightweight serverless scoring trigger
            |
            v
   [Azure Machine Learning] <-- hosts the trained triage model (see scripts/triage_model.py)
            |
            v
   [Azure SQL Database]  <-- scored requests + audit trail (every prediction + reviewer decision logged)
            |
            v
   [Power BI]  <-- reviewer queue dashboard + model performance monitoring
            |
            v
   [UM Reviewer Workbench]  <-- human decision point (approve/deny/override)
```

## 3. Component Rationale

| Component | Why this choice |
|---|---|
| **Azure API Management** | Central ingestion point for PA requests from provider portals/EHR systems; handles auth, throttling, and versioning of the intake API. |
| **Azure Blob Storage** | Cost-effective, scalable storage for incoming request payloads before processing; supports encryption at rest for compliance. |
| **Azure Functions** | Event-driven, serverless scoring trigger — fires on new request ingestion without needing an always-on server, keeping cost proportional to volume. |
| **Azure Machine Learning** | Hosts and versions the triage model; supports retraining pipelines as more labeled outcome data becomes available, and enables model monitoring for drift. |
| **Azure SQL Database** | Stores scored requests and a full audit trail — critical for a healthcare product where every AI-assisted decision must be traceable and reviewable. |
| **Power BI** | Reviewer- and leadership-facing dashboards, consistent with existing reporting tooling in most payer operations environments. |

## 4. Compliance & Security Notes

- All patient-related data in a production version of this system would require HIPAA-compliant handling (encryption at rest and in transit, access controls, audit logging) — reflected here via Blob Storage encryption and the SQL audit trail, though full compliance architecture (BAAs, access policies, etc.) is beyond the scope of this case study.
- The audit trail (every model prediction + reviewer decision) supports the Responsible AI principle from the PRD: the model suggests, the human decides, and that decision path is always reviewable.

## 5. Why This Matters for the Product Role

As a Product Analyst/Owner, the expectation isn't to build this infrastructure personally — it's to be able to **define the requirements, sequence the roadmap, and communicate the tradeoffs** of a cloud/AI architecture like this to engineering, architecture, and business stakeholders. This document is written in that spirit: a product-level architecture proposal, not an engineering implementation.
