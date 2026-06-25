
import { FormField } from "./FormField";

const LEAVE_TYPES = [
  { value: "casual",         label: "Casual Leave (CL)" },
  { value: "sick",           label: "Sick Leave (SL)" },
  { value: "earned",         label: "Earned Leave (EL)" },
  { value: "advance_earned", label: "Advance Earned Leave" },
  { value: "adoption",       label: "Adoption Leave" },
  { value: "lwp",            label: "Leave Without Pay (LWP)" },
  { value: "flexi",          label: "Flexi / Festival Holiday" },
];

function diffDays(start, end) {
  if (!start || !end) return 0;
  try {
    const s = new Date(start), e = new Date(end);
    return Math.max(0, Math.round((e - s) / 86400000) + 1);
  } catch { return 0; }
}

export function LeaveForm({ form, setForm, missing = [] }) {
  const onF = (f) => (e) =>
    setForm({ ...form, [f]: e.target.value });
  const fieldClass = (f) => missing.includes(f) ? "nova-input-missing" : "";

  const days = diffDays(form.start_date, form.end_date);
  
if (!form.day_type) {
  setForm(prev => ({ ...prev, day_type: "full" }));
}

  const showHalfDay = days <= 1;

  return (
    <div className="nova-form">
      <FormField label="Leave Type" required>
        <select
          className={fieldClass("leave_type")}
          value={form.leave_type || ""}
          onChange={onF("leave_type")}
        >
          <option value="">Select...</option>
          {LEAVE_TYPES.map((t) => (
            <option key={t.value} value={t.value}>{t.label}</option>
          ))}
        </select>
      </FormField>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
        <FormField label="Start Date" required>
          <input
            className={fieldClass("start_date")}
            type="date"
            value={form.start_date || ""}
            onChange={onF("start_date")}
          />
        </FormField>
        <FormField label="End Date" required>
          <input
            className={fieldClass("end_date")}
            type="date"
            value={form.end_date || ""}
            onChange={onF("end_date")}
          />
        </FormField>
      </div>

      {days > 0 && (
        <div style={{ fontSize: 12, color: "#475067", marginTop: -6 }}>
          Total days: <b>{days}</b>
        </div>
      )}

      {/* Half-day ONLY when single day - this is the dynamic field bug fix */}
      {showHalfDay && (
        <FormField label="Day Type" hint="Half-day only available for single-day leaves.">
          {/* <select value={form.half_day || "full"} onChange={onF("half_day")}> */}
           <select value={form.day_type || "full"} onChange={onF("day_type")}>

            <option value="full">Full Day</option>
            <option value="first_half">First Half</option>
            <option value="second_half">Second Half</option>
          </select>
        </FormField>
      )}

      {/* Adoption-specific field */}
      {form.leave_type === "adoption" && (
        <FormField label="Child's Name" required>
          <input
            className={fieldClass("leave_for")}
            value={form.leave_for || ""}
            onChange={onF("leave_for")}
            placeholder="Name of the child"
          />
        </FormField>
      )}

      <FormField label="Reason" required>
        <textarea
          className={fieldClass("reason")}
          rows={2}
          value={form.reason || ""}
          onChange={onF("reason")}
          placeholder="Briefly explain the reason..."
        />
      </FormField>

      <FormField label="Contact during leave" hint="Optional. Reachable phone number.">
        <input
          value={form.contact || ""}
          onChange={onF("contact")}
          placeholder="+91-XXXXX-XXXXX"
        />
      </FormField>
    </div>
  );
}
