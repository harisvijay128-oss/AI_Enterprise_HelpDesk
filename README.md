````markdown
# AI-Powered Enterprise Help Desk using Machine Learning

> An intelligent enterprise help desk system that combines **Generative AI, Retrieval-Augmented Generation (RAG), Natural Language Processing (NLP), and Machine Learning** to understand employee complaints, provide automated troubleshooting assistance, classify support queues, predict ticket priority, and manage technician-based ticket resolution.

---

## 📌 Project Overview

The **AI-Powered Enterprise Help Desk** is an intelligent web-based support system designed for organizations where employees use computers, laptops, software, networks, and other office systems.

The system helps employees report technical issues through an **AI chatbot** instead of directly contacting technicians.

The chatbot first attempts to understand the employee's complaint and provide a troubleshooting solution using a combination of **RAG and Gemini Generative AI**.

If the issue is not resolved, the system uses trained **Machine Learning models** to predict:

- Support queue / department
- Ticket priority

The employee must review and confirm the AI/ML prediction before a support ticket is created.

After confirmation, the ticket is routed to the appropriate support queue and assigned to an available technician. The technician can accept or reject the assignment, work on the issue, and update its status. Finally, the employee confirms whether the issue has been resolved.

---

# 🎯 Objectives

The main objectives of this project are:

1. Provide an intelligent chatbot-based help desk.
2. Understand employee complaints using NLP and Generative AI.
3. Retrieve relevant troubleshooting information using RAG.
4. Generate automated troubleshooting solutions.
5. Classify unresolved complaints into appropriate support queues.
6. Predict ticket priority using Machine Learning.
7. Allow employees to confirm AI/ML predictions before ticket creation.
8. Automatically route tickets to the appropriate support team.
9. Assign tickets to available technicians.
10. Provide ticket status tracking.
11. Allow administrators to manage employees and technicians.
12. Provide dashboards, reports, and ticket monitoring.
13. Reduce manual help desk workload.
14. Improve response and ticket-routing efficiency.

---

# 🧠 AI Architecture

The system follows a hybrid AI architecture.

```text
Employee
   │
   ▼
AI Help Desk Chatbot
   │
   ▼
Complaint Understanding
   │
   ├──────────────► RAG Knowledge Retrieval
   │                       │
   │                       ▼
   │                Relevant Knowledge
   │
   ▼
Gemini Generative AI
   │
   ├── Understand Complaint
   ├── NLP / Complaint Structuring
   └── Generate Troubleshooting Solution
   │
   ▼
Issue Resolved?
   │
   ├── YES ─────────► Conversation Completed
   │
   └── NO
        │
        ▼
Supervised Machine Learning
        │
        ├── Queue Prediction
        │
        └── Priority Prediction
        │
        ▼
Employee Confirmation
        │
        ▼
Create Support Ticket
        │
        ▼
Queue / Support Team
        │
        ▼
Technician Assignment
        │
        ▼
Technician Accepts / Rejects
        │
        ▼
Work on Ticket
        │
        ├── Resolved
        │
        └── Failed
        │
        ▼
Employee Confirmation
        │
        ▼
Closed / Reopened
````

---

# 🤖 AI Components

## 1. Generative AI

**Google Gemini API** is used for:

* Understanding employee complaints
* Natural language interaction
* Generating troubleshooting solutions
* Structuring complaint information
* Providing contextual responses

Gemini is used at runtime and does **not train the supervised Machine Learning models**.

---

## 2. Retrieval-Augmented Generation (RAG)

The RAG component retrieves relevant information from the organization's approved knowledge base.

Example:

```text
Employee:
"My laptop is connected to Wi-Fi but internet is not working."

        ↓

RAG Retrieval

        ↓

Relevant Knowledge:
- Check Wi-Fi connection
- Check IP configuration
- Restart network adapter
- Test DNS connectivity

        ↓

Gemini

        ↓

Generated Troubleshooting Instructions
```

RAG is responsible for **knowledge retrieval**, not ticket classification.

---

## 3. Machine Learning

Machine Learning is used when the employee's issue remains unresolved.

The system predicts:

### Queue Prediction

Determines the appropriate support queue.

Examples:

```text
Network
Hardware
Software
Security
Database
Application
```

### Priority Prediction

Determines the urgency of the ticket.

Examples:

```text
Low
Medium
High
Critical
```

The queue model and priority model are trained using historical labeled ticket data.

---

# 🔄 Complete Ticket Workflow

```text
Employee Complaint
       ↓
