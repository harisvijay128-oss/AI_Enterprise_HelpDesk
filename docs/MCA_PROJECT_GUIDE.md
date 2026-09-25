# AI-Powered Enterprise Help Desk Using Machine Learning
## MCA Mini Project Comprehensive Guide & Viva Voce Preparation

**Candidate**: Haris Krishnan S.  
**Degree**: Master of Computer Applications (MCA)  
**Project Title**: AI-Powered Enterprise Help Desk Using Machine Learning (Client Case: Phoenix Softech)  
**Core Technologies**: Python 3.13, Flask, MySQL, Scikit-Learn (TF-IDF + LinearSVC), Google Gemini Flash API, RAG (Retrieval-Augmented Generation), Chart.js.

---

### 1. Project Abstract & Executive Summary
Developed for **Phoenix Softech**, internal IT support desks face large volumes of repetitive technical queries and manual ticket assignment overhead. This project presents a **hybrid AI solution** that combines:
1. **Generative AI & RAG**: An automated AI chatbot powered by Google Gemini and grounded in an Enterprise Troubleshooting Knowledge Base using Retrieval-Augmented Generation (RAG). It provides immediate self-service solutions to employees.
2. **Machine Learning Classification**: When an issue cannot be resolved by self-service, classical ML models (Word + Character n-gram TF-IDF vectorizers coupled with Calibrated Linear Support Vector Classifiers) automatically predict:
   - **Ticket Queue / Department** (e.g., *IT Support*, *Technical Support*, *Product Support*, *Billing & Payments*, *Customer Service*)
   - **Urgency / Priority Level** (*CRITICAL*, *HIGH*, *MEDIUM*, *LOW*) with calibrated confidence percentages.
3. **Enterprise Workflow & Workload-Aware Assignment**: An Admin-managed workflow that features intelligent technician routing (matching department and minimizing active ticket load), status transition lifecycle timestamps (`created_at`, `accepted_at`, `started_at`, `resolved_at`, `closed_at`), audit history, and real-time analytics.

---

### 2. System Architecture & Separation of Concerns

```text
                                 [ Employee ]
                                      │
                         Submits Natural Language Issue
                                      │
                                      ▼
                      ┌───────────────────────────────┐
                      │    AI Help Desk Chatbot       │
                      └───────────────┬───────────────┘
                                      │
                                      ▼
                   ┌─────────────────────────────────────┐
                   │  RAG Knowledge Retrieval            │
                   │  (TF-IDF Cosine Similarity Search   │
                   │   over Enterprise Knowledge Base)   │
                   └──────────────────┬──────────────────┘
                                      │ Context + Query
                                      ▼
                   ┌─────────────────────────────────────┐
                   │  Google Gemini Flash API            │
                   │  (Grounds answer on RAG docs;       │
                   │   graceful offline/rate-limit fallback)
                   └──────────────────┬──────────────────┘
                                      │
                       Did AI troubleshooting solve it?
                                     ╱ ╲
                               YES  ╱   ╲  NO / Escalate
                                   ▼     ▼
             [ Mark Session Solved ]     ┌────────────────────────────────────┐
                                         │ Machine Learning Inference Engine  │
                                         │ • Queue Model (TF-IDF + LinearSVC) │
                                         │ • Priority Model (TF-IDF + LinearSVC)
                                         │ • Softmax Calibrated Confidence %  │
                                         └─────────────────┬──────────────────┘
                                                           │
                                                           ▼
                                         ┌────────────────────────────────────┐
                                         │ Employee Confirmation Modal        │
                                         │ (Inspects & Confirms Predictions)  │
                                         └─────────────────┬──────────────────┘
                                                           │
                                                           ▼
                                         ┌────────────────────────────────────┐
                                         │ Ticket Created (Status: PENDING)   │
                                         │ Saves: ai_solution, ml_confidence  │
                                         └─────────────────┬──────────────────┘
                                                           │
                                                           ▼
                                         ┌────────────────────────────────────┐
                                         │ Intelligent Technician Routing     │
                                         │ (Queue match + Workload balancing) │
                                         └─────────────────┬──────────────────┘
                                                           │
                                                           ▼
                                         ┌────────────────────────────────────┐
                                         │ Technician Lifecycle Management    │
                                         │ ACCEPTED ➔ IN_PROGRESS ➔ RESOLVED   │
                                         └─────────────────┬──────────────────┘
                                                           │
                                                           ▼
                                         ┌────────────────────────────────────┐
                                         │ Employee Confirms: CLOSED          │
                                         └────────────────────────────────────┘
```

---

### 3. Key Distinctions for Viva Voce Defense

#### Q1: Why use both Gemini (Generative AI) and Scikit-Learn (Classical ML)?
- **Answer**:
  - **Gemini + RAG** is used for **conversational comprehension and problem-solving**. It understands unstructured user queries and generates friendly, step-by-step troubleshooting instructions grounded in corporate documentation.
  - **Scikit-Learn ML** is used for **deterministic business classification** (Queue & Priority). Classical ML runs locally in milliseconds with zero API token costs, delivers reproducible results, and provides calibrated confidence metrics stored directly in database audit logs.

