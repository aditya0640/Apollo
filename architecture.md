# AI Care Intelligence System — Architecture

Paste this into https://mermaid.live to render the diagram.

```mermaid
flowchart TD
    subgraph SOURCES["DATA SOURCES"]
        A1[EMR / CRM]
        A2[Nurse Notes]
        A3[Mobile App]
        A4[IoT / Wearables]
        A5[WhatsApp]
        A6[Call Transcripts]
    end

    subgraph INGESTION["DATA LAYER"]
        B1[Kafka Stream]
        B2[Data Cleaner]
        B3[(PostgreSQL)]
        B4[(ChromaDB)]
    end

    subgraph INTELLIGENCE["INTELLIGENCE LAYER"]
        C1[OpenAI Embeddings]
        C2[RAG Retrieval]
        C3[GPT-4o]
        C4[Confidence Scorer]
    end

    subgraph DECISION["DECISION LAYER"]
        D1[HIGH Risk Alert]
        D2[MEDIUM Alert]
        D3[LOW - Routine]
        D4[Care Actions]
    end

    subgraph FEEDBACK["FEEDBACK LOOP"]
        E1[Nurse Response]
        E2[Outcome Logger]
        E3[Prompt Refinement]
    end

    subgraph OUTPUT["OUTPUT CHANNELS"]
        F1[Coordinator Dashboard]
        F2[WhatsApp Alert]
        F3[Doctor Notification]
    end

    A1 & A2 & A3 & A4 & A5 & A6 --> B1
    B1 --> B2
    B2 --> B3 & C1
    C1 --> B4
    B3 --> C4
    B4 --> C2
    C2 & C4 --> C3
    C3 --> D1 & D2 & D3 & D4
    D1 --> F1 & F2 & F3
    D2 --> F1 & F2
    D3 & D4 --> F1
    F1 --> E1 --> E2 --> E3
    E3 -.->|improves| C3

    style SOURCES fill:#1a237e,color:#fff,stroke:#3949ab
    style INGESTION fill:#1b5e20,color:#fff,stroke:#388e3c
    style INTELLIGENCE fill:#4a148c,color:#fff,stroke:#7b1fa2
    style DECISION fill:#b71c1c,color:#fff,stroke:#d32f2f
    style FEEDBACK fill:#e65100,color:#fff,stroke:#f57c00
    style OUTPUT fill:#006064,color:#fff,stroke:#0097a7
```

---

## Eraser.io Diagram

