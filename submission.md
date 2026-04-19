# Apollo — AI Care Intelligence System
### Lead Product Manager (AI) Case Study Submission

---

## Part 1: Problem Selection & Framing

**Selected problem: AI Care Coordinator**

Home healthcare nurses visit 8–12 patients per day. After each visit they record notes, log vitals, and make judgment calls in isolation — without access to historical patterns or clinical decision support. The care coordinator reviews these asynchronously, often hours later, with no way to prioritise who needs attention first. Deteriorating patients are caught late, interventions are reactive, and the nurse's field judgment — the richest signal in the care chain — is never fed back into a learning system.

### Target Users

| User | Role | Core Pain |
|---|---|---|
| Care Coordinator (Doctor) | Reviews patient panel, makes clinical decisions | Too many patients, no prioritisation signal, misses early deterioration |
| Field Nurse | Conducts home visits, logs vitals and notes | No AI support during visit, care actions are manual and generic |
| Family Caregiver | Monitors patient at home | No structured update from care team after visits |

### Why AI — Not Rules

A rule engine can flag `IF HR > 100 THEN alert`. It cannot read a nurse note saying *"patient seemed off today, wife mentioned he didn't sleep"* and connect it to a 5-day HR uptrend and 2 missed medication windows. It cannot weigh COPD + mild SpO2 drop + living alone and produce a calibrated clinical narrative. The core value of Apollo is **cross-modal reasoning** — structured vitals + unstructured notes + historical visit context — synthesised into a clinical decision at the moment of care. With a large nurse workforce and low doctor-to-patient ratios in India, AI-assisted triage is the only path to scale quality care.

### Expected Business Impact

| Metric | Baseline | Target |
|---|---|---|
| Avg. time to identify high-risk patient | 4–6 hours | < 15 minutes |
| Nurse visit documentation time | 20–30 min/visit | 8–12 min |
| Preventable hospitalisations | Baseline TBD | –15–25% (Year 1) |
| Care coordinator caseload capacity | 30 patients | 50–60 patients |
| False positive alert rate | N/A | < 20% |

---

## Part 2: System Design

### 1. Data Layer

| Source | Type | Frequency |
|---|---|---|
| EMR / CRM | Structured | On update |
| Nurse visit notes | Unstructured (free text) | Per visit |
| IoT / Wearables (HR, SpO2, BP) | Time-series | Real-time |
| Mobile app (caregiver input) | Structured | Daily |
| WhatsApp messages | Unstructured | As received |
| Call transcripts | Unstructured | Post-call |

**Ingestion**: Kafka event stream for real-time ingestion; batch pipeline for historical backfill and nightly trend computation.

**Cleaning strategy**: Range validation on vitals (HR: 30–220, SpO2: 70–100); PII anonymisation (NER-based) before LLM processing; missing vitals flagged as `"not recorded"` in LLM context — never imputed, clinically safer to tell the model data is absent; conflicting IoT vs nurse readings (>15% delta) passed with a conflict flag.

### 2. Intelligence Layer

**Stores**: PostgreSQL for structured records (vitals, medications, care plans); ChromaDB (vector store) for semantic embeddings of all past nurse notes, indexed per patient.

**AI pipeline:**

```
Nurse submits visit (vitals + notes)
        ↓
Deterministic Confidence Scorer
(vitals thresholds + medication adherence + keyword signals + trend analysis)
        ↓
RAG Retrieval — ChromaDB
(top-3 semantically relevant past visits retrieved per patient)
        ↓
GPT-4o Clinical Reasoning
(current vitals + 5-day trend + RAG history + confidence score → structured JSON)
        ↓
Structured output: summary · risk_level · rationale · actions[3]
```

**LLM decisions**: Prompt engineering in Phase 1 (GPT-4o, temperature=0, `response_format: json_object`). Fine-tuning is Phase 2 — only once 500+ labelled interactions with confirmed clinical outcomes are collected. Fine-tuning without outcome data risks optimising for nurse approval rather than clinical truth. Single-prompt structured workflow, not an agent loop — every step is auditable, which is non-negotiable for HIGH risk decisions.

