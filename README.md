# AI-First CRM – HCP Interaction Management

An AI-powered Customer Relationship Management (CRM) application designed for managing interactions with Healthcare Professionals (HCPs).

The application combines a structured interaction logging interface with a conversational AI assistant, enabling field representatives to manually log HCP interactions, generate structured interaction data from natural language, retrieve CRM information conversationally, manage follow-ups, and receive AI-generated summaries and recommended actions.

The system is built using **React, FastAPI, MySQL, SQLAlchemy, LangGraph, Groq, and Llama 3.3 70B**.

---

## Project Objective

The objective of this project is to design and implement an **AI-first CRM HCP interaction module** that provides users with two flexible ways to work with interaction data:

1. A structured interface for manually logging HCP interactions.
2. An AI-powered conversational interface for interacting with CRM data using natural language.

The application demonstrates how Large Language Models and agentic workflows can be integrated with traditional CRM systems while keeping the database as the source of truth.

---

## Key Features

### Structured HCP Interaction Logging

Users can manually log interaction details including:

- HCP Name
- Interaction Type
- Interaction Date
- Topics Discussed
- Notes
- Follow-up Requirement
- Follow-up Date

When an interaction is saved, the system automatically generates:

- AI-generated interaction summary
- Recommended next action

The complete interaction is then stored in the MySQL database.

---

### AI-Assisted Interaction Logging

Users can describe an HCP interaction in natural language.

Example:

> Met Dr. Riya Raju in person today and discussed chest pain and shortness of breath. She recommended an immediate X-Ray and ECG. Follow-up is required on the 8th day with the latest ECG report.

The AI extracts structured information including:

- HCP name
- Interaction type
- Interaction date
- Topics discussed
- Detailed notes
- Follow-up requirement
- Follow-up date

The extracted information can then be used to populate and process the interaction.

The extraction pipeline also supports relative date expressions such as:

- Today
- Tomorrow
- After 7 days
- Next week
- On the 8th day

---

### AI Interaction Analysis

Whenever an interaction is created or updated, the application sends the interaction information to the LLM for analysis.

The model generates:

**AI Summary**

A concise professional summary of the interaction.

**Recommended Action**

A suggested next action based on the interaction and follow-up information.

These AI-generated insights are stored together with the interaction in the CRM database.

---

### Conversational CRM Assistant

The application includes an AI assistant powered by **LangGraph and Llama 3.3 70B**.

Users can interact with CRM data using natural-language queries such as:

- Show me all HCP interactions.
- Show interactions with Dr. Riya Raju.
- Show all pending follow-ups.
- Show follow-ups scheduled after 11 July 2026.
- Log a new interaction.
- Update an existing interaction.

The LLM interprets the user's request and selects the appropriate CRM tool through the LangGraph agent workflow.

---

## Technology Stack

### Frontend

- React
- Vite
- JavaScript
- CSS

### Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy

### Database

- MySQL
- PyMySQL

### AI and Agent Framework

- LangGraph
- LangChain
- Groq API
- Llama 3.3 70B Versatile

---

## High-Level System Architecture

```text
                        USER
                          |
                          v
                 React + Vite Frontend
                          |
              +-----------+-----------+
              |                       |
              v                       v
      Structured Interaction     AI Workspace
              |                       |
              |                +------+------+
              |                |             |
              |                v             v
              |             AI Log      AI CRM Chat
              |                |             |
              +----------------+-------------+
                               |
                               v
                         FastAPI Backend
                               |
                 +-------------+-------------+
                 |             |             |
                 v             v             v
          AI Extraction   AI Analysis   LangGraph Agent
                 |             |             |
                 |             |        Tool Selection
                 |             |             |
                 +-------------+-------------+
                               |
                               v
                          SQLAlchemy
                               |
                               v
                             MySQL
```

---

## AI Architecture

The project contains three separate AI workflows.

### 1. AI Interaction Extraction

```text
Natural Language Interaction
        |
        v
Interaction Extraction Prompt
        |
        v
Llama 3.3 70B via Groq
        |
        v
Structured JSON
        |
        v
Interaction Data
```