AI Chatbot
       ↓
RAG Knowledge Retrieval
       ↓
Gemini AI Response
       ↓
Problem Solved?
   ┌───┴────┐
  YES      NO
   │        │
Close    ML Prediction
            │
            ├── Queue
            └── Priority
                  │
                  ▼
        Employee Confirmation
                  │
                  ▼
            Ticket Created
                  │
                  ▼
          Support Queue
                  │
                  ▼
       Technician Assignment
                  │
           ┌──────┴──────┐
        Accept          Reject
           │               │
           ▼               ▼
      In Progress       Rejected
           │
      ┌────┴────┐
   Resolved    Failed
      │           │
      ▼           ▼
Employee       Rework /
Confirmation   Close
      │
      ▼
   Closed
```

---

# 👥 User Roles

The system contains three main roles.

## 👨‍💼 Administrator / Manager

The administrator manages the complete help desk system.

### Responsibilities

* Admin login
* View dashboard
* Approve employees
* Reject employees
* Suspend employees
* Activate employees
* Create technicians
* Suspend technicians
* Activate technicians
* View all tickets
* Monitor ticket status
* View system statistics
* Generate reports

---

## 👨‍💻 Employee

Employees use the AI help desk to report technical issues.

### Responsibilities

* Create account
* Wait for administrator approval
* Login after approval
* Use AI chatbot
* Describe technical problems
* Receive troubleshooting assistance
* Confirm unresolved issues
* Review ML predictions
* Confirm queue and priority
* Create support ticket
* Track ticket status
* Confirm ticket resolution
* Reopen unresolved tickets when supported

> Employees do not directly assign tickets to technicians.

---

## 🧑‍🔧 Technician

Technicians handle assigned support tickets.

### Responsibilities

* Login
* View assigned tickets
* Accept ticket assignment
* Reject ticket assignment
* Update ticket status
* Add work comments
* Resolve technical issues
* Mark tickets as failed when unable to resolve

---

# 📊 Ticket Status

The system uses the following ticket lifecycle:

| Status        | Description                             |
| ------------- | --------------------------------------- |
| `PENDING`     | Ticket is waiting for technician action |
| `ACCEPTED`    | Technician accepted the ticket          |
| `REJECTED`    | Technician rejected the assignment      |
| `IN_PROGRESS` | Technician is working on the issue      |
| `RESOLVED`    | Technician marked the issue as resolved |
| `FAILED`      | Technician could not resolve the issue  |
| `CLOSED`      | Employee confirmed resolution           |
| `REOPENED`    | Employee reopened the ticket            |

---

# 🏗️ Technology Stack

## Backend

* Python
* Flask
* Flask-MySQLdb
* Werkzeug

## Frontend

* HTML5
* CSS3
* JavaScript
* Bootstrap

## Database

* MySQL

## Artificial Intelligence

* Google Gemini API
* Retrieval-Augmented Generation
* Natural Language Processing

## Machine Learning

* Scikit-learn
* Logistic Regression
* Linear Support Vector Machine
* Multinomial Naive Bayes
* Transformer-based models *(planned/experimental)*

## Development Tools

* Visual Studio Code
* MySQL Workbench
* Git
* GitHub
* Python Virtual Environment

---

# 📁 Project Structure

```text
AI_Enterprise_HelpDesk/
│
├── app.py
├── config.py
├── requirements.txt
├── .env
├── .gitignore
├── README.md
│
├── database/
│   ├── __init__.py
│   ├── database.py
│   ├── schema.sql
│   ├── seed.sql
│   └── create_admin.py
│
├── routes/
│   ├── __init__.py
│   ├── auth.py
│   ├── admin.py
│   ├── employee.py
│   ├── technician.py
│   ├── chatbot.py
│   ├── tickets.py
│   └── reports.py
│
├── services/
│   ├── __init__.py
│   ├── gemini_service.py
│   ├── rag_service.py
│   ├── nlp_service.py
│   ├── ml_service.py
│   ├── ticket_service.py
│   ├── assignment_service.py
│   ├── notification_service.py
│   └── email_service.py
│
├── ml/
│   ├── __init__.py
│   ├── train_models.py
│   ├── train_transformer.py
│   ├── evaluate_models.py
│   ├── predict.py
│   ├── preprocess.py
│   └── utils.py
│
├── dataset/
│   ├── tickets.csv
│   └── README.md
│
├── models/
│   ├── queue_model.pkl
│   ├── priority_model.pkl
│   ├── queue_labels.pkl
│   ├── priority_labels.pkl
│   ├── transformer_queue/
│   └── transformer_priority/
│
├── reports/
│   ├── dataset/
│   ├── queue/
│   ├── priority/
│   ├── transformer/
│   ├── experiment_summary.csv
│   └── experiment_summary.json
│
├── rag/
│   ├── build_knowledge_base.py
│   ├── embeddings.py
│   ├── retrieve.py
│   ├── knowledge_base/
│   │   └── knowledge_base.json
│   └── vector_store/
│       └── .gitkeep
│
├── templates/
│   ├── base.html
│   ├── landing.html
│   │
│   ├── auth/
│   │   ├── signin.html
│   │   ├── signup.html
│   │   ├── forgot_password.html
│   │   ├── reset_password.html
│   │   └── verify_account.html
│   │
│   ├── admin/
│   │   ├── dashboard.html
│   │   ├── employees.html
│   │   ├── technicians.html
│   │   ├── users.html
│   │   ├── ticket_detail.html
│   │   ├── tickets.html
│   │   ├── reports.html
│   │   ├── profile.html
│   │   └── create_technician.html
│   │
│   ├── employee/
│   │   ├── dashboard.html
│   │   ├── chatbot.html
│   │   ├── tickets.html
│   │   ├── ticket_detail.html
│   │   └── profile.html
│   │
│   └── technician/
│       ├── dashboard.html
│       ├── tickets.html
│       └── ticket_detail.html
│
├── static/
│   ├── css/
│   ├── js/
│   ├── images/
│   └── uploads/
│
├── utils/
│   ├── __init__.py
│   ├── decorators.py
│   ├── validators.py
│   ├── security.py
│   ├── helpers.py
│   └── constants.py
│
├── logs/
│   └── .gitkeep
│
├── tests/
│   ├── __init__.py
│   ├── test_auth.py
│   ├── test_ml.py
│   ├── test_chatbot.py
│   ├── test_tickets.py
│   └── test_assignment.py
│
└── docs/
    ├── project_architecture.md
    ├── database_design.md
    ├── ml_model.md
    ├── chatbot_workflow.md
    ├── rag_workflow.md
    ├── gemini_workflow.md
    ├── ticket_workflow.md
    └── api_documentation.md