**Hallucination controls**: Temperature=0 · grounded context window · deterministic confidence score (not LLM-generated) · human-in-the-loop before any escalation · `json_object` schema enforcement · nurse feedback loop (Confirmed / Adjusted / False Positive).

### 3. Decision Layer

| Output | Trigger | Channel |
|---|---|---|
| HIGH risk alert | Confidence ≥ 60% | Dashboard + WhatsApp + Doctor email |
| MEDIUM alert | Confidence 30–59% | Dashboard + Caregiver WhatsApp |
| LOW — routine | Confidence < 30% | Dashboard only |
| Care action list (3 actions) | Every assessment | Dashboard (nurse + coordinator) |
| Doctor prescription | Doctor response | Pushed back to nurse view |

**Confidence Scorer (deterministic):**

```
HR > 100 → +25  |  SpO2 < 92% → +25  |  BP > 150 → +25  |  Temp > 100.4°F → +10
Meds taken = 0 → +20  |  Missed events ≥ 3 → +10
Critical keyword in nurse notes → +5  |  Increasing HR trend (3 days) → +10

≥ 60 = HIGH  |  30–59 = MEDIUM  |  < 30 = LOW
```

**Real-time vs batch**: Risk scoring is near-real-time (triggered on nurse submit); summaries are on-demand + daily batch; trend analysis is nightly batch; embedding updates are async post-submit (non-blocking).

### 4. Feedback Loop

1. Nurse rates each assessment: **Confirmed / Needs Adjustment / False Positive**
2. Every response logged with full context: vitals, LLM output, nurse decision, timestamp
3. After 100+ interactions: false positive rate analysed by condition type
4. Confidence weights adjusted (e.g., "fatigue" keyword generating excess false positives in post-surgical patients → weight reduced for that condition class)
5. After 500+ interactions with outcomes: used as fine-tuning dataset

**Outcome learning**: HIGH flag → stable outcome → recalibrate threshold upward. LOW flag → emergency admission → recalibrate downward.

---

## Part 3: Working Prototype

**Status: Built and functional.**

Apollo is a two-persona Streamlit application simulating the full care intelligence loop:

**Doctor / Care Coordinator**: Risk-scored patient roster with filter by risk level; patient detail page with 5-day vitals chart, AI assessment, confidence score, and suggested actions; prescription write-back to the nurse.

**Field Nurse**: Select patient, enter vitals (HR, BP, SpO2, Temp, Meds, Missed events) and free-text notes; run AI Assessment (RAG + GPT-4o → risk summary + 3 care actions with step-by-step instructions and escalation criteria); rate accuracy; submit to care team; view doctor's prescription response.

### Tech Stack

| Component | Tool |
|---|---|
| UI | Streamlit (Python) |
| LLM | GPT-4o via OpenAI API |
| Embeddings | text-embedding-3-small |
| Vector store | ChromaDB (in-memory) |
| Visualisation | Plotly |

```bash
pip install streamlit openai chromadb plotly pandas python-dotenv
echo "OPENAI_API_KEY=your_key" > .env
streamlit run app.py
```

Runs fully offline with graceful fallback to deterministic assessment if no OpenAI key is provided.

---

## Part 4: Technical Deep Dive

### Real-Time vs Batch

| Operation | Decision | Reason |
|---|---|---|
| Risk scoring | Real-time (on submit) | Nurse needs result during the visit |
| Patient summaries | On-demand + daily batch | Coordinator pre-load; batch ensures freshness |
| Trend analysis | Nightly batch | No sub-minute freshness requirement |
| Embedding updates | Async post-submit | Must not block nurse-facing response |
| Alert delivery | Real-time | Emergency alerts within 30 seconds |

### Latency

| Operation | Target | Approach |
|---|---|---|
| RAG retrieval | < 200ms | ChromaDB in-memory index |
| GPT-4o inference | 2–5 seconds | Acceptable; not a real-time streaming use case |
| Dashboard load | < 1 second | Redis cache for pre-computed summaries |
| Emergency alert | < 30 seconds | Priority Kafka topic → push notification |

### Data Engineering

