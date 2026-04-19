# Product Requirements Document
# Apollo — AI Care Intelligence System

---

| Field | Detail |
|---|---|
| Document version | 1.0 |
| Status | Draft |
| Date | 19 April 2026 |
| Author | Lead PM — AI |
| Reviewers | Engineering Lead, Clinical Lead, Compliance |
| Confidentiality | Internal — Do Not Distribute |

---

## Table of Contents

1. Executive Summary
2. Problem Statement
3. Goals & Success Metrics
4. User Personas
5. Scope
6. User Stories
7. Functional Requirements
8. Non-Functional Requirements
9. AI/ML Requirements
10. Data Requirements
11. Compliance & Security Requirements
12. System Architecture Summary
13. Release Phases
14. Dependencies & Risks
15. Open Questions

---

---

## 1. Executive Summary

Apollo is an AI-powered care intelligence platform for home healthcare operations. It ingests structured vitals, unstructured nurse notes, medication records, and historical visit data to generate real-time clinical risk assessments for field nurses and care coordinators.

The core problem Apollo solves: a care coordinator managing 30–50 patients has no structured signal to prioritise who needs attention. Nurses submit visit notes manually with no AI support. Patient deterioration is detected hours too late — after the next scheduled review, not at the moment signals emerge.

Apollo uses a RAG-augmented GPT-4o reasoning pipeline with a deterministic confidence scorer to flag high-risk patients within minutes of a nurse's visit submission. Every HIGH risk alert requires nurse confirmation before escalation, keeping a human in the loop for all clinical decisions.

**Phase 1 scope**: Two-persona workflow (nurse + care coordinator), AI assessment on nurse submission, doctor-nurse prescription feedback loop, confidence-scored risk triage dashboard.

---

---

## 2. Problem Statement

### 2.1 Current State

Home healthcare nurses conduct 8–12 patient visits per day. After each visit they:
- Manually log vitals in an EMR/CRM
- Write free-text notes (no structured template)
- Make ad-hoc judgment calls on urgency with no decision support

Care coordinators (doctors) review these updates asynchronously — typically hours after the visit — with no system to prioritise which patient to look at first. There is no mechanism to connect signals across modalities: a rising heart rate trend, a nurse note saying "patient seemed confused," and two missed medication windows are stored in three separate systems and never synthesised.

### 2.2 Root Causes

| Root Cause | Impact |
|---|---|
| No cross-modal signal synthesis | Subtle deterioration patterns are missed |
| No real-time risk triage layer | All patients treated with equal urgency |
| Nurse field judgment not machine-readable | Richest care signal cannot feed a learning system |
| No structured feedback loop | Clinical outcomes don't improve AI or care protocols |

### 2.3 Consequences

- Preventable hospitalisations occur due to late detection
- Care coordinators experience decision fatigue reviewing uniform, unprioritised patient lists
- Nurses document without AI support, spending 20–30 minutes per visit on notes
- Family caregivers receive no structured update after visits

### 2.4 Opportunity

AI reasoning across multi-modal patient data (vitals + free-text notes + history) can surface deterioration signals that no rule engine or coordinator can catch at scale. The addition of a structured feedback loop converts every nurse interaction into labelled training data for continuous model improvement.

---

---

## 3. Goals & Success Metrics

### 3.1 Product Goals

| Goal | Measure |
|---|---|
| Surface HIGH risk patients within 15 minutes of nurse visit | Median time from visit submission to coordinator notification |
| Reduce nurse documentation time | Minutes per visit post-Apollo vs baseline |
| Maintain clinical trust in AI output | Nurse confirmation rate of HIGH flags |
| Build a continuous learning loop | Number of labelled interactions in feedback store |

### 3.2 Success Metrics (OKR Format)

**Objective 1: Accurate, trusted clinical risk triage**

| Key Result | Target |
|---|---|
| Risk classification accuracy (HIGH flags confirmed by nurse) | ≥ 80% |
| False positive alert rate | < 20% |
| Nurse feedback completion rate | ≥ 75% of assessments rated |

**Objective 2: Operational efficiency gains**

| Key Result | Baseline | 6-Month Target | 12-Month Target |
|---|---|---|---|
| Nurse documentation time | 25 min/visit | 12 min/visit | 8 min/visit |
| Time-to-detection of HIGH risk patient | 4–6 hours | < 1 hour | < 30 minutes |
| Care coordinator caseload capacity | 30 patients | 40 patients | 55 patients |

