# Documents Agent — Integration Guide

This drop-in package adds a **Document Retrieval & Presentation Agent** to your
existing Ultimatix Automation app. It follows the *exact same code pattern* as
your existing `leave`, `timesheet`, and `ghd` agents — nothing in the existing
codebase is altered behaviourally.

---

## What you get

- A new sub-agent (`DOCUMENTS_AGENT`) that:
  - Reads salary slips, insurance, and medical PDFs from disk.
  - When user types e.g. **"show my previous month salary slip"** → directly
    presents that month's parsed salary slip inline in the chat.
  - When user types just **"show my salary slip"** → renders a clickable **year
    picker**, then on click a **month picker**, then the parsed document.
  - Can answer free-text follow-ups grounded in the parsed PDF
    (e.g. *"what was my net pay?"*, *"how much HRA?"*).
- A new Django app `apps/documents/` with REST endpoints + Mongo model.
- A seeder that generates 18 sample salary slips + 1 insurance + 1 medical
  record for `EMP1001` and indexes them in Mongo.

---

## Files in this package

```
backend/
├── apps/documents/
│   ├── __init__.py        (new)
│   ├── apps.py            (new)
│   ├── models.py          (new)
│   ├── urls.py            (new)
│   └── views.py           (new)
├── apps/agents/documents/
│   ├── __init__.py        (new)
│   ├── documents_agent.py (new)
│   ├── documents_service.py (new)
│   ├── memory.py          (new)
│   └── tools.py           (new)
├── apps/agents/registry/agent_registry.py  (replace)
├── apps/agents/crew_main.py                (replace)
├── core/settings.py                        (replace - 2 small additions)
├── core/urls.py                            (replace - 1 line added)
├── requirements.txt                        (replace - 2 packages added)
└── seed_documents.py                       (new)

frontend_patches/
├── orch.jsx              (replace src/orch.jsx)
└── orch.css.append       (append to bottom of src/orch.css)
```

---

## 1. Backend integration

From your `ultimatix_automation_backend/` folder:

```bash
# Copy the new app folders into place (no overwrites of old files except the
# four small replacements explicitly listed above).
cp -r path/to/this_package/backend/apps/documents apps/
cp -r path/to/this_package/backend/apps/agents/documents apps/agents/

# Replace the four updated files
cp path/to/this_package/backend/apps/agents/registry/agent_registry.py apps/agents/registry/
cp path/to/this_package/backend/apps/agents/crew_main.py                apps/agents/
cp path/to/this_package/backend/core/settings.py                        core/
cp path/to/this_package/backend/core/urls.py                            core/
cp path/to/this_package/backend/requirements.txt                        .
cp path/to/this_package/backend/seed_documents.py                       .
```

Then install the two new packages and seed the documents:

```bash
pip install -r requirements.txt
python seed_documents.py
```

You should now have:
- 18 salary-slip PDFs in `sample_pdfs/EMP1001/salary/`
- 1 insurance PDF in `sample_pdfs/EMP1001/insurance/`
- 1 medical PDF in `sample_pdfs/EMP1001/medical/`
- 20 indexed rows in the Mongo collection `employee_documents`

Start the server normally:

```bash
python manage.py runserver
```

---

## 2. Frontend integration

From your `ultimatix_automation_frontend/` folder:

```bash
# Replace the orchestrator chat widget (UI shape unchanged, just new step
# states added that fit into the existing modal)
cp path/to/this_package/frontend_patches/orch.jsx src/orch.jsx

# Append the new CSS rules to the bottom of orch.css
cat path/to/this_package/frontend_patches/orch.css.append >> src/orch.css
```

No other frontend file is touched. No new dependencies.

Then:

```bash
npm run dev
```

---

## 3. How it routes

The existing supervisor / keyword routing is extended:
- **Keyword fast-path** picks `DOCUMENTS_AGENT` for phrases like
  `salary slip`, `payslip`, `insurance`, `medical claim`, `show my…`.
- **LLM fallback** also knows about `DOCUMENTS_AGENT`.
- The frontend `guessAgentFromPrompt()` mirrors the same rules so the
  very first request hits the correct backend endpoint.

---

## 4. Try it

Open the chat (sparkles icon, bottom-right) and try any of these:

| Prompt                                        | What happens |
|-----------------------------------------------|--------------|
| `show my previous month salary slip`          | Directly presents the previous month's payslip |
| `show my salary slip`                         | Year picker → month picker → presented payslip |
| `show my salary slip for March 2024`          | Directly presents that month |
| `show my insurance details`                   | Directly presents the current year's policy |
| `show my medical claim info`                  | Directly presents last year's medical record |
| `what was my net pay?` (after presenting)     | Answers from parsed data |
| `show my salary slip for next year`           | Returns *"No salary document found for the requested period."* |

The presented document appears **inline in the chat**, not as a PDF download —
exactly as you specified.

Also added to "Recent Automations" pills:
- *Previous month's salary slip*
- *Browse salary slips*
- *Insurance details*

---

## 5. New endpoints

```
GET  /api/documents/list/?doc_type=salary
GET  /api/documents/years/?doc_type=salary
GET  /api/documents/months/?doc_type=salary&year=2024
GET  /api/documents/view/<doc_id>/
POST /api/documents/ai-chat/    { "message": "..." }
```

All require `Authorization: Bearer <jwt>`.

---

## 6. Adding your own PDFs later

Two options:

**Option A — drop into the seeder folder + reindex:**
Place a PDF at `sample_pdfs/<emp_id>/<doc_type>/whatever.pdf` and run a small
script that calls `apps.agents.documents.tools.parse_pdf()` and saves an
`EmployeeDocument` row (mirror the `_index_pdf` helper inside
`seed_documents.py`).

**Option B — extend the existing pattern:**
Add a `POST /api/documents/upload/` endpoint in `apps/documents/views.py` that
accepts a file + metadata, writes it to `DOCUMENTS_DIR`, parses it via
`parse_pdf`, and saves an `EmployeeDocument`. The agent will pick it up on
the next query — no code changes needed.

---

## 7. Notes

- PDFs are parsed with `pdfplumber` (added to `requirements.txt`).
- Sample PDFs are generated with `reportlab` (also added to `requirements.txt`).
- The parsed `key: value` extraction is intentionally simple
  (`apps/agents/documents/tools.py::_heuristic_key_values`). It works perfectly
  for the seeded sample PDFs. For production PDFs with complex layouts, you
  can swap that one function for a more robust parser without touching anything
  else.
- The session memory (`apps/agents/documents/memory.py`) keeps the last
  doc_type/year/month per user so follow-up questions like *"what about
  March?"* resolve naturally against the previously-discussed document type.
