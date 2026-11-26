# Program 3: UML Use Case Diagram
> **Practical Record Module**: Model system actors, boundary, self-service troubleshooting, ML routing, and admin oversight.

## Mermaid Source Code
```mermaid
flowchart LR
    EMP["Employee<br/><b>(Primary Actor)</b>"]:::actorBlue
    ADMIN["Administrator<br/><b>(System Manager)</b>"]:::actorGreen
    TECH["IT Technician<br/><b>(Support Specialist)</b>"]:::actorOrange

    subgraph System["AI-Powered Enterprise Help Desk System Boundary"]
        UC01(["UC-01: Authenticate / Login / OTP Reset"]):::ucBlue
        UC02(["UC-02: Query AI Help Desk Chatbot"]):::ucBlue
        UC03(["UC-03: Retrieve RAG SOP Knowledge"]):::ucPurple
        UC04(["UC-04: Resolve via Grounded SOP"]):::ucBlue
        UC05(["UC-05: Predict Queue & Priority (ML)"]):::ucPurple
        UC06(["UC-06: Confirm & Escalate Support Ticket"]):::ucBlue
        UC07(["UC-07: Workload-Aware Dynamic Routing"]):::ucPurple
        UC08(["UC-08: Claim & Update Ticket Status"]):::ucOrange
        UC09(["UC-09: Verify Resolution & Close Ticket"]):::ucBlue
        UC10(["UC-10: Manage Users & Technicians"]):::ucGreen
        UC11(["UC-11: Executive Reports & CSV Export"]):::ucGreen
        UC12(["UC-12: Live Chat Transcript Review"]):::ucGreen
    end

    %% Employee Associations
    EMP --- UC01
    EMP --- UC02
    EMP --- UC04
    EMP --- UC06
    EMP --- UC09

    %% Admin Associations
    ADMIN --- UC10
    ADMIN --- UC11
    ADMIN --- UC12

    %% Technician Associations
    TECH --- UC08

    %% Stereotype Relations
    UC02 -.->|include| UC03
    UC02 -.->|extend| UC04
    UC02 -.->|extend| UC05
    UC05 -.->|include| UC06
    UC06 -.->|include| UC07
    UC11 -.->|extend| UC12
    UC07 -.->|auto-assigns| TECH

    classDef actorBlue fill:#eff6ff,stroke:#2563eb,stroke-width:2.2px,color:#1e3a8a;
    classDef actorGreen fill:#f0fdf4,stroke:#16a34a,stroke-width:2.2px,color:#14532d;
    classDef actorOrange fill:#fff7ed,stroke:#ea580c,stroke-width:2.2px,color:#7c2d12;
    classDef actorPurple fill:#faf5ff,stroke:#7c3aed,stroke-width:2.2px,color:#5b21b6;

    classDef ucBlue fill:#f8fafc,stroke:#2563eb,stroke-width:1.5px,color:#0f172a;
    classDef ucPurple fill:#f8fafc,stroke:#7c3aed,stroke-width:1.5px,color:#0f172a;
    classDef ucGreen fill:#f8fafc,stroke:#16a34a,stroke-width:1.5px,color:#0f172a;
    classDef ucOrange fill:#f8fafc,stroke:#ea580c,stroke-width:1.5px,color:#0f172a;
```

## Rendered Diagram Image
![Program 3: UML Use Case Diagram](./prog03_use_case_diagram.png)

---
*Generated for MCA Software Engineering Laboratory Practical Record.*