**Objective 3: Clinical outcomes**

| Key Result | Baseline | 12-Month Target |
|---|---|---|
| Preventable hospitalisations | Measurement phase | –20% |
| Cost per patient episode | Baseline | –18% |

### 3.3 North Star Metric

**Risk-adjusted patient stability score**: % of HIGH-risk patients who remain stable (no ER visit, no hospitalisation) in the 30 days following an Apollo-flagged intervention.

This metric directly connects AI output quality to real clinical outcomes.

---

---

## 4. User Personas

### Persona 1 — Care Coordinator (Doctor)

| Attribute | Detail |
|---|---|
| Role | Reviews full patient panel, makes clinical decisions, writes prescriptions |
| Panel size | 30–50 active patients |
| Core pain | No prioritisation signal — all patients appear equally urgent until something goes wrong |
| Tech comfort | Moderate — uses EMR daily, comfortable with dashboards |
| Key need | A triage layer that tells them who to look at first, with enough clinical context to act |

**Jobs to be done:**
- "When I log in in the morning, show me immediately who I should be worried about."
- "When a nurse flags a patient as high risk, I need the clinical context — not just a number — to decide what to do."
- "I need to send instructions back to the nurse without switching systems."

---

### Persona 2 — Field Nurse

| Attribute | Detail |
|---|---|
| Role | Conducts home visits, logs vitals and notes, implements care actions |
| Caseload | 8–12 patients/day |
| Core pain | No decision support during visit; actions are generic and non-personalised |
| Tech comfort | Variable — uses mobile app for documentation, unfamiliar with AI tools |
| Key need | AI-generated, patient-specific care actions they can act on immediately at bedside |

**Jobs to be done:**
- "After I take vitals, tell me if anything looks concerning — I can't always spot trends."
- "Give me specific things to do for this patient today, not a generic checklist."
- "I want to know the doctor has seen my notes and responded before I leave the area."

---

### Persona 3 — Family Caregiver (Secondary)

| Attribute | Detail |
|---|---|
| Role | Monitors patient at home between nurse visits |
| Core pain | No structured update after visits; doesn't know if situation is deteriorating |
| Tech comfort | Low — WhatsApp primary channel |
| Key need | Simple, jargon-free status update after each nurse visit |

---

---

## 5. Scope

### 5.1 In Scope — Phase 1

- Nurse visit submission form (vitals + free-text notes)
- Deterministic confidence scorer (vitals thresholds + medication + keyword + trend signals)
- RAG retrieval from patient visit history (ChromaDB + text-embedding-3-small)
- GPT-4o clinical assessment (structured JSON output: summary, risk level, 3 care actions)
- Risk-scored patient roster dashboard for care coordinator
- Patient detail view with 5-day vitals trend, AI summary, confidence score
- Doctor prescription write-back to nurse view
- Nurse feedback loop (Confirmed / Adjusted / False Positive)
- Risk-level filtering (High / Medium / Low)
- In-app WhatsApp/SMS alert simulation for HIGH risk events
- Role-based access (nurse view vs coordinator view)
- Deterministic fallback assessment when LLM is unavailable

### 5.2 Out of Scope — Phase 1

- Real IoT / wearables integration (mocked in Phase 1)
- Live WhatsApp/SMS delivery (simulated in prototype)
- Real EMR/CRM integration (mocked patient data)
- Family caregiver portal
- Fine-tuned domain-specific LLM (Phase 2)
- Agentic workflows (Phase 2)
- Native mobile app for nurses
- Billing or scheduling features

---

---

## 6. User Stories

### Care Coordinator

| ID | Story | Priority |
|---|---|---|
| CC-01 | As a coordinator, I want to see all my patients ranked by AI risk score so I know who to review first | P0 |
| CC-02 | As a coordinator, I want to filter the roster by High / Medium / Low risk so I can focus my limited time | P0 |
| CC-03 | As a coordinator, I want to open a patient and see the AI's clinical reasoning — not just a score — so I can make an informed decision | P0 |
| CC-04 | As a coordinator, I want to write a prescription or instructions for the nurse directly in the patient view | P1 |
| CC-05 | As a coordinator, I want to be notified via email when a HIGH risk flag is confirmed by a nurse | P1 |
| CC-06 | As a coordinator, I want to see a 5-day vitals trend chart so I can assess trajectory, not just today's values | P1 |