The extraction prompt instructs the model to preserve important clinical recommendations, medicines, tests, reports, instructions, and follow-up requirements.

The response is processed as JSON before being returned to the frontend.

---

### 2. AI Interaction Analysis

```text
Interaction Data
        |
        v
AI Analysis Prompt
        |
        v
Llama 3.3 70B
        |
        +-------------------+
        |                   |
        v                   v
    AI Summary      Recommended Action
        |                   |
        +---------+---------+
                  |
                  v
                MySQL
```

This workflow is triggered when an interaction is created or updated.

---

### 3. LangGraph CRM Agent

```text
User Message
     |
     v
LangGraph Assistant Node
     |
     v
Llama 3.3 70B
     |
     v
Does the request require a CRM operation?
     |
   +---+---+
   |       |
  No      Yes
   |       |
   v       v
Answer   ToolNode
           |
           v
      CRM Tool Execution
           |
           v
         MySQL
           |
           v
      Tool Result
           |
           v
    Assistant Node
           |
           v
     Final Response
```

The LLM does not directly manipulate the database. Instead, it determines which CRM tool should be executed.

This keeps database operations controlled and allows MySQL to remain the source of truth.

---

## LangGraph Agent Tools

The CRM agent has access to five tools.

### `get_interactions`

Retrieves all HCP interactions stored in the CRM.

### `log_interaction`

Creates a new HCP interaction.

The tool also generates an AI summary and recommended action before storing the interaction.

### `edit_interaction`

Updates an existing interaction.

After modification, the AI summary and recommended action are regenerated to reflect the latest information.

### `search_hcp_interactions`

Searches interaction history using an HCP name.

### `get_follow_ups`

Retrieves interactions requiring follow-up.

It can also filter follow-ups scheduled after a specified date.

---

## LangGraph Workflow

The conversational assistant is implemented using a LangGraph `StateGraph`.

The graph contains two primary nodes:

```text
START
  |
  v
Assistant Node
  |
  +----------------------+
  |                      |
  | Tool Required        | No Tool Required
  v                      v
ToolNode             Final Response
  |
  v
Assistant Node
  |
  v
Final Response
```

The assistant node uses the LLM to interpret user requests.

If a CRM operation is required, LangGraph routes execution to the `ToolNode`.

After the tool executes, its result is returned to the assistant node, which generates the final response.

---

## Conversation Memory

The LangGraph agent uses `MemorySaver` as a checkpointer.

Each chat request includes a `thread_id`.

This allows conversation state to be maintained across multiple interactions within the same thread.

---

## Why LangGraph?

LangGraph was used to provide structured orchestration between the LLM and CRM tools.

Instead of allowing the LLM to directly access the database, LangGraph enables the application to follow a controlled workflow:

```text
User Intent
    |
    v
LLM Reasoning
    |
    v
Tool Selection
    |
    v
Business Logic
    |
    v
Database Operation
    |
    v
LLM Response
```

This architecture separates language reasoning from database operations and makes the AI workflow easier to extend with additional tools in the future.

---

## LLM Configuration

The project uses:

```text
Model: llama-3.3-70b-versatile
Provider: Groq
Temperature: 0
```

The model is used for:

- Natural-language interaction extraction
- AI interaction summaries
- Recommended next actions
- CRM intent interpretation
- LangGraph tool selection
- Conversational response generation

A temperature of `0` is used to reduce randomness and improve consistency for CRM-oriented tasks.

Groq provides low-latency model inference, making it suitable for an interactive AI assistant prototype.

---

## Database Design

The application uses a MySQL table named:

```text
interactions
```

The interaction model contains:

| Field | Description |
|---|---|
| `id` | Unique interaction identifier |
| `hcp_name` | Healthcare Professional name |
| `interaction_type` | Type of interaction |
| `interaction_date` | Date of interaction |
| `topics_discussed` | Topics discussed during the interaction |
| `notes` | Detailed interaction notes |
| `follow_up_required` | Indicates whether follow-up is required |
| `follow_up_date` | Scheduled follow-up date |
| `ai_summary` | AI-generated interaction summary |
| `recommended_action` | AI-generated recommended next action |

