# Program 9: Software Testing – Control Flow Graph
> **Practical Record Module**: White-box Basis Path Testing and McCabe's Cyclomatic Complexity V(G) = 4 for suggest_technician_for_ticket.

## Mermaid Source Code
```mermaid
flowchart TD
    N1(["(1) Start: suggest_technician_for_ticket(ticket_id)"]):::nodeStart
    N2{"(2) Ticket exists in DB?"}:::nodeDecision
    N3["(3) Query active technician workloads in DB"]:::nodeProcess
    N4{"(4) Any active technician returned?"}:::nodeDecision
    N5["(5) Filter technicians matching ticket department"]:::nodeProcess
    N6{"(6) Matching technician found in department?"}:::nodeDecision

    E1["<b>[Exit Path 1]</b><br/>return None<br/><i>(Invalid Ticket ID)</i>"]:::nodeExitP1
    E2["<b>[Exit Path 2]</b><br/>return None<br/><i>(No Technicians Active)</i>"]:::nodeExitP2
    E3["<b>[Exit Path 3]</b><br/>return min(workload) in Dept<br/><i>(Optimal Specialization Match)</i>"]:::nodeExitP3
    E4["<b>[Exit Path 4]</b><br/>return min(workload) Global<br/><i>(Cross-Department Fallback)</i>"]:::nodeExitP4

    N1 --> N2
    N2 -- "False [Path 1]" --> E1
    N2 -- "True" --> N3
    N3 --> N4
    N4 -- "False [Path 2]" --> E2
    N4 -- "True" --> N5
    N5 --> N6
    N6 -- "True [Path 3]" --> E3
    N6 -- "False [Path 4]" --> E4

    subgraph Formula["White-Box Cyclomatic Complexity Analysis"]
        direction TB
        F1["McCabe's Cyclomatic Complexity Formula:
        <b>V(G) = E - N + 2P</b>
        Where:
        • E (Edges) = 8
        • N (Nodes) = 6
        • P (Connected Components) = 1
        
        <b>V(G) = 8 - 6 + 2(1) = 4 Independent Basis Paths</b>
        
        <b>Independent Paths (100% Statement & Branch Coverage):</b>
        • Path 1: 1 → 2(False) → Exit P1
        • Path 2: 1 → 2(True) → 3 → 4(False) → Exit P2
        • Path 3: 1 → 2(True) → 3 → 4(True) → 5 → 6(True) → Exit P3
        • Path 4: 1 → 2(True) → 3 → 4(True) → 5 → 6(False) → Exit P4"]:::formulaBox
    end

    classDef nodeStart fill:#eff6ff,stroke:#2563eb,stroke-width:2px,color:#1e3a8a;
    classDef nodeDecision fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#78350f;
    classDef nodeProcess fill:#f8fafc,stroke:#475569,stroke-width:1.5px,color:#0f172a;
    classDef nodeExitP1 fill:#fef2f2,stroke:#ef4444,stroke-width:2px,color:#991b1b;
    classDef nodeExitP2 fill:#fef2f2,stroke:#ef4444,stroke-width:2px,color:#991b1b;
    classDef nodeExitP3 fill:#ecfdf5,stroke:#10b981,stroke-width:2px,color:#065f46;
    classDef nodeExitP4 fill:#fff7ed,stroke:#f97316,stroke-width:2px,color:#9a3412;
    classDef formulaBox fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#3b0764;
```

## Rendered Diagram Image
![Program 9: Software Testing – Control Flow Graph](./prog09_control_flow_graph.png)

---
*Generated for MCA Software Engineering Laboratory Practical Record.*
