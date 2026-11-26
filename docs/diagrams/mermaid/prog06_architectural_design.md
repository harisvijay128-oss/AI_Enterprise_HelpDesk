# Program 6: Software Architectural Design
> **Practical Record Module**: 4-Tier Layered Client-Server & Hybrid AI Architecture with Presentation, Gateway, MVC Controllers, AI Services, and Enterprise Persistence.

## Mermaid Source Code
```mermaid
flowchart TD
    subgraph Tier1["TIER 1: PRESENTATION LAYER (Client Web Browser)"]
        direction LR
        P1["<b>Employee Portal</b><br/>• AI Chatbot Interface<br/>• My Tickets Dashboard<br/>• ML Confirmation Modal"]
        P2["<b>Technician Workbench</b><br/>• Assigned Ticket Queue<br/>• Work Notes & Action Log<br/>• Status Transition Controls"]
        P3["<b>Admin Executive Hub</b><br/>• Date Range Filters<br/>• MTTR & Chat Resolution<br/>• CSV & Audit Exports"]
    end

    subgraph SecurityGW["SECURITY & MIDDLEWARE GATEWAY"]
        direction LR
        SEC["<b>Enterprise Security Layer</b><br/>HTTPS TLS 1.3 | RBAC Session Guards | CSRF Verification | OWASP Security Headers"]
    end

    subgraph Tier2["TIER 2: APPLICATION CONTROLLER LAYER (Flask MVC Blueprints)"]
        direction LR
        B1["<b>auth_bp</b><br/>Scrypt Auth<br/>OTP Reset<br/>RBAC Guards"]
        B2["<b>chatbot_bp</b><br/>RAG Orchestrator<br/>Session Manager<br/>Escalation Flow"]
        B3["<b>tickets_bp</b><br/>Ticket Lifecycle<br/>Work Note Logs<br/>Audit Trails"]
        B4["<b>reports_bp</b><br/>Analytics Engine<br/>Chart.js Feed<br/>CSV Dispatch"]
    end

    subgraph Tier3["TIER 3: HYBRID AI & MACHINE LEARNING SERVICES LAYER"]
        direction LR
        AI1["<b>Grounded RAG & GenAI</b><br/>• TF-IDF Semantic Search<br/>• Gemini 2.5 Flash API<br/>• Offline Fallback SOPs"]
        AI2["<b>Supervised ML Pipeline</b><br/>• Word+Char LinearSVC<br/>• 10-Class Queue Model<br/>• Calibrated Softmax (<5ms)"]
        AI3["<b>Workload-Aware Routing</b><br/>• Capacity-Aware Allocator<br/>• min(ActiveTickets)<br/>• Specialization Matching"]
    end

    subgraph Tier4["TIER 4: ENTERPRISE PERSISTENCE & DATA STORAGE LAYER"]
        direction LR
        DB1[("<b>MySQL 8.0 Relational DB</b><br/>users | tickets | chat_sessions<br/>updates | predictions")]
        DB2[("<b>In-Memory Vector Store</b><br/>kb_index.pkl (Serialized SOPs)")]
        DB3["<b>SMTP Notification Service</b><br/>OTP Delivery & Email Alerts"]
    end

    Tier1 <==>|JSON / REST Payloads| SecurityGW
    SecurityGW <==>|WSGI Routing| Tier2
    B2 <-->|Semantic Search| AI1
    B2 <-->|Feature Extraction & Inference| AI2
    B3 <-->|Dynamic Allocation| AI3
    Tier2 <==>|MySQL Connection Pool| Tier4
    AI1 -.->|Load Vector Index| DB2
```

## Rendered Diagram Image
![Program 6: Software Architectural Design](./prog06_architectural_design.png)

---
*Generated for MCA Software Engineering Laboratory Practical Record.*
