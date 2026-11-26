# Program 7: UI/UX Design & Screen Flow
> **Practical Record Module**: Design user interface screen wireframes, conversational layout, confirmation modal, and administrative analytics dashboard.

## Mermaid Source Code
```mermaid
flowchart TD
    subgraph S1["Screen 1: Conversational AI HelpDesk Interface"]
        direction TB
        S1_Head["<b>Header</b>: Phoenix AI Chatbot (Session #CS-8219)"]
        S1_User["<b>Employee Query</b>: 'Wi-Fi connected but no internet access.'"]
        S1_Bot["<b>AI Response (Grounded SOP #NET-04)</b>:<br/>1. Toggle Wi-Fi adapter in taskbar<br/>2. Open CMD: ipconfig /flushdns<br/>3. Renew IP lease: ipconfig /renew<br/>4. Verify corporate proxy settings"]
        S1_Prompt{"Did this solve your issue?"}
        S1_Btn1["[Yes, Solved]"]
        S1_Btn2["[No, Escalate to Technician]"]
        
        S1_Head --> S1_User --> S1_Bot --> S1_Prompt
        S1_Prompt -->|Deflected| S1_Btn1
        S1_Prompt -->|Unresolved| S1_Btn2
    end

    subgraph S2["Screen 2: Human-in-the-Loop ML Prediction Modal"]
        direction TB
        S2_Head["<b>Modal Header</b>: Support Ticket Confirmation"]
        S2_Sub["<b>Extracted Subject</b>: 'Wi-Fi DNS & Intranet Access Failure'"]
        S2_Q["<b>Predicted Queue</b>: IT Support [87.4% Confidence]"]
        S2_P["<b>Predicted Priority</b>: HIGH [81.2% Confidence]"]
        S2_Note["* Employee can manually override queue or priority"]
        S2_Submit["<b>Button</b>: [Confirm & Create Ticket]"]

        S2_Head --> S2_Sub --> S2_Q --> S2_P --> S2_Note --> S2_Submit
    end

    subgraph S3["Screen 3: Admin Reports & Analytics Dashboard"]
        direction TB
        S3_Filter["<b>Date Range Filter</b>: [Today] [Week] [Month] [*Custom]"]
        S3_KPI["<b>Executive KPI Cards</b>:<br/>• Total Tickets: 128<br/>• Self-Service Resolution: 74.2%<br/>• Mean Time To Resolve: 2.4 Hours"]
        S3_Chart["<b>Chart.js Interactive Visualizer</b>:<br/>Daily Resolution vs Escalation Timeline Trends"]
        S3_Table["<b>Complaint Audit Log</b>:<br/>#CS-1092 | Employee1 | RESOLVED<br/>#CS-1093 | Employee2 | ESCALATED (Ticket #TKT-84D9)"]
        S3_Export["<b>Export Actions</b>: [Export Complaints to CSV] | [Export Audit PDF]"]

        S3_Filter --> S3_KPI --> S3_Chart --> S3_Table --> S3_Export
    end

    S1_Btn1 -->|Record Solved Event| S3_KPI
    S1_Btn2 -->|Opens Modal| S2_Head
    S2_Submit -->|Ticket Dispatched & Logged| S3_Table
```

## Rendered Diagram Image
![Program 7: UI/UX Design & Screen Flow](./prog07_ui_ux_flow.png)

---
*Generated for MCA Software Engineering Laboratory Practical Record.*
