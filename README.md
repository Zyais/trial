# Ultimatix · Nova

An employee-services portal rebuilt around an agentic AI assistant (**Nova**).

```
Prompt (voice/text)
   │
   ▼
Super-agent (router)
   │     LEAVE_AGENT
   │     TIMESHEET_AGENT
   ├───► GHD_AGENT
   │     DOCUMENTS_AGENT
   │     LOCATION_AGENT   ← new
   ▼
Validator-agent  ──►  ✔ completion / ✖ rollback
```

## Stack
- **Backend** — Django + DRF + MongoEngine (MongoDB), CrewAI orchestrator
- **Frontend** — React 19 + Vite + Plain CSS (design tokens)
- **AI** — Ollama / OpenAI compatible LLM via `apps/agents/llm_config.py`

---

## Quick Start

### 1. Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Make sure MongoDB is running locally on :27017
python seed_data.py            # 7 demo employees + tasks + leave balances
python seed_documents.py       # generates per-employee salary slips, insurance, medical, HR policies
python seed_global_samples.py  # writes 3 sample org-wide PDFs
python seed_global_documents.py # ingests global PDFs

python manage.py runserver
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>.

### 3. Demo logins (password: `password123` for all)

| Employee ID | Name                  | Designation             |
|-------------|-----------------------|-------------------------|
| EMP1001     | Aarav Iyer            | Software Engineer II    |
| EMP1002     | Priya Nair            | Software Engineer       |
| EMP1003     | Rohan Mehta           | Tech Lead               |
| EMP1004     | Ananya Reddy          | QA Engineer             |
| EMP1005     | Vikram Joshi          | DevOps Engineer         |
| EMP1006     | Sneha Kapoor          | Product Manager         |
| EMP1007     | Karthik Subramanian   | Senior Data Scientist   |

---

## What Nova can do

Nova lives as a floating button on every authenticated page. Click it, then **type or speak**:

- *"Apply sick leave tomorrow"* → Leave agent
- *"Log 8 hours on assigned task today"* → Timesheet agent
- *"Raise an Outlook ticket — can't access mailbox"* → Helpdesk agent
- *"Show my last month salary slip"* → Documents agent (split-view with chatbot)
- *"Request temporary office access in Chennai next Monday"* → Location agent

### 4-stage pipeline

`Analysis → Integration → Verification → Execution`

A red cross at any stage halts execution and rolls back the DB write.

### Detailed tutorial

On first open, Nova shows a 7-step walk-through (Tutorial). At any time, hit the `?` icon in the modal header to replay it. Skip with the link in the footer at every step.

### Mic everywhere

The mic button is available **at every step** — initial prompt, mid-form, and in the document chat. Speech-to-text and (optional) text-to-speech replies.

---

## Adding org-wide documents

Drop any PDF into `backend/global_documents/` and run:

```bash
cd backend && python seed_global_documents.py
```

Examples already included (sample PDFs):
- `policy_update_wfh_2026.pdf` (Policy Update)
- `hierarchy_change_cloud_unit.pdf` (Hierarchy Change)
- `internal_broadcast_security_awareness.pdf` (Internal Broadcast)

Any user can then ask Nova *"show me the latest policy update"* or *"summarize the new hierarchy change"*.

---

## Project structure

```
backend/
  apps/
    authentication/      JWT login
    employees/           7 demo employees
    attendance/          Timesheet calendar + AI endpoint
    leave/               Leave application + approve/reject + AI endpoint
    ghd/                 Helpdesk tickets/RFCs + AI endpoint
    documents/           Per-user + org-wide documents + AI endpoint
    location_access/     ★ NEW - RIGHTS office-access agent
    uploads/             File uploads
    agents/
      registry/          AGENT_REGISTRY dispatcher
      crew_main.py       Supervisor router (LLM + keyword fallback)
      leave/             CrewAI sub-agent + service + memory
      timesheet/         "
      ghd/               "
      documents/         "  (includes split-pane chatbot answers)
      location_access/   ★ NEW
      shared/            agent_bus.py, validator_agent.py
  global_documents/      ★ Drop org-wide PDFs here
  seed_*.py              Setup scripts

frontend/
  src/
    api/                 axios client + endpoint wrappers
    components/
      layout/            TopNav, Footer
      nova/              Nova.jsx + 4 sub-forms + DocumentPresenter + Tour
    context/             AuthContext
    pages/
      login/             LoginPage + AuthMethodPage
      home/              HomePage + Slideshow
      menu/              Mega-menu
      timesheet/         Calendar + day editor
      globaless/         Global ESS tile dashboard
      leave/
        applyleave/      Apply Leave form
        requestlist/     My Request List
    routes/AppRoutes.jsx
    styles/global.css    Design tokens
```

---

## Notes on behaviour

- **Leave** is submitted with `status='pending'`. The leave balance is **NOT** decremented until a manager/HR calls `POST /api/leave/approve/<id>/`. Frontend My-Request-List shows the pending state.
- **Dynamic fields** — the forms are context-aware:
  - "Half-day" only when total days ≤ 1.
  - "Asset ID" in helpdesk only for hardware catalogue items.
  - "End date" in office access only for *temporary* type.
  - "Child's Name" in leave only for *adoption* type.
- **Documents UI** — when Nova presents a document, the modal expands horizontally to show the document on the left and a chatbot on the right. The chatbot can answer follow-up questions grounded on the document text *and* augment with general knowledge if asked.


## v2 corrections (this build)
- **GHD pages**: Helpdesk landing (`/helpdesk`), Ticket/RFC Registration (`/helpdesk/register`), View Ticket (`/helpdesk/viewticket`), View RFC (`/helpdesk/viewrfc`) — all wired to `/api/ghd/*`.
- **My Allocation & Utilization** page (`/allocation`) — reads `/api/employees/tasks`.
- **My Documents** page (`/documents`) — sidebar + doc grid matching screenshot 6; lists personal + org + global docs.
- **Timesheet**: past/future dates are now locked per backend `allowed_dates`; only today/yesterday (+Thu→Fri, last-week-of-month) are fillable. Submit wired to `/api/attendance/fill/`. Backend entry array normalized into the calendar.
- **Document chatbot** now answers via dedicated `/api/documents/followup/` (no mis-routing).
- **Validation failure** no longer shows a green tick — Nova respects backend per-stage status and routes failures to the error view with the reason.
- **Logo**: real `assets/logoulti.png` used across the app (was CSS text).
- **Mic** blinks red while actively listening.
- **Leave** submit links to My Request List, where it appears as *Pending*.