```

---

# 💻 System Requirements

Recommended environment:

| Requirement     | Specification           |
| --------------- | ----------------------- |
| OS              | Windows 10/11           |
| Python          | 3.11+                   |
| Database        | MySQL 8.0+              |
| RAM             | 8 GB minimum            |
| Recommended RAM | 16 GB                   |
| Storage         | 5 GB+ free space        |
| Browser         | Chrome / Edge / Firefox |
| Internet        | Required for Gemini API |

---

# ⚙️ Installation

## 1. Clone the Repository

```bash
git clone https://github.com/harisvijay128-oss/AI_Enterprise_HelpDesk.git
```

Move into the project directory:

```bash
cd AI_Enterprise_HelpDesk
```

---

# 🐍 2. Create Virtual Environment

Windows:

```powershell
python -m venv venv
```

Activate the virtual environment:

```powershell
venv\Scripts\activate
```

If activation is successful, the terminal should show something similar to:

```text
(venv) D:\Haris\Mini Project\AI_Enterprise_HelpDesk>
```

---

# 📦 3. Install Dependencies

Run:

```powershell
python -m pip install --upgrade pip
```

Then:

```powershell
pip install -r requirements.txt
```

---

# 🗄️ 4. Create MySQL Database

Open **MySQL Workbench** and execute:

```sql
CREATE DATABASE IF NOT EXISTS ai_enterprise_helpdesk
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

Select the database:

```sql
USE ai_enterprise_helpdesk;
```

---

# 🧱 5. Create Database Tables

Open:

```text
database/schema.sql
```

Execute the complete SQL script in MySQL Workbench.

After execution, verify the tables:

```sql
SHOW TABLES;
```

The database should contain tables such as:

```text
users
tickets
ticket_predictions
ticket_updates
notifications
chat_sessions
chat_messages
password_reset_tokens
```

---

# 🔐 6. Configure Environment Variables

Create a `.env` file in the project root:

```text
AI_Enterprise_HelpDesk/
│
├── .env
├── app.py
├── config.py
└── ...
```

Example:

```env
SECRET_KEY=YOUR_GENERATED_SECRET_KEY

MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=YOUR_MYSQL_PASSWORD
MYSQL_DB=ai_enterprise_helpdesk

ADMIN_EMAIL=admin@aihelpdesk.local
ADMIN_PASSWORD=Admin@12345
```

---

# 🔑 Generate Flask Secret Key

Do not use a publicly shared secret key.

Generate one using:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Copy the generated value into:

```env
SECRET_KEY=YOUR_GENERATED_SECRET_KEY
```

Example:

```env
SECRET_KEY=generated-long-random-secret-key
```

> Never commit your `.env` file or API keys to GitHub.

---

# 👨‍💼 7. Create Administrator Account

After creating the database tables, run:

```powershell
python database\create_admin.py
```

The administrator account will be created using the values configured in `.env`.

Default development credentials:

```text
Email:    admin@aihelpdesk.local
Password: Admin@12345
```

For actual deployment, change the default credentials.

---

# ▶️ 8. Run the Application

Start Flask:

```powershell
python app.py
```

Expected output:

```text
* Running on http://127.0.0.1:5000
```

Open your browser:

```text
http://127.0.0.1:5000
```

Health check:

```text
http://127.0.0.1:5000/health
```

Expected response:

```json
{
    "status": "ok"
}
```

---

# 🔑 Authentication Flow

## Employee Registration

```text
Employee
   ↓
Signup
   ↓
Account created
   ↓
Status = PENDING
   ↓
Administrator reviews account
   ↓
Approve
   ↓
Status = ACTIVE
   ↓
Employee Login
```

Employees cannot log in before administrator approval.

---

## Technician Creation

Technicians are created by the administrator.

```text
Administrator
      ↓
Create Technician
      ↓
Technician Account
      ↓
Status = ACTIVE
      ↓
Technician Login
```

There is no public technician registration process.

---

# 🔒 Security

The project includes basic security mechanisms such as:

* Password hashing
* Session-based authentication
* Role-based authorization
* Environment variables
* Protected admin routes
* Protected employee routes
* Protected technician routes
* Login status validation
* Unique email validation
* Secure session configuration

Passwords are never stored as plain text.

The project uses Werkzeug password hashing:

```python
generate_password_hash()
```

and:

```python
check_password_hash()
```

---

# 🧪 Machine Learning Dataset

The system uses historical help desk ticket information for supervised learning.

Main dataset fields:

```text
Body
Department
Priority
Tags
```

The input features are primarily derived from:

```text
Body + Tags
```

The models are trained to predict:

```text
Queue / Department
Priority
```

---

# 📈 Machine Learning Experiments

The initial classical Machine Learning experiments include:

### Logistic Regression

Used as a baseline classification model.

### Linear SVM

Used for high-dimensional text classification.

### Multinomial Naive Bayes

Used as a lightweight text classification algorithm.

The best-performing classical model in the initial experiment was **Linear SVM** for both queue and priority prediction.

Initial evaluation results:

| Task               | Accuracy | F1 Score |
| ------------------ | -------: | -------: |
| Queue / Department |   65.55% |   65.48% |
| Priority           |   68.80% |   68.73% |

These are initial experimental results and may improve through preprocessing, feature engineering, dataset balancing, hyperparameter tuning, and transformer-based experimentation.

---

# 🧪 Dataset Processing

Initial dataset processing:

```text
Original records       : 29,651
Processed records      : 25,223

Training records       : 20,178
Testing records        : 5,045

Train/Test split       : 80/20
Random state           : 42
```

---

# 🧠 Model Training Workflow

```text
Historical Ticket Dataset
          ↓
Data Cleaning
          ↓
Preprocessing
          ↓
Feature Extraction
          ↓
Train/Test Split
          ↓
Model Training
          ↓
Model Evaluation
          ↓
Best Model Selection
          ↓
Save Model
          ↓
Flask Application
          ↓
Live Prediction
```

---

# 🔬 Model Evaluation

The project can evaluate models using:

* Accuracy
* Precision
* Recall
* F1 Score
* ROC-AUC
* Confusion Matrix
* Classification Report

The generated reports are stored inside:

```text
reports/
```

---

# 🧠 RAG Workflow

The RAG system follows:

```text
Knowledge Base
      ↓
Document Processing
      ↓
Embedding Generation
      ↓
Vector Store
      ↓
Employee Complaint
      ↓
Similarity Search
      ↓
Relevant Knowledge
      ↓
Gemini
      ↓
Troubleshooting Response
```

The knowledge base should contain approved organizational troubleshooting information.

