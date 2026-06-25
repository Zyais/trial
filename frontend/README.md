# Ultimatix Automation – Frontend

React 19 + Vite + react-router-dom + axios + lucide-react.

## What's in here

The original Ultimatix clone (Home, Login, Timesheet, Leave, HelpDesk,
GlobalESS pages, etc.) **plus** a redesigned global Orchestrator chat UI:

* `src/orch.jsx` – the chat widget
* `src/orch.css` – styling
* `src/route/Route.jsx` – mounts the Orchestrator globally on every page
  except `/`, `/login`, `/authcode`.

## Orchestrator features

* **Floating bot icon** at bottom-right of every authenticated page.
* **Single-task focus.** Only the currently active task is shown; previous
  prompts appear as a faded breadcrumb under the input.
* **Background of the chat = the page below, blurred.** Achieved via
  `backdrop-filter: blur(8px)` over a `rgba(245,247,250,0.55)` veil.
* **Recent Automations** (frequent-task pills) – one click runs the prompt.
* **Voice input** via the browser's `SpeechRecognition` API (Chrome/Edge).
* **Voice output** via `speechSynthesis` – toggled by the speaker icon.
* **4-stage progress bar**: Analysis → Integration → Verification → Execution
  with per-stage status pills.
* **Cross-questioning forms** for each agent (leave / timesheet / ghd)
  prefilled with whatever the supervisor agent already extracted from the
  prompt.
* **Result navigation**: "View result" button jumps to the relevant page
  (leave list / timesheet / helpdesk).

## Setup

```bash
cd frontend
npm install
npm run dev
```

The dev server runs on `http://localhost:5173` (Vite default).
The frontend talks to the backend at `http://127.0.0.1:8000/api` — change in
`src/constant/constant.js` if your backend lives elsewhere.

## Login

Demo employee created by `seed_data.py`:
* emp_id: `EMP1001`
* password: `password123`

## Trigger examples

Type or speak any of these in the Orchestrator:

* `"Apply sick leave today for fever"` → leave form, sick category prefilled
* `"Apply casual leave from 2026-05-20 to 2026-05-22"`
* `"Fill timesheet 8 hours today on assigned task"` → straight to processing
* `"Fill this week's timesheet at 8 hours per day"` → scope=week
* `"Raise Outlook ticket: I can't access my mailbox"` → GHD form, Internal IT → Email Services prefilled
* `"Raise an RFC for a server change"` → GHD form, request_type=rfc

## Notes

* `lucide-react` was bumped from `^1.8.0` (2021) to `^0.456.0` because the
  new icons (`Sparkles`, `CheckCircle2`, `AlertCircle`, etc.) didn't exist
  in the old version.
* The old `orch.jsx` was rewritten end-to-end; the leave-only popup is gone.
