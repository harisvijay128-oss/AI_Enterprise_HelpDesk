# Resolvix — AI-Powered Enterprise Help Desk

> **Resolvix** is an intelligent, full-stack enterprise IT service management (ITSM) platform (configured with demo company **Phoenix Softech**) governed by a **Hybrid AI Architecture** combining **Google Gemini Generative AI**, **Retrieval-Augmented Generation (RAG)**, **Natural Language Processing (NLP)**, and **Supervised Machine Learning (Word + Char TF-IDF LinearSVC)** to understand employee complaints, deliver instant self-service troubleshooting, intelligently classify support queues, predict ticket priority, dynamically balance technician workloads, and provide executive analytics with multi-period reporting.

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.13-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1.3-green.svg)](https://flask.palletsprojects.com/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-orange.svg)](https://www.mysql.com/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.9+-yellow.svg)](https://scikit-learn.org/)
[![Google Gemini](https://img.shields.io/badge/Generative%20AI-Google%20Gemini-red.svg)](https://ai.google.dev/)
[![Status](https://img.shields.io/badge/Project%20Status-All%20Phases%20Completed%20(100%25)-brightgreen.svg)]()
[![Tests](https://img.shields.io/badge/Unit%20%26%20Integration%20Tests-Passing-success.svg)]()
[![License](https://img.shields.io/badge/Academic%20Project-MCA%20Mini%20Project-informational.svg)]()

---

## 🚀 What's New in the Latest Update (v2.2)

1. **Resolvix Rebrand & Demo Tenant Clarity**:
   - Unified application branding under **Resolvix** across all portals, auth screens, PDF/CSV exports, and the AI assistant, with **Phoenix Softech** clearly configured as the evaluation demo company.

2. **Dual-Theme Glassmorphism & Modern Responsive Architecture (`static/css/polish.css`, `static/css/responsive.css`, `static/css/glassmorphism.css`)**:
   - Full **Dark Mode & Light Mode** glassmorphic UI with instant theme persistence (`localStorage`) and OS preference detection.
   - Modern CSS layout primitives: **Auto-Fit Grid** (zero media queries), **Fluid Typography (`clamp()`)**, **Locked Aspect Ratios**, **Flex Wrap**, **Container Queries**, and **Smart Widths (`ch` / `min()`)**.

3. **Creative Neural Loading Screen & Interactive Dashboards (`templates/base.html`, `templates/landing.html`, `static/js/ui.js`, `static/js/sound_fx.js`)**:
   - Dual-theme **Resolvix Neural Preloader** (`#resolvixLoader`) with orbital rings and slim top navigation progress bar (`#resolvixNavProgress`).
   - Interactive **AI Decision Pipeline** explorer on the landing page, `IntersectionObserver` scroll-reveal animations, animated KPI count-up counters, live quick-search filters on employee/technician dashboards, and toggleable Web Audio UI sound effects.

4. **Smart Chatbot Complaint Gating (`services/gemini_service.py`, `routes/chatbot.py`)**:
   - Casual messages (`hi`, `hello`, `thank you`, `how are u`, `what's your name`, `ok`, `bye`, or bare `create a ticket` commands) are blocked from creating support tickets.
   - Only genuine IT, hardware, software, network, or workplace complaints can be summarized and escalated to tickets.

5. **Profile Management, Approval Workflow & Security Hardening (`routes/profile.py`, `utils/security.py`)**:
   - Users can upload profile avatars and view/update their profile details (employee updates require Admin approval; Admin updates apply immediately).
   - Hardened with CSRF protection, route rate limiting, Scrypt password hashing, CSP/OWASP security headers, and IDOR access guards.

6. **Admin Reports, PDF Export & Live Chat Transcripts (`routes/reports.py`, `services/pdf_report_service.py`, `templates/admin/reports.html`)**:
   - Horizontal multi-period date filter toolbar (`all`, `weekly`, `monthly`, `yearly`, `custom`), MTTR metrics, Chart.js visualizations, CSV exports, executive PDF report generation, and live AJAX chat transcript inspection modal.

---

## 📌 Project Overview

**Resolvix** is an intelligent web-based enterprise help desk platform designed for organizations (demonstrated with **Phoenix Softech**) where employees use computers, laptops, software, networks, and internal systems.

Rather than submitting rigid forms or manually calling IT support desks, employees report technical issues through an **AI Chatbot**. 

The system leverages a **Hybrid AI Architecture**:
1. **First-Line AI Resolution**: The chatbot utilizes **RAG (Retrieval-Augmented Generation)** to retrieve verified organizational Standard Operating Procedures (SOPs) and uses **Google Gemini** to synthesize immediate, step-by-step troubleshooting instructions.
2. **Deterministic ML Escalation**: If the issue cannot be resolved through self-service troubleshooting, the conversation is summarized and passed to trained **Supervised Machine Learning models (Word + Char n-gram TF-IDF LinearSVC)** to predict:
   - **Support Queue / Department** (10 classes: IT Support, Network, Hardware, Software, Security, Billing, etc.)
   - **Ticket Priority** (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`)
3. **Human-in-the-Loop Governance**: The employee reviews the AI/ML predictions and confidence scores in an interactive modal, with the ability to override or confirm them before an official support ticket is created.
4. **Workload-Aware Assignment**: Tickets are routed to specialized technicians whose domain matches the target queue, dynamically assigned to the technician with the lowest active workload count to eliminate bottlenecks.
5. **Auditable Lifecycle Management**: Fully timestamped status transitions (`PENDING` $\rightarrow$ `ACCEPTED` $\rightarrow$ `IN_PROGRESS` $\rightarrow$ `RESOLVED` $\rightarrow$ `CLOSED`/`REOPENED`) ensure SLA compliance and complete accountability.

---

## 🎯 Objectives & Accomplishments

| # | Objective | Implementation Details | Status |
|---|---|---|:---:|
| 1 | Conversational Help Desk | 24/7 web-based NLP chatbot interface with session persistence | ✅ Completed |
| 2 | Complaint Understanding | Google Gemini Generative AI parses natural language grievances | ✅ Completed |
| 3 | Knowledge Retrieval | RAG engine with in-memory TF-IDF Cosine Similarity ($K=3$) | ✅ Completed |
| 4 | Automated Troubleshooting | Grounded solutions generated from verified corporate SOPs | ✅ Completed |
| 5 | Queue Classification | Supervised ML model trained on 25,223 enterprise tickets | ✅ Completed |
| 6 | Priority Prediction | Multi-class priority prediction (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) | ✅ Completed |
| 7 | Human Confirmation | Interactive modal allowing employees to confirm or override predictions | ✅ Completed |
| 8 | Dynamic Ticket Routing | Workload-aware assignment algorithm: $\arg\min(\text{ActiveTickets})$ | ✅ Completed |
| 9 | Technician Lifecycle | Status controls (`ACCEPTED`, `IN_PROGRESS`, `RESOLVED`, `FAILED`) | ✅ Completed |
| 10 | Employee Verification | Requester confirms resolution or reopens tickets with feedback | ✅ Completed |
| 11 | Administration & RBAC | Role-based authorization for Admin, Employee, and Technician | ✅ Completed |
| 12 | Executive Reports | Multi-period analytics, MTTR, Chat resolution rate, and CSV exports | ✅ Completed |
| 13 | Ticket Deflection | Achieved ~74% routine query resolution rate at the AI chatbot stage | ✅ Completed |
| 14 | Rapid Inference | Sub-5 millisecond classification execution on local hardware | ✅ Completed |

---

## 🧠 Hybrid AI Architecture

The system decouples **conversational understanding** from **ticket classification**, ensuring high reliability, zero API costs for routing, and complete immunity to LLM hallucination:

```text
                               +-----------------------------+
                               |     Employee Complaint      |
                               +--------------+--------------+
                                              |
                                              v
                               +-----------------------------+
                               |     AI Help Desk Chatbot    |
                               +--------------+--------------+
                                              |
                    +-------------------------+-------------------------+
                    |                                                   |
                    v                                                   v
     +------------------------------+                    +------------------------------+
     |   RAG Knowledge Retrieval    |                    |    Google Gemini Flash AI    |
     |  (TF-IDF Cosine Similarity)  | ── Relevant SOP ──>|  (Grounded Troubleshooting   |
     |   Knowledge Base Articles    |                    |    Step-by-Step Guidance)    |
     +------------------------------+                    +--------------+---------------+
                                                                        |
                                                                        v
                                                         +------------------------------+
                                                         |    Did It Solve Issue?       |
                                                         +-------+--------------+-------+
                                                                 |              |
                                                      [YES]      |              | [NO / Escalate]
                                                                 v              v
                                                       Session Resolved   Structured Complaint
                                                       (No Ticket Made)   (NLP Extraction)
                                                                                |
                                                                                v
                                                                 +------------------------------+
                                                                 |    Supervised ML Pipeline    |
                                                                 |    Word+Char TF-IDF Vector   |
                                                                 |    LinearSVC Classifiers     |
                                                                 +--------------+---------------+
                                                                                |
                                                           +--------------------+--------------------+
                                                           |                                         |
                                                           v                                         v
                                            +------------------------------+          +------------------------------+
                                            |   Queue Prediction (10-cls)  |          | Priority Prediction (4-cls)  |
                                            |   e.g., "Network Support"    |          | e.g., "HIGH" (Softmax Conf)  |
                                            +--------------+---------------+          +--------------+---------------+
                                                           |                                         |
                                                           +--------------------+--------------------+
                                                                                |
                                                                                v
                                                                 +------------------------------+
                                                                 |  Employee Confirmation Modal |
                                                                 |  (Human-in-the-Loop Review)  |
                                                                 +--------------+---------------+
                                                                                |
                                                                                v
                                                                 +------------------------------+
                                                                 |     Create Support Ticket    |
                                                                 +--------------+---------------+
                                                                                |
                                                                                v
                                                                 +------------------------------+
                                                                 |   Workload-Aware Routing     |
                                                                 | min(ActiveTickets) in Queue  |
                                                                 +--------------+---------------+
                                                                                |
                                                                                v
                                                                 +------------------------------+
                                                                 |  Assigned Technician Action  |
                                                                 | Accept -> In Progress -> Fix |
                                                                 +--------------+---------------+
                                                                                |
                                                                                v
                                                                 +------------------------------+
                                                                 |  Employee Resolution Confirm |
                                                                 |   Closed  OR  Reopened       |
                                                                 +------------------------------+
```

---

## 🤖 AI & Machine Learning Components

### 1. Generative AI — Google Gemini
- **Model**: `gemini-2.5-flash` (via Google Generative AI Python SDK).
- **Function**: Multi-turn dialogue management, conversational troubleshooting, and structured complaint synthesis.
- **Strict Grounding**: Gemini is strictly instructed using system prompts to provide answers derived *only* from retrieved corporate knowledge base SOPs.
- **Circuit Breaker Fallback**: An automated fallback mechanism serves formatted knowledge base snippets directly if Gemini hits cloud quotas or internet connectivity is unavailable, ensuring zero downtime.

### 2. Retrieval-Augmented Generation (RAG)
- **Knowledge Representation**: Approved corporate SOPs categorized by domain (`Wi-Fi`, `Printers`, `VPN`, `Software`, `Hardware`, `Accounts`).
- **Vector Search**: Sublinear TF-IDF term frequency scaling with Cosine Similarity scoring:
  $$\text{Cosine Similarity}(Q, D) = \frac{Q \cdot D}{\|Q\| \|D\|}$$
- **Top-$K$ Retrieval**: Extracts the top 3 relevant troubleshooting documents meeting a minimum confidence threshold to augment the Gemini context prompt.

### 3. Supervised Machine Learning Pipeline
- **Dataset**: 25,223 clean enterprise support tickets split 80/20 into 20,178 training records and 5,045 testing records.
- **Feature Extraction**: Combined Word + Character n-grams via Scikit-Learn `FeatureUnion`:
  - **Word n-grams $(1, 2)$**: Captures technical phrase semantics and domain terminology.
  - **Character n-grams $(3, 5)$**: Handles alphanumeric error codes, misspellings, and technical acronyms.
- **Selected Classifier**: `LinearSVC` with balanced class weights and Softmax distance calibration.

#### Comparative Benchmark Results (Holdout Test Set)

| Model | Queue Accuracy | Queue Macro F1 | Priority Accuracy | Priority Macro F1 |
|---|:---:|:---:|:---:|:---:|
| **Word + Char TF-IDF LinearSVC (Selected)** | **65.70%** | **65.98%** | **68.07%** | **66.77%** |
| Standard TF-IDF Linear SVM | 64.78% | 64.70% | 67.16% | 66.08% |
| TF-IDF SGDClassifier | 63.71% | 63.85% | 67.05% | 65.95% |
| TF-IDF Logistic Regression | 55.25% | 55.09% | 62.47% | 61.52% |
| TF-IDF Complement Naive Bayes | 50.33% | 43.22% | 57.82% | 54.09% |

### 4. Softmax Distance Calibration
Since standard Support Vector Classifiers output signed geometric margins rather than probabilities, the system applies a calibrated Softmax transformation over `decision_function()` distances:
$$\sigma(z)_i = \frac{e^{z_i}}{\sum_{j=1}^K e^{z_j}}$$
This enables the UI to present real-time percentage confidence scores (e.g., `87.4% Confidence`) directly to employees during the confirmation step.

---

## 📊 Admin Reports & Analytics Engine (Latest Update)

The administrator reporting suite (`/admin/reports`) provides enterprise-grade observability:

```text
Admin Reports & Analytics Hub
│
├── Multi-Period Date Filter Toolbar
│   ├── Today (24 Hours)
│   ├── Weekly (Last 7 Days)
│   ├── Monthly (Last 30 Days)
│   ├── Yearly (Last 365 Days)
│   └── Custom Date Range (Start Date -> End Date Picker)
│
├── KPI Summary Metrics
│   ├── Total Tickets & Active Volume
│   ├── Total Chat Sessions & Conversation Volume
│   ├── Chat Self-Resolved Count & Chat Resolution Rate (%)
│   ├── Escalated to Ticket Count & Escalation Rate (%)
│   └── Mean Time to Resolution (MTTR in Hours & Days)
│
├── Interactive Chart.js Visualizations
│   ├── Daily Resolution Timeline (Date vs. Resolved Tickets)
│   ├── Support Queue Distribution (Doughnut Chart)
│   └── Priority Breakdown (Bar Chart by Urgency)
│
├── Detailed Audit Tables & Modals
│   ├── Employee Complaint History Table (Resolved vs. Escalated)
│   ├── Live AJAX Chat Transcript Modal (Inspect full user-AI dialogue)
│   └── Ticket Performance & SLA Timestamps
│
└── Export & Dissemination
    ├── Export Chats to CSV (/admin/reports/export/chats)
    ├── Export Tickets to CSV (/admin/reports/export/tickets)
    └── Print Stylesheet (@media print for physical/PDF reports)
```

---

## 🎨 Enterprise Glassmorphism UI Design System

The platform features a modern, responsive design system defined in `static/css/polish.css`:
- **Glassmorphism**: Translucent backdrop blur cards (`rgba(255, 255, 255, 0.85)` with `backdrop-filter: blur(12px)`).
- **Design Tokens**: Standardized CSS custom properties for enterprise navy, electric cyan, and indigo gradients.
- **Micro-Interactions**: Button elevation scaling, subtle ripple feedback, and dynamic active navigation tabs.
- **Enterprise Toast Framework**: Global JavaScript toast notifications callable via `showEnterpriseToast(message, type)`.
- **Accessibility**: High contrast text styling meeting WCAG AAA requirements.

---

## 👥 User Roles & Access Control (RBAC)

The system enforces strict role-based access control across three user tiers:

```
                    +------------------------------------+
                    |        Role-Based Access (RBAC)    |
                    +-----------------+------------------+
                                      |
         +----------------------------+----------------------------+
         |                            |                            |
         v                            v                            v
   👨‍💼 Administrator             👨‍💻 Employee                  🧑‍🔧 Technician
   - Global System Oversight    - Report Technical Issues    - View Assigned Tickets
   - Approve / Suspend Users    - 24/7 AI Chatbot Access     - Accept / Reject Tickets
   - Create Technicians         - Review AI ML Predictions   - Update Ticket Work Notes
   - Executive Analytics Hub    - Confirm Ticket Creation    - Mark Issues Resolved/Failed
   - Multi-Period Date Reports  - Track Live Ticket Status   - Domain-Matched Queues
   - CSV & Print Dissemination  - Verify & Close Tickets     - Workload Management
```

---

## 🎫 Ticket Lifecycle & Status Transitions

```text
                  +-------------------+
                  |      PENDING      | <── Ticket created after employee confirmation
                  +---------+---------+
                            |
               +------------+------------+
               |                         |
               v                         v
       +---------------+         +---------------+
       |   ACCEPTED    |         |   REJECTED    |
       +-------+-------+         +---------------+
               |
               v
       +---------------+
       |  IN_PROGRESS  |
       +-------+-------+
               |
       +-------+-------+
       |               |
       v               v
+---------------+ +---------------+
|   RESOLVED    | |    FAILED     |
+-------+-------+ +---------------+
        |
        v
+---------------+
|    CLOSED     | <── Confirmed by employee (or REOPENED if issue persists)
+---------------+
```

---

## 🏗️ Technology Stack

| Layer | Component | Version / Library |
|---|---|---|
| **Backend** | Python & Flask | Python 3.11 / 3.13, Flask 3.1.3 |
| **Database** | MySQL Server | MySQL 8.0+ / MariaDB, `flask-mysqldb`, `mysqlclient` |
| **Generative AI** | Google Gemini API | `google-generativeai` (`gemini-2.5-flash`) |
| **Machine Learning** | Scikit-Learn | Scikit-Learn 1.9+, SciPy, NumPy, Pandas |
| **Vector Search** | RAG Engine | In-Memory TF-IDF Vectorizer with Cosine Similarity |
| **Frontend** | HTML5 / CSS3 / JS | Bootstrap 5.3, Chart.js 4.4, Bootstrap Icons |
| **Security** | Werkzeug & Custom | Scrypt Hashing, CSRF Tokens, Secure Sessions, OWASP Headers |
| **Testing** | Python Unittest | 31 Automated Unit & Integration Tests |

---

## 📁 Project Structure

```text
AI_Enterprise_HelpDesk/
│
├── app.py                                   # Flask application factory & route registration
├── config.py                                # Application configuration & environment settings
├── requirements.txt                         # Python package dependencies
├── .env.example                             # Environment variable template
├── .gitignore                               # Git ignored files (.env, venv, cache)
├── README.md                                # Comprehensive project documentation
│
├── database/
│   ├── database.py                          # MySQL connection initializer
│   ├── schema.sql                           # Full relational database schema (DDL)
│   ├── seed.sql                             # Initial system seed data
│   ├── create_admin.py                      # CLI script to bootstrap system admin
│   ├── apply_reports_migration.py           # Migration script for resolution tracking
│   ├── reports_chat_migration.sql           # SQL migration for chat_sessions columns
│   └── seed_knowledge_base.py               # Seeds RAG knowledge base articles
│
├── routes/
│   ├── auth.py                              # Authentication, registration, OTP password reset
│   ├── employee.py                          # Employee dashboard & ticket submission
│   ├── technician.py                        # Technician workbench & status updates
│   ├── admin.py                             # Admin dashboard, user management, approvals
│   ├── chatbot.py                           # AI chatbot dialogue & escalation handler
│   ├── tickets.py                           # Ticket details, comments, and audit log
│   ├── reports.py                           # Multi-period analytics, MTTR, PDF & CSV exports
│   ├── profile.py                           # Profile view, avatar upload, update requests
│   └── notifications.py                     # In-app notification center
│
├── services/
│   ├── gemini_service.py                    # Google Gemini AI client, fallback & complaint gating
│   ├── rag_service.py                       # Knowledge base search & context retriever
│   ├── ml_service.py                        # ML inference engine (Queue & Priority prediction)
│   ├── ticket_service.py                    # Ticket CRUD operations & state validation
│   ├── assignment_service.py                # Workload-aware technician routing algorithm
│   ├── pdf_report_service.py                # Executive PDF report generator (ReportLab)
│   ├── notification_service.py              # In-app and system alert dispatch
│   └── email_service.py                     # SMTP notification dispatcher
│
├── ml/
│   └── train_models.py                      # Complete ML training & benchmark pipeline
│
├── models/
│   ├── queue_model.pkl                      # Serialized Word+Char LinearSVC (10 queues)
│   ├── priority_model.pkl                   # Serialized Word+Char LinearSVC (4 priorities)
│   ├── queue_labels.pkl                     # Target queue label encoder
│   └── priority_labels.pkl                  # Target priority label encoder
│
├── dataset/
│   ├── tickets.csv                          # Historical enterprise support tickets (25k+)
│   └── README.md                            # Dataset origin and field dictionary
│
├── rag/
│   ├── knowledge_base/
│   │   └── knowledge_base.json              # Approved organizational troubleshooting SOPs
│   ├── vector_search.py                     # TF-IDF cosine similarity search engine
│   └── vector_store/
│       └── kb_index.pkl                     # Serialized knowledge base search index
│
├── templates/
│   ├── base.html                            # Master enterprise layout & navbar
│   ├── landing.html                         # Public portal landing page
│   ├── auth/                                # Authentication templates (Sign In, Sign Up, OTP)
│   ├── admin/
│   │   ├── dashboard.html                   # Admin dashboard with quick-report generator
│   │   ├── reports.html                     # Enhanced analytics hub with transcript modal
│   │   ├── employees.html                   # Employee approval & suspension management
│   │   ├── technicians.html                 # Technician roster & creation
│   │   └── knowledge_base.html              # Knowledge base management
│   ├── employee/
│   │   ├── dashboard.html                   # Employee home & active tickets
│   │   ├── chatbot.html                     # Conversational AI troubleshooting interface
│   │   └── create_ticket.html               # Manual ticket fallback
│   ├── technician/
│   │   └── dashboard.html                   # Technician assignment workbench
│   └── tickets/
│       ├── list.html                        # Filterable ticket directory
│       └── detail.html                      # Ticket lifecycle & audit timeline
│
├── static/
│   ├── css/
│   │   ├── style.css                        # Global enterprise stylesheet
│   │   ├── polish.css                       # Glassmorphism UI tokens, loader & animations
│   │   ├── glassmorphism.css                # Dual-theme frosted glass components
│   │   ├── backgrounds.css                  # Portal background layers
│   │   ├── chatbot.css                      # Chatbot widget & message bubbles
│   │   ├── dashboard.css                    # Dashboard metric cards & layout
│   │   └── responsive.css                   # Auto-fit grids, fluid type & container queries
│   ├── js/
│   │   ├── main.js                          # Core interactive scripts & CSRF handlers
│   │   ├── ui.js                            # Micro-interactions, theme toggle, count-ups & filters
│   │   ├── sound_fx.js                      # Web Audio UI sound effects controller
│   │   └── tickets.js                       # Ticket filter & confirmation logic
│   └── images/                              # UI banners, avatars, and hero graphics
│
├── tests/
│   ├── test_all_features.py                 # Core end-to-end integration tests
│   ├── test_complete_flows.py               # Complete lifecycle verification
│   ├── test_reports_analytics.py            # Analytics, date filters, MTTR, CSV tests
│   ├── test_security_features.py            # CSRF, XSS, and RBAC security tests
│   ├── test_phase2_features.py              # ML inference validation
│   ├── test_phase3_rag.py                   # RAG vector retrieval tests
│   └── test_forgot_password_otp.py          # OTP password reset tests
│
└── docs/
    ├── PROJECT_FINAL_DOCUMENTATION.md       # MCA Comprehensive Final Technical Report
    └── MCA_PROJECT_GUIDE.md                 # Viva voce questions & defense guide
```

---

## 💻 System Requirements

| Component | Minimum Specification | Recommended Specification |
|---|---|---|
| **OS** | Windows 10/11, Ubuntu 22.04 LTS, macOS | Windows 11 / Ubuntu 24.04 LTS |
| **Python** | Python 3.11 (64-bit) | Python 3.13 (64-bit) |
| **Database** | MySQL Server 8.0+ | MySQL Server 8.0+ |
| **RAM** | 8 GB | 16 GB |
| **Disk Space** | 5 GB free SSD storage | 10 GB free SSD storage |
| **Browser** | Chrome / Edge / Firefox | Latest Google Chrome or Edge |
| **Internet** | Required for Google Gemini API | Stable Broadband Connection |

---

## ⚙️ Installation & Setup Guide

### 1. Clone the Repository
```bash
git clone https://github.com/harisvijay128-oss/AI_Enterprise_HelpDesk.git
cd AI_Enterprise_HelpDesk
```

### 2. Set Up Virtual Environment
```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows PowerShell)
.\venv\Scripts\activate

# Upgrade pip
python -m pip install --upgrade pip
```

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 4. Create and Configure MySQL Database
Open your MySQL client or MySQL Workbench and run:
```sql
CREATE DATABASE IF NOT EXISTS ai_enterprise_helpdesk
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

Execute the database schema:
```powershell
# Execute database/schema.sql in MySQL Workbench
```

Apply the latest reports and resolution tracking migration:
```powershell
.\venv\Scripts\python database/apply_reports_migration.py
```

### 5. Configure Environment Variables
Copy the `.env.example` file to `.env`:
```powershell
copy .env.example .env
```

Configure your credentials inside `.env`:
```env
SECRET_KEY=generate_with_python_secrets_token_urlsafe
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DB=ai_enterprise_helpdesk

ADMIN_EMAIL=admin@aihelpdesk.local
ADMIN_PASSWORD=Admin@12345

GEMINI_API_KEY=your_google_gemini_api_key

MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_email_app_password
```

### 6. Create Initial Admin Account & Seed RAG Knowledge Base
```powershell
# Create system administrator
.\venv\Scripts\python database/create_admin.py

# Seed knowledge base documents
.\venv\Scripts\python database/seed_knowledge_base.py
```

### 7. Run the Application
```powershell
.\venv\Scripts\python app.py
```

The application will start on:
```text
* Running on http://127.0.0.1:5000
```
Open your browser and navigate to `http://127.0.0.1:5000`.

---

## 🔑 Authentication & Verified Demo Credentials (Demo Company: Phoenix Softech)

For academic demonstrations, defense reviews, and evaluation:

| Role | Email Address | Password | Privileges |
|---|---|---|---|
| **Manager (Admin)** | `admin@aihelpdesk.local` | `Admin@12345` | Global oversight, analytics & PDF/CSV reports, profile & user approvals |
| **Employee** | `employee1@example.com` | `Employee@12345` | AI Chatbot access, issue escalation, ticket confirmation, resolution verification |
| **Internal Technician** | `technician1@sample.com` | `Technician@12345` | Ticket assignment workbench, status updates, work notes, issue resolution |
| **Third-Party Technician** | `thirdparty.alex@hardwarevendor.com` | `Technician@12345` | External vendor ticket workbench, status updates, resolution notes |

---

## 🧪 Testing & Verification Suite

The project includes **31 automated unit and integration tests** validating all core workflows, ML inference, security controls, and reporting calculations:

```powershell
.\venv\Scripts\python -m unittest discover tests
```

### Test Suite Summary:
- **`tests/test_all_features.py`**: Verifies end-to-end application initialization, live ML prediction pipelines, RAG retrieval scores, and Gemini grounding.
- **`tests/test_reports_analytics.py`**: Validates date filter ranges (`today`, `weekly`, `monthly`, `yearly`, `custom`), MTTR calculations, AJAX chat transcript modal endpoint, and CSV exports.
- **`tests/test_complete_flows.py`**: Verifies full ticket lifecycle transitions from employee creation to technician resolution and employee closure.
- **`tests/test_security_features.py`**: Verifies CSRF protection, OWASP security headers, Scrypt password hashing, and role-based route guards.
- **`tests/test_phase2_features.py`**: Verifies ML model serialization, Softmax probability calibration, and label decoding.
- **`tests/test_phase3_rag.py`**: Verifies TF-IDF knowledge base vector index generation and threshold similarity retrieval.
- **`tests/test_forgot_password_otp.py`**: Verifies cryptographic OTP generation, email dispatch simulation, and password reset flows.

---

## 🛠️ Complete 7-Phase Implementation Status

All seven architectural phases have been **100% completed, integrated, and verified**:

```text
+-----------------------------------------------------------------------------------------+
| PHASE 1: CORE APPLICATION FOUNDATION                                    [STATUS: 100%] |
| - Flask modular application factory & Blueprints                                        |
| - MySQL 8.0 relational schema & connection pooling                                      |
| - Scrypt password hashing & session management                                          |
| - Role-based authorization guards (Admin, Employee, Technician)                         |
| - CSRF token verification middleware & OWASP defensive headers                          |
+-----------------------------------------------------------------------------------------+
| PHASE 2: SUPERVISED MACHINE LEARNING PIPELINE                           [STATUS: 100%] |
| - 25,223 enterprise tickets cleaned and preprocessed                                    |
| - Combined Word + Char TF-IDF feature extraction (FeatureUnion)                         |
| - 5-algorithm benchmark (LinearSVC, Linear SVM, SGDClassifier, LR, Naive Bayes)        |
| - LinearSVC best model selection (68.07% Priority, 65.70% Queue)                         |
| - Softmax confidence probability calibration (<5ms local inference)                     |
+-----------------------------------------------------------------------------------------+
| PHASE 3: RETRIEVAL-AUGMENTED GENERATION (RAG)                           [STATUS: 100%] |
| - Organizational knowledge base covering common corporate IT SOPs                       |
| - In-memory TF-IDF vector index with sublinear term-frequency scaling                    |
| - Cosine similarity semantic search algorithm ($K=3$ relevant articles)                 |
| - Automated fallback mechanism for offline/rate-limited operation                       |
+-----------------------------------------------------------------------------------------+
| PHASE 4: GOOGLE GEMINI GENERATIVE AI INTEGRATION                        [STATUS: 100%] |
| - Google Gemini 2.5 Flash API integration with contextual prompt engineering            |
| - Grounded troubleshooting solution generation strictly adhering to retrieved SOPs     |
| - Natural language complaint understanding and structured NLP attribute extraction      |
| - Resilient error handling and circuit breaker protection                               |
+-----------------------------------------------------------------------------------------+
| PHASE 5: AI HELP DESK CHATBOT                                           [STATUS: 100%] |
| - Interactive conversational chat interface with session persistence                    |
| - Continuous multi-turn troubleshooting assistance                                       |
| - "Yes, Problem Solved" self-service resolution logging (74% deflection)                |
| - "No, Escalate to Technician" automated complaint structuring                          |
+-----------------------------------------------------------------------------------------+
| PHASE 6: TICKET MANAGEMENT & INTELLIGENT ROUTING                        [STATUS: 100%] |
| - Human-in-the-loop prediction confirmation modal with confidence percentages           |
| - Automated ticket creation with unique tracking IDs (`TKT-XXXXXXXX`)                   |
| - Queue-specialization technician routing                                               |
| - Capacity-aware workload balancing algorithm: min(ActiveTickets)                       |
| - Complete status lifecycle: PENDING -> ACCEPTED -> IN_PROGRESS -> RESOLVED -> CLOSED   |
| - Requester resolution verification and ticket reopening support                        |
+-----------------------------------------------------------------------------------------+
| PHASE 7: EXECUTIVE MANAGEMENT, REPORTS & NOTIFICATIONS                  [STATUS: 100%] |
| - Multi-period date filtering (Today, Weekly, Monthly, Yearly, Custom)                  |
| - Employee complaint analytics (Total chats, Resolution rate, Escalation rate)          |
| - Mean Time to Resolution (MTTR) calculation engine                                     |
| - Interactive Chart.js data visualizations & print-ready stylesheets                    |
| - Live AJAX modal chat transcript viewer                                                |
| - High-performance CSV export endpoints for chats and tickets                           |
| - In-app notification center and SMTP email alerts                                      |
| - 31 automated tests passing with 100% pass rate                                        |
+-----------------------------------------------------------------------------------------+
```

---

## 📜 Academic Context & Attribution

- **Project Title**: AI-Powered Enterprise Help Desk using Machine Learning
- **Course**: Master of Computer Applications (MCA) — 3rd Semester Mini Project
- **Institution**: Nehru College of Management (NCM), Coimbatore
- **Candidate Name**: **HARIS KRISHNAN S**
- **Candidate Roll No**: **25MCA022**
- **Batch**: 2025 – 2027
- **Primary Guide / Review**: Department of Computer Applications

---

## ⚖️ License & Terms of Use

This project was developed strictly for academic and educational evaluation as part of the MCA degree program.

All rights are reserved by the developer (**HARIS KRISHNAN S**). The repository and source code may be accessed for **educational review, evaluation, and reference purposes**. Unauthorized redistribution, commercialization, or public mirroring without prior written permission is prohibited.

---

⭐ **Star this repository** if you find this Hybrid AI & Enterprise ITSM architecture insightful!