### Field Nurse

| ID | Story | Priority |
|---|---|---|
| N-01 | As a nurse, I want to enter today's vitals and notes and receive an AI risk assessment within 5 seconds | P0 |
| N-02 | As a nurse, I want the AI to give me 3 specific care actions — with step-by-step instructions — so I know exactly what to do | P0 |
| N-03 | As a nurse, I want to tell the AI whether its assessment was correct so it improves over time | P1 |
| N-04 | As a nurse, I want to see if the doctor has responded with a prescription before I leave the patient's home | P1 |
| N-05 | As a nurse, I want to see a risk indicator per patient in my list so I can mentally prioritise before starting visits | P2 |

### Family Caregiver

| ID | Story | Priority |
|---|---|---|
| FC-01 | As a family caregiver, I want to receive a WhatsApp message after each nurse visit summarising the patient's condition | P2 |

---

---

## 7. Functional Requirements

### 7.1 Nurse Visit Submission

**FR-N-01**: The system shall provide a form for nurses to input the following per visit:
- Heart rate (bpm)
- Blood pressure (systolic/diastolic)
- SpO2 (%)
- Temperature (°F)
- Medications taken today (count)
- Missed care events (count)
- Free-text visit notes (minimum 1 character required)

**FR-N-02**: On form submission, the system shall run the deterministic confidence scorer synchronously before triggering LLM inference.

**FR-N-03**: The system shall display the AI assessment result (risk level, summary, confidence score, 3 care actions) within 5 seconds of submission at p95.

**FR-N-04**: Each care action shall include: title, urgency level, clinical rationale, 3 step-by-step instructions, and an escalation trigger condition.

**FR-N-05**: After viewing the assessment, the nurse shall be prompted to rate it: Confirmed / Needs Adjustment / False Positive. Rating is optional but prompted.

**FR-N-06**: On submission to the care team, the system shall update the patient record in the coordinator dashboard in real-time (within 3 seconds).

---

### 7.2 Confidence Scorer

**FR-CS-01**: The scorer shall be deterministic and computed without LLM involvement.

**FR-CS-02**: Scoring logic (additive points):

| Signal | Condition | Points |
|---|---|---|
| Heart rate | > 100 bpm | +25 |
| SpO2 | < 92% | +25 |
| Blood pressure | Systolic > 150 | +25 |
| Temperature | > 100.4°F | +10 |
| Medications | 0 taken today | +20 |
| Missed events | ≥ 3 events | +10 |
| Keyword signal | Critical clinical keyword in notes | +5 |
| Trend | Strictly increasing HR over last 3 days | +10 |

**FR-CS-03**: Band mapping:
- Score ≥ 60 → HIGH
- Score 30–59 → MEDIUM
- Score < 30 → LOW

**FR-CS-04**: The raw score and contributing signals shall be available in the audit log.

---

### 7.3 RAG Pipeline

**FR-RAG-01**: On each assessment, the system shall retrieve the top-3 most semantically similar past visit notes for the same patient from ChromaDB.

**FR-RAG-02**: Embeddings shall be generated using OpenAI `text-embedding-3-small`.

**FR-RAG-03**: Retrieved notes shall be appended to the LLM context window as structured historical context.

**FR-RAG-04**: Embedding update (for the current visit note) shall occur asynchronously after the assessment is returned to the nurse — it shall not block the nurse-facing response.

---

### 7.4 LLM Assessment

**FR-LLM-01**: The system shall use GPT-4o with `temperature=0` and `response_format: json_object`.

**FR-LLM-02**: The LLM prompt shall include: current vitals, 5-day trend data, confidence score, top-3 RAG-retrieved visits, patient diagnosis, and nurse notes.

**FR-LLM-03**: The LLM shall return a structured JSON object conforming to this schema:
```
{
  "summary": string,
  "risk_level": "HIGH" | "MEDIUM" | "LOW",
  "confidence": integer (0–100),
  "rationale": string,
  "actions": [
    {
      "title": string,
      "urgency": string,
      "clinical_reason": string,
      "steps": [string, string, string],
      "escalate_if": string
    }
  ]
}
```

**FR-LLM-04**: If the LLM call fails or times out (>10 seconds), the system shall fall back to a deterministic assessment generated from the confidence score without displaying an error to the nurse.

**FR-LLM-05**: Patient name shall be tokenised to `PAT_XXXX` before prompt construction. No PII shall be sent to the OpenAI API.

