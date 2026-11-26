# Program 10: Mini Project – Entity-Relationship (ER) Diagram
> **Practical Record Module**: Complete relational database schema (ai_enterprise_helpdesk) entities, keys, and diamond cardinalities.

## Mermaid Source Code
```mermaid
erDiagram
    USERS ||--o{ TICKETS : "files (1:N)"
    USERS ||--o{ TICKETS : "assigned_to (1:N)"
    USERS ||--o{ CHAT_SESSIONS : "initiates (1:N)"
    CHAT_SESSIONS ||--|{ CHAT_MESSAGES : "contains (1:N)"
    CHAT_SESSIONS ||--o| TICKETS : "escalates_to (1:0..1)"
    TICKETS ||--|| TICKET_PREDICTIONS : "audited_by (1:1)"
    TICKETS ||--o{ TICKET_UPDATES : "tracks_history (1:N)"
    CHAT_SESSIONS }o--o{ KNOWLEDGE_BASE : "searches_rag (N:M)"

    USERS {
        int id PK
        string full_name
        string email UK
        string password_hash
        string role "ADMIN | EMP | TECH"
        string department
        string status "ACTIVE | PENDING"
        timestamp created_at
    }

    TICKETS {
        int id PK
        string ticket_number UK
        int employee_id FK
        string subject
        string description
        string queue
        string priority
        string status "PENDING..CLOSED"
        int assigned_tech_id FK
        decimal ml_queue_conf
        timestamp resolved_at
    }

    TICKET_PREDICTIONS {
        int id PK
        int ticket_id FK
        string model_type
        string queue_prediction
        string priority_prediction
        decimal queue_confidence
        string model_version
    }

    TICKET_UPDATES {
        int id PK
        int ticket_id FK
        int user_id FK
        string old_status
        string new_status
        string comment
        timestamp created_at
    }

    CHAT_SESSIONS {
        int id PK
        int user_id FK
        string session_token UK
        string status "ACTIVE | CLOSED"
        string resolution_status
        int ticket_id FK
        timestamp resolved_at
    }

    CHAT_MESSAGES {
        int id PK
        int session_id FK
        string sender "EMPLOYEE | AI"
        string message
        timestamp created_at
    }

    KNOWLEDGE_BASE {
        int id PK
        string category
        string title
        string problem
        string solution
        string keywords
    }
```

## Rendered Diagram Image
![Program 10: Mini Project – Entity-Relationship (ER) Diagram](./prog10_er_diagram.png)

---
*Generated for MCA Software Engineering Laboratory Practical Record.*
