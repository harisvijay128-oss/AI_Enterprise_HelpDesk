# Program 4: UML Class Diagram
> **Practical Record Module**: Object-oriented structural domain model detailing entity classes, visibility, inheritance, compositions, and service controllers.

## Mermaid Source Code
```mermaid
classDiagram
    direction TB
    
    class User {
        <<abstract>>
        +int id
        +string full_name
        +string email
        +string password_hash
        +RoleEnum role
        +StatusEnum status
        +hashPassword(password) string
        +verifyPassword(password) bool
        +updateStatus(status) void
    }

    class Employee {
        +string employee_id
        +string department
        +string phone
        +startChatSession() ChatSession
        +confirmTicket(prediction_id) Ticket
        +verifyResolution(ticket_id) void
    }

    class Technician {
        +string tech_type
        +string organization
        +int max_capacity
        +acceptTicket(ticket_id) void
        +markInProgress(ticket_id) void
        +resolveTicket(ticket_id, note) void
    }

    class Administrator {
        +int admin_privilege
        +string managed_dept
        +approveUser(user_id) void
        +generateReports(date_range) dict
        +exportCSV(dataset) File
    }

    class ChatSession {
        +int id
        +int user_id
        +string session_token
        +Enum status
        +Enum resolution_status
        +int ticket_id
        +addMessage(sender, text) ChatMessage
        +markResolved() void
        +escalateToTicket() Ticket
    }

    class ChatMessage {
        +int id
        +int session_id
        +string sender
        +string message
        +datetime created_at
        +getFormattedTime() string
    }

    class Ticket {
        +int id
        +string ticket_number
        +int employee_id
        +string subject
        +string description
        +string queue
        +string priority
        +StatusEnum status
        +int assigned_tech_id
        +datetime resolved_at
        +updateStatus(new_status, note) void
        +assignTechnician(tech_id) void
        +calculateMTTR() float
    }

    class TicketPrediction {
        +int id
        +int ticket_id
        +string model_type
        +string queue_pred
        +string priority_pred
        +float queue_confidence
        +auditInference() bool
    }

    class TicketUpdate {
        +int id
        +int ticket_id
        +int user_id
        +string old_status
        +string new_status
        +string comment
        +datetime created_at
        +recordLog() void
    }

    class RAGService {
        <<service>>
        -TfidfVectorizer vectorizer
        -dict kb_index
        -list articles
        +search_knowledge_base(query) list
        +format_rag_context(articles) string
        +rebuild_vector_index() void
    }

    class MLService {
        <<service>>
        -LinearSVC queue_model
        -LinearSVC priority_model
        -dict label_encoders
        +predict_ticket(subject, desc) dict
        +calibrate_softmax(decision_scores) array
        +get_queue_labels() list
    }

    class AssignmentService {
        <<service>>
        -MySQLPool db_pool
        +get_technician_workloads(dept) list
        +suggest_technician_for_ticket(ticket_id) dict
        +auto_dispatch_ticket(ticket_id) bool
    }

    User <|-- Employee : Generalization
    User <|-- Technician : Generalization
    User <|-- Administrator : Generalization

    ChatSession "1" *-- "1..*" ChatMessage : Composition
    ChatSession "1" --> "0..1" Ticket : Escalates
    Ticket "1" *-- "1" TicketPrediction : Audits
    Ticket "1" *-- "0..*" TicketUpdate : History

    ChatSession ..> RAGService : uses
    Ticket ..> MLService : calls
    Ticket ..> AssignmentService : routes
```

## Rendered Diagram Image
![Program 4: UML Class Diagram](./prog04_class_diagram.png)

---
*Generated for MCA Software Engineering Laboratory Practical Record.*