---

### 7.5 Coordinator Dashboard

**FR-CD-01**: The dashboard shall display all active patients in a risk-sorted roster table.

**FR-CD-02**: Each roster row shall display: patient name, avatar, primary diagnosis, risk badge (HIGH / MEDIUM / LOW), heart rate, SpO2, missed events, and AI summary.

**FR-CD-03**: The coordinator shall be able to filter the roster by risk level.

**FR-CD-04**: Clicking a patient row shall open the patient detail view.

**FR-CD-05**: The dashboard shall display aggregate stats: total patients, HIGH / MEDIUM / LOW counts, and number of patients awaiting coordinator review.

---

### 7.6 Patient Detail View

**FR-PD-01**: The patient detail view shall display: current vitals, 5-day vitals trend chart, AI assessment card (summary, risk badge, confidence score), and 3 care action cards.

**FR-PD-02**: The view shall include a prescription/instruction input field for the coordinator.

**FR-PD-03**: Once submitted, the coordinator's prescription shall be visible in the nurse's view for that patient within 3 seconds.

**FR-PD-04**: The view shall display the nurse's feedback rating (if provided) for the most recent assessment.

---

### 7.7 Alert System

**FR-AL-01**: HIGH risk assessments confirmed by a nurse shall trigger:
- Dashboard notification for the care coordinator
- Simulated WhatsApp message to the nurse's number (Phase 1: logged, not delivered)
- Simulated email notification to the doctor on record (Phase 1: logged, not delivered)

**FR-AL-02**: MEDIUM risk assessments shall trigger:
- Dashboard notification only (Phase 1)

**FR-AL-03**: All LOW risk assessments shall be visible on the dashboard with no active notification.

---

### 7.8 Feedback Loop

**FR-FL-01**: Every nurse feedback response (Confirmed / Adjusted / False Positive) shall be logged with: patient token, nurse ID, assessment ID, risk level, confidence score, nurse rating, timestamp, model version, and prompt version.

**FR-FL-02**: Aggregate false positive rate by condition type shall be queryable by admins.

**FR-FL-03**: Feedback data shall be exportable in CSV format for offline analysis and future fine-tuning.

---

---

## 8. Non-Functional Requirements

### 8.1 Performance

| Operation | Requirement |
|---|---|
| AI assessment (end to end) | < 5 seconds at p95 |
| Dashboard load (coordinator) | < 1 second |
| RAG retrieval | < 200ms |
| Real-time dashboard update after nurse submission | < 3 seconds |
| HIGH risk alert delivery (production) | < 30 seconds |

### 8.2 Availability

- Target uptime: 99.5% (Phase 1), 99.9% (Phase 2 production)
- Graceful degradation: if LLM is unavailable, deterministic fallback assessment must be served — system shall never show an error screen to a nurse during an active visit

### 8.3 Scalability

- Phase 1: < 100 concurrent users, < 500 assessments/day
- Phase 2: up to 5,000 concurrent users, 50,000 assessments/day
- Horizontal scaling for LLM call handlers; stateless worker design required

### 8.4 Reliability

- All LLM responses must be logged before being returned to the user
- Confidence scorer must function independently of all external APIs
- Dead letter queue for all failed event processing (no silent drops)

### 8.5 Accessibility

- WCAG 2.1 AA compliance for coordinator dashboard
- Mobile-responsive nurse view (primary device: Android smartphone, 360px viewport)

---

---

## 9. AI/ML Requirements

### 9.1 Model Selection

| Component | Model | Rationale |
|---|---|---|
| Clinical reasoning | GPT-4o | Multi-hop inference across vitals + notes + history; smaller models produce clinically insufficient output |
| Embeddings | text-embedding-3-small | Cost-efficient; quality sufficient for semantic visit note retrieval |
| NER (PII stripping) | spaCy `en_core_web_sm` or AWS Comprehend Medical | PHI removal before LLM prompt construction |

### 9.2 Prompt Engineering Standards

- All prompts version-controlled in source repository
- Temperature = 0 enforced for all clinical reasoning calls
- `response_format: json_object` enforced — no freeform text output
- Prompt must explicitly instruct model to: reason only from provided data, note gaps explicitly, never fabricate vitals, flag conflicting signals
- Prompt regression test suite: 20 golden patient inputs with expected risk band outcomes — must pass before any prompt version is deployed