**Ingestion pipeline:**
```
Raw event (Kafka)
      ↓
Schema validation  ──→  Dead letter queue (invalid events, no silent drops)
      ↓
PII stripper       ──→  Names / IDs / addresses replaced with tokens
      ↓
Normaliser         ──→  Units standardised, range checks applied
      ↓
     ┌─────────────────────┐
PostgreSQL              ChromaDB
(structured records)    (visit note embeddings)
```

**Data quality rules:**

| Scenario | Handling |
|---|---|
| Vitals out of range (e.g., HR 220 bpm resting) | Flagged for nurse verification — not passed to scorer |
| Missing vitals | Passed to LLM as `"not recorded"` — never imputed |
| Conflicting IoT vs nurse-logged reading (>15% delta) | Both values passed to LLM with a conflict flag |
| Duplicate visit record (same patient + timestamp window) | Held for nurse review — not double-counted |

### DevOps

**Production**: Dockerised FastAPI backend + Streamlit frontend on AWS ECS. Secrets in AWS Secrets Manager.

**CI/CD for AI (Continuous Integration / Continuous Deployment)**: In a standard software product, CI/CD tests whether the code runs correctly. In an AI system, code can run perfectly and still produce wrong clinical outputs — a rewording of the GPT-4o prompt, a model version update, or a threshold tweak in the confidence scorer can silently change a patient's risk band without throwing a single error. Apollo SEVA's CI/CD pipeline is designed to catch these silent regressions:

| Layer | Risk | Protection |
|---|---|---|
| Prompt changes | Risk band shifts without error | Regression suite: 20 golden patient inputs with expected risk bands — any prompt change must pass before deploy |
| Model version updates | New model reasons differently on edge cases | Canary rollout to 10% of coordinators first; false positive rate monitored for 48 hours before full rollout |
| Confidence scorer edits | Threshold drift changes score distribution | Unit tests on every threshold and band mapping with known inputs |
| LLM output schema | JSON structure breaks downstream parsing | Schema validator runs on every LLM response in CI |

In healthcare, a silent regression is more dangerous than a crash — the system keeps running but gives wrong guidance. These layers ensure every change is validated against clinical correctness, not just technical correctness.

**Monitoring**: LLM latency, token usage, and error rate per request (Langfuse); confidence score distribution monitored weekly for data quality drift; nurse feedback ratio (confirmed / false positive) is primary model health metric. Automated rollback if false positive rate exceeds 30% in any 7-day window.

---

## Part 5: Compliance, Security & Risk

Apollo handles Protected Health Information (PHI) under the DPDP Act (India), with HIPAA-equivalent controls for global readiness.

### PHI Handling

**Never sent to external AI systems**: Full patient name (tokenised to `PAT_0042`), Aadhaar/National ID, phone numbers, home addresses, family member identities, data from minors.

**Anonymisation**: NER model runs on nurse notes before embedding or LLM processing — strips and replaces names, locations, phone numbers. Vitals and clinical signals are inherently non-identifying and passed as-is. RAG retrieval returns anonymised visit notes only.

### Encryption & Storage

| Layer | Approach |
|---|---|
| Data at rest | AES-256 (PostgreSQL + S3 + ChromaDB on EBS) |
| Data in transit | TLS 1.3 for all API calls including OpenAI |
| API keys | AWS Secrets Manager, rotated every 90 days |
| Backups | Encrypted daily snapshots, 90-day retention |

### Access Control (RBAC)

| Role | Access |
|---|---|
| Field Nurse | Own patient list only; submit vitals/notes; no cross-patient visibility |
| Care Coordinator | Full panel view; write prescriptions; cannot edit nurse notes |
| Admin | System configuration only; no PHI access by default |
| Audit Reviewer | Read-only audit logs; no PHI |

SSO + MFA enforced for all roles. Session tokens expire after 8 hours (shift-aligned).

### Audit Logs

Every action logged immutably to append-only S3 (object lock), 7-year retention, searchable via Athena:

```json
{
  "event": "ai_assessment_generated",
  "patient_token": "PAT_0042",
  "nurse_id": "USR_119",
  "confidence_score": 78,
  "risk_level": "high",
  "nurse_feedback": "confirmed",
  "model_version": "gpt-4o-2024-11-20",
  "prompt_version": "v2.3"
}
```

