/* Shared constants for the Nova agent. */

export const NOVA_NAME = "Nova";

export const STAGES = ["Analysis", "Integration", "Verification", "Execution"];

export const STAGE_DESCRIPTIONS = {
  Analysis:     "Super-agent parses your prompt and routes it to the right sub-agent.",
  Integration:  "Sub-agent extracts fields, validates them, and writes to backend.",
  Verification: "Validator agent re-checks the saved record against business rules.",
  Execution:    "Final acknowledgement & navigation to the result page.",
};

export const AGENT_LABEL = {
  LEAVE_AGENT:     "Leave",
  TIMESHEET_AGENT: "Timesheet",
  GHD_AGENT:       "Helpdesk",
  DOCUMENTS_AGENT: "Documents",
  LOCATION_AGENT:  "Office Access",
};

export const RESULT_ROUTE = {
  LEAVE_AGENT:     "/global-ess/requestleave",
  TIMESHEET_AGENT: "/timesheet-entry",
  GHD_AGENT:       "/helpdesk",
  DOCUMENTS_AGENT: null,
  LOCATION_AGENT:  null,
};

export const FREQUENT_TASKS = [
  { key: "leave_sick_today",      label: "Sick leave today",          kind: "leave", prompt: "Apply sick leave today for fever" },
  { key: "leave_casual_tomorrow", label: "Casual leave tomorrow",     kind: "leave", prompt: "Apply casual leave tomorrow" },
  { key: "leave_flexi",           label: "Flexi holiday",             kind: "leave", prompt: "Apply flexi holiday for Diwali" },
  { key: "fill_8h_today",         label: "Log 8h timesheet today",    kind: "ts",    prompt: "Fill timesheet 8 hours today on assigned task" },
  { key: "fill_week_8h",          label: "Fill this week",            kind: "ts",    prompt: "Fill this week's timesheet at 8 hours per day on assigned task" },
  { key: "outlook_ticket",        label: "Outlook ticket",            kind: "ghd",   prompt: "Raise an Outlook email ticket - can't access mailbox" },
  { key: "laptop_ticket",         label: "Laptop ticket",             kind: "ghd",   prompt: "Raise a laptop hardware ticket - asset LAP12345" },
  { key: "show_salary_prev",      label: "Previous salary slip",      kind: "doc",   prompt: "Show my previous month salary slip" },
  { key: "show_insurance",        label: "Insurance details",         kind: "doc",   prompt: "Show my insurance details" },
  { key: "show_hr_policy",        label: "HR Policy",                 kind: "doc",   prompt: "Show me the HR Policy" },
  { key: "show_holidays",         label: "Holiday list",              kind: "doc",   prompt: "Show me the holiday policy" },
  { key: "show_announcement",     label: "Latest announcement",       kind: "doc",   prompt: "Show me the latest organization announcement" },
  { key: "office_access",         label: "Office access",             kind: "loc",   prompt: "Request office premise access" },
];

export function guessAgentFromPrompt(text) {
  const t = (text || "").toLowerCase();
  if (/(office access|premise access|rights access|location access|visit office|temporary access|permanent access)/.test(t)) return "LOCATION_AGENT";
  if (/(hr policy|hr policies|holiday policy|holiday list|leave policy)/.test(t)) return "DOCUMENTS_AGENT";
  if (/(salary slip|payslip|pay slip|salary|payroll|insurance|mediclaim|medical claim|medical record|medical bill|my documents|announcement|policy update|hierarchy)/.test(t)) return "DOCUMENTS_AGENT";
  if (/(timesheet|log hours|fill hours|attendance hours)/.test(t)) return "TIMESHEET_AGENT";
  if (/(ticket|ghd|helpdesk|rfc|change request|outlook|vpn|laptop|2office)/.test(t)) return "GHD_AGENT";
  if (/(leave|sick|casual|earned|adoption|lwp|flexi|festival)/.test(t)) return "LEAVE_AGENT";
  return "LEAVE_AGENT";
}

export const MONTH_NAMES = [
  "", "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
];