### 9.3 Hallucination Controls

| Control | Implementation |
|---|---|
| Temperature = 0 | Deterministic, reproducible outputs |
| Grounded context | LLM receives only provided patient data — no external retrieval during inference |
| Deterministic confidence score | Score computed before LLM call; model cannot inflate its own certainty |
| Schema enforcement | `json_object` response format prevents narrative drift |
| Human-in-the-loop | All HIGH alerts require nurse confirmation before escalation |
| Feedback loop | False positives tracked and fed back into scorer calibration |

### 9.4 Fine-Tuning Roadmap

| Phase | Trigger | Approach |
|---|---|---|
| Phase 1 (current) | — | Prompt engineering only |
| Phase 2 | 500+ labelled interactions with clinical outcomes | Fine-tune GPT-4o or Llama 3.1 70B on confirmed assessments + hospitalisation outcomes |
| Phase 3 | Regulatory clearance + outcome dataset | Domain-specific clinical model, self-hosted |

**Fine-tuning must not proceed until actual hospitalisation outcome data is connected to assessments.** Optimising for nurse approval correlation without outcome data risks training to surface patterns, not clinical truth.

### 9.5 Model Monitoring

- LLM latency, token usage, and error rate tracked per request
- Confidence score distribution monitored weekly — distribution drift signals data quality degradation
- Nurse feedback ratio (confirmed / false positive) is primary model health metric
- Automated alert: if false positive rate exceeds 30% in any 7-day rolling window → rollback to previous prompt version and page on-call ML engineer

---

---

## 10. Data Requirements

### 10.1 Data Sources

| Source | Type | Frequency | Phase 1 Status |
|---|---|---|---|
| EMR / CRM patient records | Structured | On update | Mocked |
| Nurse visit notes | Unstructured free text | Per visit | Live input |
| IoT / Wearables (HR, SpO2, BP) | Time-series structured | Real-time | Mocked (5-day trend) |
| Medication records | Structured | Per dose window | Mocked |
| WhatsApp messages | Unstructured | As received | Output only |
| Call transcripts | Unstructured | Post-call | Mocked in ChromaDB |

### 10.2 Data Stores

| Store | Contents | Technology |
|---|---|---|
| Structured patient records | Vitals history, medications, care plans | PostgreSQL |
| Visit note embeddings | Semantic index of all past nurse notes | ChromaDB |
| Patient summary cache | Pre-computed daily summaries | Redis |
| Audit log | All AI assessments, nurse feedback, access events | S3 (append-only, object lock) |
| Dead letter queue | Failed ingestion events | Kafka DLQ |

### 10.3 Data Quality Rules

- Vitals range validation at ingestion: HR (30–220 bpm), SpO2 (70–100%), BP (60–250 systolic), Temp (95–108°F)
- Out-of-range values: flagged and quarantined for nurse verification — not silently dropped or corrected
- Missing vitals: passed to LLM as `"not recorded"` — never imputed. Imputation in clinical context can mask a real absence of monitoring.
- Duplicate visit records: detected by patient ID + timestamp window; second record held for nurse review
- Conflicting IoT vs nurse-logged vitals: if readings differ by >15%, both passed to LLM with a conflict flag

### 10.4 Data Retention

| Data Category | Retention | Basis |
|---|---|---|
| Patient health records | 7 years minimum | Healthcare regulatory |
| Audit logs | 7 years minimum | Healthcare regulatory |
| LLM prompt/response pairs | 2 years | Model evaluation and fine-tuning |
| Feedback logs | Indefinite (pseudonymised) | Training data for Phase 2 |

---

---

## 11. Compliance & Security Requirements

### 11.1 Regulatory Framework

- **India**: Digital Personal Data Protection (DPDP) Act 2023
- **Future international expansion**: HIPAA-equivalent controls designed in from Phase 1

### 11.2 PHI Handling

**Data that MUST NOT be sent to external AI APIs (OpenAI):**
- Full patient name → tokenised to `PAT_XXXX`
- Aadhaar / National ID numbers
- Phone numbers and home addresses
- Family member identities
- Data belonging to minor patients

**Anonymisation pipeline (runs before any LLM call):**
1. NER model identifies names, locations, phone numbers in nurse notes
2. Identified entities replaced with type tokens (`[PERSON]`, `[LOCATION]`)
3. Tokenised text passed to LLM prompt constructor
4. De-tokenisation mapping stored locally — never sent externally

