/* TimesheetForm - hours, task type, scope (single day or full week). */

import { FormField } from "./FormField";

export function TimesheetForm({ form, setForm, allowedDates = [], missing = [] }) {
  const onF = (f) => (e) => setForm({ ...form, [f]: e.target.value });
  const fieldClass = (f) => missing.includes(f) ? "nova-input-missing" : "";

  const dates = allowedDates.length > 0
    ? allowedDates
    : [new Date().toISOString().slice(0, 10)];

  return (
    <div className="nova-form">
      <FormField label="Date" required>
        <select
          className={fieldClass("target_date")}
          value={form.target_date || ""}
          onChange={onF("target_date")}
        >
          <option value="">Select...</option>
          {dates.map((d) => <option key={d} value={d}>{d}</option>)}
        </select>
      </FormField>

      <FormField label="Hours" required hint="Maximum 12 per day; half-day deducts 4h.">
        <input
          className={fieldClass("hours")}
          type="number"
          min="0.5"
          max="12"
          step="0.5"
          value={form.hours || ""}
          onChange={onF("hours")}
        />
      </FormField>

      <FormField label="Task Type" required>
        <select
          className={fieldClass("task_intent")}
          value={form.task_intent || ""}
          onChange={onF("task_intent")}
        >
          <option value="">Select...</option>
          <option value="assigned">Assigned</option>
          <option value="unassigned">Unassigned</option>
        </select>
      </FormField>

      <FormField label="Scope" hint="Apply to this date only, or fill the whole working week.">
        <select value={form.scope || "today"} onChange={onF("scope")}>
          <option value="today">Just this date</option>
          <option value="week">Fill all allowed days this week</option>
        </select>
      </FormField>

      <FormField label="Notes (optional)">
        <input value={form.notes || ""} onChange={onF("notes")} />
      </FormField>
    </div>
  );
}