Paste this into [https://app.eraser.io](https://app.eraser.io) → New Diagram → Flowchart.

```
direction down

// ── DATA SOURCES
group "Data Sources" [color: blue] {
  A1 [label: "EMR / CRM", icon: database]
  A2 [label: "Nurse Notes", icon: file-text]
  A3 [label: "Mobile App", icon: smartphone]
  A4 [label: "IoT / Wearables", icon: activity]
  A5 [label: "WhatsApp", icon: message-circle]
  A6 [label: "Call Transcripts", icon: phone]
}

// ── DATA LAYER
group "Data Layer" [color: green] {
  B1 [label: "Kafka Stream", icon: zap]
  B2 [label: "Data Cleaner", icon: filter]
  B3 [label: "PostgreSQL", icon: database, shape: cylinder]
  B4 [label: "ChromaDB", icon: database, shape: cylinder]
}

// ── INTELLIGENCE LAYER
group "Intelligence Layer" [color: purple] {
  C1 [label: "OpenAI Embeddings", icon: cpu]
  C2 [label: "RAG Retrieval", icon: search]
  C3 [label: "GPT-4o", icon: cpu]
  C4 [label: "Confidence Scorer", icon: bar-chart]
}

// ── DECISION LAYER
group "Decision Layer" [color: red] {
  D1 [label: "HIGH Risk Alert", icon: alert-triangle]
  D2 [label: "MEDIUM Alert", icon: alert-circle]
  D3 [label: "LOW - Routine", icon: check-circle]
  D4 [label: "Care Actions", icon: clipboard]
}

// ── OUTPUT CHANNELS
group "Output Channels" [color: teal] {
  F1 [label: "Coordinator Dashboard", icon: monitor]
  F2 [label: "WhatsApp Alert", icon: message-circle]
  F3 [label: "Doctor Notification", icon: mail]
}

// ── FEEDBACK LOOP
group "Feedback Loop" [color: orange] {
  E1 [label: "Nurse Response", icon: user]
  E2 [label: "Outcome Logger", icon: save]
  E3 [label: "Prompt Refinement", icon: settings]
}

// ── CONNECTIONS
A1 > B1
A2 > B1
A3 > B1
A4 > B1
A5 > B1
A6 > B1
B1 > B2
B2 > B3
B2 > C1
C1 > B4
B3 > C4
B4 > C2
C2 > C3
C4 > C3
C3 > D1
C3 > D2
C3 > D3
C3 > D4
D1 > F1
D1 > F2
D1 > F3
D2 > F1
D2 > F2
D3 > F1
D4 > F1
F1 > E1
E1 > E2
E2 > E3
E3 > C3: "improves future outputs"
```

---

## Layer-by-Layer Description

### 1. Data Layer

**Sources (structured + unstructured):**
| Source | Type | Frequency |
|---|---|---|
| EMR / CRM | Structured | On update |
| Nurse visit notes | Unstructured (free text) | Per visit |
| Mobile app input | Structured | Daily |
| IoT / Wearables | Structured (time-series) | Real-time |
| WhatsApp messages | Unstructured | As received |
| Call transcripts | Unstructured | Post-call |

**Ingestion approach:**
- Kafka event stream for real-time ingestion (all events = Kafka messages)
- Batch pipeline for historical data backfill

**Cleaning and transformation:**
- Structured data: range validation (HR 30-200, SpO2 70-100), null imputation with flagging
- Unstructured data: language detection, deduplication, PII anonymization before LLM processing
- Missing vitals strategy: flag as missing in LLM context rather than impute — clinically safer

---

### 2. Intelligence Layer

**Data stores:**
- PostgreSQL: structured patient records, vitals history, medication logs, care plans
- ChromaDB (vector store): semantic embeddings of all past nurse notes and visit summaries

**AI approach:**
- OpenAI `text-embedding-3-small` for embedding unstructured visit notes into ChromaDB
- RAG retrieval: top-3 semantically relevant past visit notes retrieved per patient query
- GPT-4o for clinical reasoning: reads current vitals + trend data + retrieved history → produces structured JSON
- Temperature = 0 for deterministic, reproducible outputs
- `response_format: json_object` enforced to prevent hallucinated formatting

**Why LLM over rules:**
A rule engine can flag "HR > 100 = alert." It cannot read a nurse note saying "patient seemed off today" and connect it to a 3-day HR trend and 2 missed medications. LLM reasoning across structured + unstructured data is the core value.

**Fine-tune vs prompt:**
Prompt engineering first. Fine-tuning requires 6+ months of labelled care outcomes data. We don't have that yet. Fine-tuning is Phase 2.

**Hallucination controls:**
1. Temperature = 0
2. LLM can only reference data explicitly provided — grounded context window
3. Confidence score is deterministic (not LLM-generated)
4. Human-in-the-loop for all HIGH risk flags — no automated escalation without nurse confirmation

---

### 3. Decision Layer

**Outputs generated:**
| Output | Trigger | Channel |
|---|---|---|
| HIGH risk alert | Confidence ≥ 60% | Dashboard + WhatsApp + Doctor email |
| MEDIUM alert | Confidence 30-59% | Dashboard + Caregiver WhatsApp |
| LOW — routine | Confidence < 30% | Dashboard only |
| Care action list | Every assessment | Dashboard |
| Clinical summary | Every assessment | Dashboard (family-readable) |

**Real-time vs batch:**
- Risk scoring: near-real-time (triggered by new vital readings via Kafka)
- Patient summaries: batch — generated daily or on-demand, cached in Redis
- Trend analysis: batch — computed nightly across all active patients

---

### 4. Feedback Loop

**How the system improves over time:**
1. Nurse responds to each assessment (Confirmed / Adjusted / False Positive)
2. Every response logged with full context: patient data, LLM output, nurse decision, timestamp
3. After 100+ logged interactions: analyse false positive rate per condition type
4. Adjust confidence scoring weights (e.g., if fatigue keyword generates too many false positives for post-surgical patients, reduce its weight)
5. After 500+ interactions with outcomes: use as fine-tuning dataset for domain-specific LLM

**Learning from outcomes:**
- Track: did patients flagged HIGH actually get hospitalised or deteriorate?
- If HIGH flag followed by stable outcome → recalibrate upward threshold
- If LOW flag followed by emergency → recalibrate downward threshold

---

### Latency Considerations

| Operation | Target Latency | Approach |
|---|---|---|
| RAG retrieval | < 200ms | ChromaDB in-memory index |
| LLM inference (GPT-4o) | 2-5 seconds | Acceptable for care coordinator use case |
| Vitals ingestion (Kafka) | < 100ms | Async event stream |
| Dashboard load | < 1 second | Redis cache for patient summaries |
| Emergency alert delivery | < 30 seconds | Priority Kafka topic → push notification |