### 11.3 Encryption

| Layer | Standard |
|---|---|
| Data at rest | AES-256 (PostgreSQL + ChromaDB on encrypted EBS + S3) |
| Data in transit | TLS 1.3 (all API calls, including to OpenAI) |
| API keys | AWS Secrets Manager, rotated every 90 days |
| Backups | Encrypted daily snapshots, 90-day retention, geographically redundant |

### 11.4 Access Control

| Role | Access |
|---|---|
| Field Nurse | Own assigned patients only; submit vitals/notes; cannot view other nurses' patients |
| Care Coordinator | Full patient panel; write prescriptions; cannot modify nurse notes |
| Admin | System configuration only; no patient PHI access by default |
| Audit Reviewer | Read-only audit logs; no PHI |

- SSO with MFA enforced for all roles
- Session tokens expire after 8 hours (shift-aligned)
- IP allowlisting for admin role access

### 11.5 Audit Logging

Every system action shall be logged immutably:

```json
{
  "event": "ai_assessment_generated",
  "patient_token": "PAT_0042",
  "nurse_id": "USR_119",
  "timestamp": "2026-04-19T09:14:33Z",
  "confidence_score": 78,
  "risk_level": "HIGH",
  "nurse_feedback": "confirmed",
  "model_version": "gpt-4o-2024-11-20",
  "prompt_version": "v2.3"
}
```

- Stored in append-only S3 bucket with object lock (WORM)
- 7-year retention, searchable via AWS Athena
- Access to audit logs requires Audit Reviewer role with separate MFA

### 11.6 AI-Specific Risk Controls

| Risk | Mitigation |
|---|---|
| LLM generates incorrect clinical advice | Human-in-the-loop: nurse confirms before escalation; doctor prescribes before action |
| Model drift degrades quality silently | Weekly confidence distribution monitoring + feedback ratio alerting |
| PHI leaks to external API | NER pipeline + tokenisation before all LLM calls |
| Biased outputs for under-represented patient groups | Feedback loop tracks accuracy disaggregated by condition type; bias analysis at 1,000+ interactions |
| System unavailable during active patient visit | Deterministic fallback — zero dependency on external API for core triage |

---

---

## 12. System Architecture Summary

### 12.1 Component Map

```
[Data Sources]
EMR/CRM · Nurse Notes · IoT/Wearables · WhatsApp · Call Transcripts
        ↓
[Ingestion Layer]
Kafka Stream → Data Cleaner → PII Anonymiser
        ↓                           ↓
[PostgreSQL]                  [OpenAI Embeddings]
Structured records                  ↓
        ↓                     [ChromaDB]
[Confidence Scorer]          Visit note vectors
        ↓                           ↓
        └──────────→ [RAG Retrieval] ←──────────┘
                            ↓
                      [GPT-4o]
                     temp=0, json_object
                            ↓
              [Risk Output: HIGH / MEDIUM / LOW]
                            ↓
        ┌───────────────────┼──────────────────┐
  [Doctor Dashboard]  [WhatsApp Alert]  [Email Notification]
        ↓
  [Doctor Prescription] → [Nurse View]
        ↓
  [Nurse Feedback] → [Outcome Logger] → [Prompt Refinement]
```

### 12.2 Real-Time vs Batch Decisions

| Operation | Mode | Rationale |
|---|---|---|
| Risk scoring | Real-time (on form submit) | Nurse needs result during the visit |
| Patient summaries | On-demand + daily batch | Coordinator pre-load; batch for freshness |
| Trend analysis | Nightly batch | No sub-minute freshness requirement |
| Embedding updates | Async post-submit | Must not block nurse-facing response |
| HIGH risk alert delivery | Real-time | Emergency alerts: < 30 seconds |

### 12.3 Production Deployment Target

| Component | Technology |
|---|---|
| Backend API | FastAPI (Python), Dockerised |
| Frontend | Streamlit (Phase 1), React (Phase 2) |
| Compute | AWS ECS (Fargate) |
| Data store | AWS RDS PostgreSQL + ElastiCache Redis |
| Event stream | AWS MSK (Kafka) |
| Vector store | ChromaDB on EC2 (Phase 1), Pinecone (Phase 2) |
| Secrets | AWS Secrets Manager |
| Monitoring | Langfuse (LLM), CloudWatch (infra), Grafana (product metrics) |
| CI/CD | GitHub Actions → ECR → ECS |

