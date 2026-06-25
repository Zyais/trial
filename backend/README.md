# Ultimatix Automation – Backend

Django + DRF + MongoEngine + CrewAI (local Ollama).

## Architecture

```
              ┌──────────────────────────┐
   prompt --> │  SUPER AGENT (supervisor)│
              │  routes to sub-agents    │
              └──────────────┬───────────┘
                             │
       ┌─────────────────────┼──────────────────────┐
       ▼                     ▼                      ▼
 ┌───────────┐         ┌──────────────┐       ┌────────────┐
 │ LEAVE     │         │ TIMESHEET    │       │ GHD        │
 │ sub-agent │         │ sub-agent    │       │ sub-agent  │
 └─────┬─────┘         └──────┬───────┘       └─────┬──────┘
       │                      │                     │
       └──────────────┬───────┴─────────────────────┘
                      ▼
              ┌──────────────────┐
              │ VALIDATOR AGENT  │   (called from each view after DB write)
              └─────┬────────────┘
                    ▼
            JSON response → frontend
            { status, agent, steps, message }
```

## Folder layout

```
backend/
├── core/                     Django project (settings, urls, wsgi)
├── apps/
│   ├── authentication/       Login/register + JWT auth backend
│   ├── employees/            Employee mongo doc + profile/task APIs
│   ├── attendance/           Timesheet CRUD + AI chat endpoint
│   ├── leave/                Leave CRUD + AI chat endpoint
│   ├── ghd/                  Global Helpdesk (tickets/RFCs) + AI chat endpoint
│   └── agents/
│       ├── llm_config.py     Local Ollama LLM config (llama3.1 default)
│       ├── crew_main.py      Supervisor routing logic
│       ├── base/             supervisor_agent + validator_agent
│       ├── registry/         AGENT_REGISTRY map
│       ├── leave/            Leave sub-agent + service + tools + memory
│       ├── timesheet/        Timesheet sub-agent + service + tools + memory
│       └── ghd/              GHD sub-agent + service + tools + memory + catalogue mock
├── requirements.txt
├── seed_data.py              Creates demo employee EMP1001 / password123
└── manage.py
```

## Prerequisites

* Python 3.10+
* MongoDB running locally on `mongodb://localhost:27017`
* Ollama installed locally with a model pulled

  ```bash
  ollama pull llama3.1
  ollama serve
  ```

## Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Seed a demo employee (EMP1001 / password123)
python seed_data.py

# Run dev server
python manage.py runserver
```

The API will be at `http://127.0.0.1:8000/api`.

## Environment variables (optional)

| Var               | Default                  |
|-------------------|--------------------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` |
| `OLLAMA_MODEL`    | `llama3.1`               |
| `MONGO_HOST`      | `localhost`              |
| `MONGO_PORT`      | `27017`                  |
| `MONGO_DB_NAME`   | `employee_automation`    |
| `JWT_SECRET`      | `jwt-dev-secret-change-me` |
| `DJANGO_SECRET_KEY` | `dev-secret-key-change-me-in-production` |

## API endpoints (most important)

```
POST /api/auth/login              { emp_id, password } -> { token, employee }
POST /api/auth/register           { emp_id, name, email, password }

GET  /api/employees/profile
GET  /api/employees/tasks

GET  /api/attendance/month/?year=YYYY&month=MM
POST /api/attendance/fill         { date, hours, task_hours, notes }
POST /api/attendance/fill-week    { hours, task_hours, notes }
POST /api/attendance/ai-chat      { message: "text or {...}" }   <-- AI

GET  /api/leave/balance
GET  /api/leave/list
POST /api/leave/apply             { leave_type, start_date, end_date, reason }
POST /api/leave/ai-chat           { message: "text or {...}" }   <-- AI

GET  /api/ghd/catalogues
GET  /api/ghd/list
POST /api/ghd/register            { catalogue, catalogue_item, description, ... }
POST /api/ghd/ai-chat             { message: "text or {...}" }   <-- AI
```

All authenticated endpoints expect `Authorization: Bearer <jwt>`.

## Adding new agents

1. Create `apps/agents/<name>/` with `__init__.py`, `agent.py`, `memory.py`,
   `tools.py`, `service.py` (mirror leave/timesheet/ghd).
2. Register the service function in `apps/agents/registry/agent_registry.py`.
3. Add the keyword in `KEYWORD_ROUTES` (and the prompt) of
   `apps/agents/crew_main.py`.
4. Add an `ai-chat/` view that wraps `process_main_agent`, writes the DB,
   then calls the `validator_agent`. Reuse the 4-stage status pattern
   (`Analysis → Integration → Verification → Execution`).

## Testing the agents (without the frontend)

```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"emp_id":"EMP1001","password":"password123"}' | python -c "import sys,json;print(json.load(sys.stdin)['token'])")

curl -X POST http://127.0.0.1:8000/api/leave/ai-chat/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message":"Apply sick leave today for fever"}'

curl -X POST http://127.0.0.1:8000/api/attendance/ai-chat/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message":"Fill timesheet 8 hours today on assigned task"}'

curl -X POST http://127.0.0.1:8000/api/ghd/ai-chat/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message":"My Outlook mailbox is broken, please raise a ticket"}'
```