#### Q2: What dataset was used and what are its features?
- **Answer**:
  - Trained on enterprise IT support ticket data (`multilingual-customer-support-tickets` dataset by Tobias Bück).
  - Features: Ticket `Subject`, `Body`, and `Tags`.
  - Targets: Multi-class `Queue` (Technical Support, Product Support, IT Support, Billing, Customer Service) and `Priority` (CRITICAL, HIGH, MEDIUM, LOW).
  - Training set: 20,178 samples; Testing set: 5,045 samples (80/20 stratified split).

#### Q3: What ML algorithms were evaluated and which performed best?
- **Answer**:
  - Evaluated Multinomial Naive Bayes, Logistic Regression, Random Forest, and Linear Support Vector Classifier (LinearSVC).
  - **LinearSVC with combined Word + Character n-gram TF-IDF vectorization** achieved the superior Macro and Weighted F1-scores due to its robustness against technical jargon, typos, and abbreviations.
  - Calibrated probability estimates are calculated via Softmax over decision function distances to output human-interpretable confidence percentages (e.g., 94.2%).

#### Q4: How does the ticket status lifecycle work?
- **Answer**:
  - `PENDING`: Newly created ticket, awaiting technician acceptance.
  - `ACCEPTED`: Technician accepts ownership (`accepted_at` recorded).
  - `IN_PROGRESS`: Technician begins work (`started_at` recorded).
  - `RESOLVED`: Technician resolves issue with notes (`resolved_at` recorded).
  - `CLOSED`: Employee verifies resolution and closes ticket (`closed_at` recorded).
  - `FAILED`: Technician marks issue blocked/failed.
  - `REOPENED`: Employee or technician reopens if issue recurs.

#### Q5: How is technician assignment handled?
- **Answer**:
  - Dual-mode: **Manual Admin Assignment** or **Intelligent Auto-Assignment**.
  - Intelligent assignment inspects the ticket's predicted queue, identifies active technicians in that department, and assigns the candidate with the lowest active workload count.

---

### 4. Database Schema Structure (`ai_enterprise_helpdesk`)

1. **`users`**: User identity, role (`ADMIN`, `EMPLOYEE`, `TECHNICIAN`), status (`PENDING`, `ACTIVE`, `SUSPENDED`, `REJECTED`), department, and credentials.
2. **`tickets`**: Master ticket records including `ticket_number` (e.g., `TKT-XXXXXXXX`), `subject`, `description`, `queue`, `priority`, `status`, `ai_solution`, `ml_queue_confidence`, `ml_priority_confidence`, and lifecycle timestamps.
3. **`ticket_updates`**: Full immutable audit trail recording every state change, timestamp, user action, and notes/comments.
4. **`ticket_predictions`**: Dedicated ML inference audit log storing model type, model version, predicted targets, and confidence scores.
5. **`notifications`**: In-app real-time notification records for ticket assignments, updates, and approvals.
6. **`chat_sessions` & `chat_messages`**: Chat history between employees and the AI help desk bot.
7. **`knowledge_base`**: Enterprise troubleshooting knowledge articles, categorized procedures, JSON resolution steps, and consultation (`views_count`) / helpful feedback (`helpful_count`) tracking.
8. **`password_reset_tokens`**: Secure expiring token storage for password recovery.

---

### 5. Phase 3: Retrieval-Augmented Generation (RAG) Architecture
- **Vector Search Engine**: Sublinear TF-IDF + Character/Word n-gram vectorization with L2 normalization and cached precomputed embeddings (`rag/vector_store/kb_index.pkl`).
- **Hybrid Retrieval**: Combines cosine similarity scoring, keyword boosting for exact technical terms, and relevance threshold filtering (`min_score=0.10`) to eliminate out-of-domain false positives.
- **Admin Knowledge Base Portal**: Full CRUD management interface at `/admin/knowledge-base` allowing administrators to add, edit, toggle, and review self-service resolution statistics.
- **Dynamic Conversational Engine**: Replicates the fluid, conversational capability of ChatGPT/Gemini/Claude while grounding technical advice on enterprise-approved documentation.

---

### 6. Verification & Test Execution

Run the complete test suites from the project root:
```powershell
# 1. Test Phase 3 RAG Knowledge Base, Vector Search & Admin Management:
venv\Scripts\python.exe tests\test_phase3_rag.py

# 2. Test ML inference, RAG retrieval, Gemini AI, ticket escalation & reports:
venv\Scripts\python.exe tests\test_all_features.py

# 3. Test Security controls (CSRF, Brute-Force lockout, IDOR, Headers):
venv\Scripts\python.exe tests\test_security_features.py

# 4. Test Phase 2 lifecycle timestamps, smart assignment & ticket notes:
venv\Scripts\python.exe tests\test_phase2_features.py

# 5. Test complete end-to-end multi-role notifications and flows:
venv\Scripts\python.exe tests\test_complete_flows.py

# 6. Test Phoenix Softech roles & Forgot Password with Email OTP:
venv\Scripts\python.exe tests\test_forgot_password_otp.py
```
All test suites pass 100% cleanly.