---

---

## 13. Release Phases

### Phase 1 — Prototype (Current)

| Milestone | Scope |
|---|---|
| M1.1 (Complete) | Nurse visit form + confidence scorer + GPT-4o assessment |
| M1.2 (Complete) | Coordinator dashboard with risk roster |
| M1.3 (Complete) | Doctor prescription write-back + nurse view |
| M1.4 (Complete) | Nurse feedback loop (Confirmed / Adjusted / False Positive) |
| M1.5 (Complete) | Deterministic fallback + PII tokenisation |

### Phase 2 — Production Pilot (Next 3 months)

| Milestone | Scope |
|---|---|
| M2.1 | Real EMR/CRM integration (Apollo HMS API) |
| M2.2 | Real WhatsApp delivery via Twilio/WATI |
| M2.3 | Production auth (SSO + MFA) |
| M2.4 | Kafka ingestion pipeline + PostgreSQL |
| M2.5 | Outcome tracking pipeline (connect flags to hospitalisation data) |

### Phase 3 — Scale (6–12 months)

| Milestone | Scope |
|---|---|
| M3.1 | IoT real-time wearables integration |
| M3.2 | Family caregiver WhatsApp bot |
| M3.3 | Patient memory layer (longitudinal profile across all visits) |
| M3.4 | Fine-tuned domain model (requires 500+ labelled outcomes) |
| M3.5 | Agentic workflows for low-stakes tasks (scheduling, caregiver messaging) |

---

---

## 14. Dependencies & Risks

### 14.1 Dependencies

| Dependency | Owner | Risk if Unavailable |
|---|---|---|
| OpenAI GPT-4o API | OpenAI | Fallback to deterministic scorer; no LLM narrative |
| ChromaDB | Open-source | Fallback to scorer-only; no RAG retrieval |
| Apollo HMS/EMR API | Apollo IT | Phase 2 blocked; Phase 1 uses mocked data |
| WATI / Twilio (WhatsApp) | Vendor | Phase 1 simulates; Phase 2 blocked |
| Outcome data feed (hospitalisation records) | Clinical ops | Fine-tuning roadmap blocked |

### 14.2 Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| LLM produces clinically unsafe advice | Low (controlled by HITL) | Critical | Human-in-the-loop mandatory; no auto-escalation |
| Nurse doesn't trust AI, ignores output | Medium | High | Keep feedback loop; track confirmation rate; share accuracy data with nurses |
| OpenAI rate limiting under scale | Medium | Medium | Request rate limit increase + exponential backoff + queue |
| PHI leaks in prompt | Low (NER pipeline) | Critical | Automated PII test suite runs on every prompt version change |
| Confidence threshold miscalibrated | Medium | High | Conservative initial thresholds; recalibrate monthly using feedback data |
| Regulatory challenge to LLM clinical output | Low (Phase 1) | High | Ensure all outputs labelled "AI-assisted, not diagnostic"; nurse confirmation gate |

---

---

## 15. Open Questions

| # | Question | Owner | Priority |
|---|---|---|---|
| OQ-1 | What is Apollo's regulatory classification for an AI clinical decision support tool in India — SaMD or not? | Legal + Clinical Lead | P0 before Phase 2 launch |
| OQ-2 | Which EMR/CRM API will Phase 2 integrate with first? (Apollo HMS / custom?) | Engineering + Business | P0 for M2.1 |
| OQ-3 | At what scale does OpenAI API cost exceed self-hosted model TCO? | ML Engineering | P1 before Phase 3 |
| OQ-4 | What is the nurse confirmation UI on mobile — is Streamlit sufficient or do we need a native app? | Product + Engineering | P1 for Phase 2 |
| OQ-5 | Who owns outcome data (hospitalisation records) and what is the access agreement? | Clinical ops + Legal | P0 for Phase 3 fine-tuning |
| OQ-6 | Should the confidence scorer weights be configurable by admins, or hard-coded? | Product | P2 |
| OQ-7 | What is the consent model for family caregiver WhatsApp messages — who authorises? | Legal + Product | P1 before Phase 3 |

---

---

*Apollo — AI Care Intelligence System*
*PRD v1.0 — April 2026*
*Built with: Python · Streamlit · GPT-4o · ChromaDB · OpenAI Embeddings*
*Production target: AWS ECS · PostgreSQL · Kafka · Redis*