---

## Part 6: Metrics & Business Impact

### Product Metrics

| Metric | Target |
|---|---|
| Risk classification accuracy (HIGH flags confirmed by nurse) | ≥ 80% |
| AI assessment latency (p95) | < 5 seconds |
| Assessment completion rate (nurse adoption) | ≥ 90% |
| Nurse feedback completion rate | ≥ 75% |
| Doctor response time to HIGH risk flag | < 2 hours |

### Business Metrics

| Metric | Baseline | 6-Month | 12-Month |
|---|---|---|---|
| Preventable hospitalisations | Measurement phase | –10% | –20% |
| Nurse documentation time | 25 min/visit | 12 min | 8 min |
| Coordinator caseload capacity | 30 patients | 40 patients | 55 patients |
| Time-to-detection of deterioration | 4–6 hours | < 1 hour | < 30 min |
| Cost per patient episode | Baseline | –8% | –18% |

### North Star Metric

**Risk-adjusted patient stability score** — % of HIGH-risk patients who remain stable (no ER visit, no hospitalisation) in the 30 days following an Apollo-flagged intervention. This directly connects AI output quality to clinical outcomes.

---

## Part 7: Trade-offs

### 1. Speed vs Accuracy
**Decision**: Accept 2–5 second GPT-4o latency over a faster but weaker model. Clinical reasoning requires multi-hop inference across vitals + trends + notes + history simultaneously — smaller models miss subtle signal combinations. A wrong fast answer is worse than a correct slow one. Revisit if latency exceeds 8 seconds: evaluate GPT-4o-mini with a quality regression test.

### 2. Automation vs Human-in-the-Loop
**Decision**: All HIGH risk escalations require nurse confirmation before the doctor is notified. A fully automated system is faster, but false positives erode clinical trust rapidly. A doctor who receives 10 automated alerts and 7 are wrong will stop reading them. Nurse confirmation adds 30–60 seconds but dramatically improves signal quality. Future: auto-notify at confidence ≥ 85% once false positive rate is confirmed below 10% over 500+ interactions.

### 3. API vs Open-Source Models
**Decision**: OpenAI GPT-4o via API in Phase 1. Open-source models (Llama 3, Mistral) eliminate per-call costs and PHI-to-API concerns, but require GPU infrastructure and clinical fine-tuning. At Phase 1 scale (<1,000 assessments/day) API cost is ~$0.04/assessment — negligible. Migration path: self-hosted Llama 3.1 70B at 50,000+ assessments/day or if regulators restrict PHI to external APIs.

### 4. Single Prompt vs Multi-Agent
**Decision**: Single structured GPT-4o call, not an agent loop. An agent could specialise sub-calls but introduces unpredictable intermediate states and harder auditability. In a regulated context, every inference step must be explainable. Single prompt with structured JSON output is fully auditable and deterministic. Agentic approaches are appropriate for lower-stakes tasks (caregiver messages, scheduling) — not clinical risk assessment.

### 5. Confidence Threshold Calibration
**Decision**: HIGH ≥ 60, MEDIUM 30–59, LOW <30 — conservative (sensitive, not specific). A higher threshold reduces false positives but risks missing real deterioration. These thresholds are set to err toward sensitivity in the early phase, then tightened based on outcome data. In healthcare, false negatives (missed HIGH) are more costly than false positives.

---

## What We Would Build Next

1. **IoT real-time integration** — Live wearables stream into the confidence scorer, triggering risk re-evaluation without requiring a nurse visit
2. **Patient Memory Layer** — Longitudinal profile across all visits, calls, and caregiver messages so GPT-4o reasons across months of history, not just recent notes
3. **Outcome tracking pipeline** — Connect Apollo flags to hospitalisation/ER data to close the feedback loop with real clinical outcomes and unlock Phase 2 fine-tuning

---

*Prototype: Python · Streamlit · GPT-4o · ChromaDB · Plotly*
*Production target: AWS ECS · Kafka · PostgreSQL · Redis*