Examples:

```text
Wi-Fi troubleshooting
Printer troubleshooting
Windows issues
Software installation
Password issues
Network connectivity
Email problems
Hardware problems
```

---

# 🔄 AI + ML Integration

The important distinction between the AI components is:

| Component          | Main Responsibility                             |
| ------------------ | ----------------------------------------------- |
| Gemini             | Complaint understanding and solution generation |
| RAG                | Knowledge retrieval                             |
| NLP                | Text processing and normalization               |
| ML Queue Model     | Support queue prediction                        |
| ML Priority Model  | Ticket priority prediction                      |
| Assignment Service | Technician assignment                           |
| MySQL              | Data persistence                                |

The system does **not** use Gemini to train the Machine Learning models.

Instead:

```text
Historical Labeled Dataset
          ↓
Machine Learning Training
          ↓
Trained ML Models
```

While during runtime:

```text
Employee Complaint
       ↓
Gemini + RAG
       ↓
Structured Complaint
       ↓
ML Models
       ↓
Queue + Priority Prediction
```

---

# 🎫 Ticket Creation Rule

An important business rule is:

> The employee must confirm the predicted queue and priority before the ticket is created.

The employee cannot directly send a ticket to a technician.

Correct flow:

```text
Complaint
   ↓
AI Assistance
   ↓
Issue Not Resolved
   ↓
ML Prediction
   ↓
Employee Confirmation
   ↓
Ticket Creation
   ↓
Queue
   ↓
Technician Assignment
```

---

# 👨‍🔧 Technician Assignment

The Machine Learning queue model predicts the **support queue**, not necessarily an individual technician.

Example:

```text
Employee Complaint
        ↓
Queue Prediction
        ↓
Network Support
        ↓
Available Network Technician
        ↓
Assignment
```

The assignment service can consider:

* Technician availability
* Technician status
* Support queue
* Current workload
* Assignment rules

---

# 📊 Dashboard

The planned dashboards include:

## Administrator Dashboard

Displays:

* Total employees
* Pending employees
* Active employees
* Total technicians
* Active technicians
* Total tickets
* Pending tickets
* Resolved tickets
* Failed tickets
* Ticket statistics
* Reports

## Employee Dashboard

Displays:

* Open tickets
* Pending tickets
* Resolved tickets
* Closed tickets
* Recent ticket activity
* AI chatbot access

## Technician Dashboard

Displays:

* Assigned tickets
* Pending assignments
* Accepted tickets
* In-progress tickets
* Resolved tickets
* Failed tickets

---

# 🧪 Testing

Testing files are maintained inside:

```text
tests/
```

Current planned test modules:

```text
test_auth.py
test_ml.py
test_chatbot.py
test_tickets.py
test_assignment.py
```

Run tests using:

```powershell
pytest
```

---

# 🛠️ Development Phases

## Phase 1 — Core Application

* Flask application
* Configuration
* MySQL connection
* Database schema
* Admin account
* Authentication
* Employee registration
* Employee approval
* Technician creation
* Role-based access
* Basic dashboards

### Status

🟢 Core foundation under development

---

## Phase 2 — Ticket Management

Planned features:

* Ticket creation
* Ticket details
* Ticket status
* Ticket updates
* Technician assignment
* Ticket history
* Notifications

---

## Phase 3 — AI Chatbot

Planned features:

* Employee chatbot
* Chat sessions
* Chat history
* Gemini integration
* Structured complaint extraction
* Troubleshooting responses

---

## Phase 4 — RAG

Planned features:

* Knowledge base
* Document processing
* Embeddings
* Vector search
* Relevant context retrieval
* Context-aware Gemini responses

---

## Phase 5 — Machine Learning

Planned/ongoing features:

* Dataset preprocessing
* Queue classification
* Priority prediction
* Model comparison
* Hyperparameter tuning
* Evaluation reports
* Model persistence
* Flask inference integration

---

## Phase 6 — Reports & Analytics

Planned features:

* Ticket analytics
* Queue statistics
* Priority statistics
* Technician workload
* Resolution statistics
* ML performance reports
* Dashboard charts

---

## Phase 7 — Testing & Deployment

Planned activities:

* Unit testing
* Integration testing
* Security testing
* Performance testing
* UI testing
* Production configuration
* Cloud deployment

---

# 🚀 Future Enhancements

Future versions may include:

