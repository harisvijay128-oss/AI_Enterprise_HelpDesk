# Program 5: UML Sequence Diagram
> **Practical Record Module**: Dynamic chronological message interactions between Employee, Browser UI, Flask Controllers, RAG, Gemini AI, ML, and Technician.

## Mermaid Source Code
```mermaid
sequenceDiagram
    autonumber
    actor EMP as Employee (User)
    participant UI as Browser Interface
    participant CC as ChatbotController
    participant RAG as RAGService
    participant GEM as Google Gemini AI
    participant ML as MLService
    participant TKT as TicketService
    participant ASGN as AssignmentService
    actor TECH as IT Technician

    Note over EMP,UI: Phase 1: Self-Service Troubleshooting via RAG & Gemini
    EMP->>UI: Enters complaint: 'Wi-Fi No Internet'
    UI->>CC: POST /chatbot/message
    activate CC
    CC->>RAG: search_knowledge_base('Wi-Fi')
    activate RAG
    RAG-->>CC: return Top-3 Matching SOP Articles
    deactivate RAG
    CC->>GEM: generate_troubleshooting(prompt, SOP context)
    activate GEM
    GEM-->>CC: return Grounded Step-by-Step Checklist
    deactivate GEM
    CC-->>UI: render response bubble + [Solved] / [Escalate]
    deactivate CC

    alt Self-Service Troubleshooting Fails (Escalation Path)
        Note over EMP,TECH: Phase 2: ML Queue/Priority Inference & Confirmation
        EMP->>UI: Clicks 'No, Escalate to Technician'
        UI->>CC: POST /chatbot/escalate
        activate CC
        CC->>ML: predict_ticket(subject, description)
        activate ML
        ML-->>CC: return {Queue: 'IT Support', Priority: 'HIGH', Conf: 87.4%}
        deactivate ML
        CC-->>UI: render Confirmation Modal with Predictions
        deactivate CC
        EMP->>UI: Inspects & Clicks 'Confirm & Create Ticket'
        UI->>TKT: POST /chatbot/confirm-ticket
        activate TKT

        Note over TKT,ASGN: Phase 3: Workload-Aware Intelligent Ticket Dispatch
        TKT->>ASGN: suggest_technician_for_ticket(ticket_id)
        activate ASGN
        ASGN-->>TKT: return assigned_id = 14 (min workload)
        deactivate ASGN
        TKT->>TECH: Dispatch Alert (Email/SMS #TKT-84D9)
        TECH->>TKT: POST /status (ACCEPTED -> IN_PROGRESS)
        deactivate TKT
    end

    Note over TECH,EMP: Phase 4: Resolution Verification & Closure
    TECH->>TKT: POST /status (RESOLVED + work note)
    activate TKT
    EMP->>TKT: Verifies fix & clicks 'Close Ticket'
    TKT-->>UI: Ticket CLOSED, MTTR & SLA recorded
    deactivate TKT
```

## Rendered Diagram Image
![Program 5: UML Sequence Diagram](./prog05_sequence_diagram.png)

---
*Generated for MCA Software Engineering Laboratory Practical Record.*