SQLAlchemy ORM is used to communicate with MySQL.

---

## API Endpoints

### Core API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Verify backend availability |
| GET | `/health` | Backend health check |
| POST | `/interactions` | Create an interaction |
| GET | `/interactions` | Retrieve all interactions |
| PUT | `/interactions/{interaction_id}` | Update an interaction |
| POST | `/interactions/extract` | Extract structured interaction data using AI |
| POST | `/agent/chat` | Communicate with the LangGraph CRM agent |

### Development / Testing Endpoints

The backend also contains test endpoints for validating individual tools and the LangGraph agent during development.

---

## Project Structure

```text
ai-first-crm/
|
+-- backend/
|   |
|   +-- app/
|   |   |
|   |   +-- agent/
|   |   |   +-- graph.py
|   |   |   +-- tools.py
|   |   |   +-- interaction_ai.py
|   |   |   +-- interaction_extractor.py
|   |   |
|   |   +-- main.py
|   |   +-- database.py
|   |   +-- db_models.py
|   |   +-- models.py
|   |
|   +-- requirements.txt
|
+-- frontend/
|   |
|   +-- src/
|   |   +-- components/
|   |   +-- App.jsx
|   |   +-- App.css
|   |   +-- index.css
|   |
|   +-- package.json
|   +-- package-lock.json
|   +-- vite.config.js
|
+-- README.md
+-- LICENSE
+-- .gitignore
```

---

## Installation and Setup

### Prerequisites

Install:

- Python
- Node.js
- MySQL Server
- MySQL Workbench
- Git

A Groq API key is also required for AI functionality.

---

## Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file inside the backend directory.

Example:

```env
GROQ_API_KEY=your_groq_api_key

DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=your_database_name
```

The `.env` file is excluded from Git using `.gitignore` to prevent credentials and API keys from being committed.

---

## Run the Backend

From the backend directory, run:

```bash
uvicorn app.main:app --reload
```

The API will normally be available at:

```text
http://127.0.0.1:8000
```

FastAPI interactive API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

---

## Frontend Setup

Navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the Vite development server:

```bash
npm run dev
```

The frontend will normally run at:

```text
http://localhost:5173
```

---

## Example AI CRM Queries

The conversational assistant can process requests such as:

```text
Show me all HCP interactions.
```

```text
Show interactions with Dr. Riya Raju.
```

```text
Show me all pending follow-ups.
```

```text
Show me all pending follow-ups scheduled after 11th July 2026.
```

The LangGraph agent determines the appropriate CRM tool and returns the result conversationally.

---

## Security Considerations

Sensitive credentials are stored using environment variables.

The following files and directories should not be committed:

```text
.env
venv/
node_modules/
__pycache__/
```

For a production deployment, additional security measures such as authentication, authorization, secret management, HTTPS, rate limiting, audit logging, and stricter CORS configuration should be implemented.

---

## Future Improvements

Potential improvements include:

- User authentication and authorization
- Role-based access control
- Dedicated HCP profile management
- Interaction analytics dashboard
- Calendar integration
- Automated follow-up reminders
- Persistent production-grade conversation memory
- Improved structured-output validation
- Advanced error handling
- Docker containerization
- Cloud deployment
- CI/CD pipeline
- Automated testing
- Audit logging and monitoring

---

## Project Status

The current implementation demonstrates a functional AI-first HCP interaction management workflow integrating:

- Structured CRM interaction logging
- Natural-language AI interaction extraction
- AI-generated summaries
- AI-generated recommended actions
- LangGraph agent orchestration
- LLM tool calling
- Conversational CRM retrieval
- Follow-up management
- MySQL persistence

---

## Author

**Yelamanchilli Venkata Sai Dheeraj**

Computer Science Engineering – Artificial Intelligence & Machine Learning

AI/ML | Data Analytics | Software Development