* Advanced transformer models
* Better multilingual complaint understanding
* Voice-based help desk
* Email ticket creation
* Real-time notifications
* Technician workload balancing
* SLA monitoring
* Advanced analytics
* Knowledge base administration
* Audit logs
* Advanced role permissions
* Automated report generation
* Cloud deployment
* Mobile-friendly interface
* Production-grade vector database
* Explainable AI features

---

# 🔐 Environment Variables

The following values should remain private:

```text
SECRET_KEY
MYSQL_PASSWORD
GEMINI_API_KEY
EMAIL_PASSWORD
```

Do not commit them to GitHub.

Recommended `.gitignore` entries:

```gitignore
.env
venv/
__pycache__/
*.pyc
*.pyo
*.log

models/*.pkl
models/*.joblib

rag/vector_store/*
!rag/vector_store/.gitkeep

static/uploads/*
logs/*
```

---

# 📝 Important Development Notes

## MySQL

Make sure the MySQL server is running before starting Flask.

Check the database:

```sql
USE ai_enterprise_helpdesk;
SHOW TABLES;
```

---

## Database Schema Error

If you receive:

```text
Table 'ai_enterprise_helpdesk.users' doesn't exist
```

execute:

```text
database/schema.sql
```

in MySQL Workbench before running:

```powershell
python database\create_admin.py
```

---

## Flask Route Error

If you receive:

```text
BuildError: Could not build url for endpoint 'index'
```

make sure the main route in `app.py` is:

```python
@app.route("/")
def index():
    return render_template("landing.html")
```

The endpoint must match:

```jinja2
{{ url_for('index') }}
```

---

# 🖥️ Running the Project

Every time you want to start development:

```powershell
cd "D:\Haris\Mini Project\AI_Enterprise_HelpDesk"
```

Activate the virtual environment:

```powershell
venv\Scripts\activate
```

Run:

```powershell
python app.py
```

Then open:

```text
http://127.0.0.1:5000
```

---

# 📌 Project Information

**Project Title:**
AI-Powered Enterprise Help Desk using Machine Learning

**Project Type:**
MCA 3rd Semester Mini Project

**Domain:**
Artificial Intelligence / Machine Learning / Web Development

**Primary Technologies:**
Python, Flask, MySQL, HTML, CSS, JavaScript

**AI Technologies:**
Gemini, RAG, NLP

**Machine Learning:**
Text Classification and Priority Prediction

**Database:**
MySQL

**Development Status:**
Ongoing

---

# 👨‍💻 Developer

**HARIS KRISHNAN S.**

MCA Student
Nehru College of Management, Coimbatore

### Skills Related to This Project

* Python
* Flask
* MySQL
* SQL
* Machine Learning
* NLP
* Generative AI
* RAG
* HTML
* CSS
* JavaScript
* Git & GitHub

---

# 📜 License

This project is developed as an academic MCA mini project.

All rights are reserved by the developer.

The source code may be viewed for **educational and reference purposes**.

Unauthorized copying, redistribution, modification, or commercial use is not permitted without permission from the developer.

---

# ⚠️ Disclaimer

This project is an academic and development prototype.

AI-generated troubleshooting suggestions should be reviewed and validated before being used in a real enterprise environment.

The system should undergo additional security, privacy, reliability, performance, and testing procedures before production deployment.

---

# ⭐ Project Vision

The long-term goal of this project is to develop an intelligent enterprise support platform that combines:

```text
Generative AI
      +
RAG
      +
NLP
      +
Machine Learning
      +
Automated Ticket Management
      +
Technician Assignment
      +
Analytics
```

to create a smarter, faster, and more efficient enterprise help desk system.

---

## 🔖 Keywords

```text
AI Help Desk
Enterprise Help Desk
Machine Learning
Generative AI
Google Gemini
RAG
Retrieval Augmented Generation
NLP
Ticket Classification
Priority Prediction
Queue Classification
Flask
Python
MySQL
Scikit-learn
SVM
Naive Bayes
Logistic Regression
Chatbot
IT Support
Technical Support
MCA Project
Artificial Intelligence
Machine Learning Project
```

```

### Recommended GitHub presentation

For your repository, I recommend keeping the README in this order:

**Project Overview → Objectives → AI Architecture → User Roles → Workflow → Technology Stack → Project Structure → Installation → Configuration → Database → Running → ML → RAG/Gemini → Testing → Development Phases → Future Enhancements → Developer → License**

This version is also careful to distinguish **Gemini, RAG, ML classification, and technician assignment**, which is important for your MCA project presentation and viva. 
```
