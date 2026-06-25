

import { FormField } from "./FormField";

const FALLBACK_LOCATIONS = {
  India: ["TCS-Chennai-Sholinganallur", "TCS-Bangalore-Whitefield",
          "TCS-Hyderabad-Madhapur", "TCS-Pune-Hinjewadi",
          "TCS-Mumbai-Powai", "TCS-Delhi-Noida"],
  "United States": ["TCS-Edison NJ", "TCS-Cincinnati OH", "TCS-Plano TX"],
  "United Kingdom": ["TCS-London", "TCS-Edinburgh"],
  Singapore: ["TCS-Singapore Tower"],
};

export function LocationForm({ form, setForm, locations = {}, missing = [] }) {
  const onF = (f) => (e) => setForm({ ...form, [f]: e.target.value });
  const fieldClass = (f) => missing.includes(f) ? "nova-input-missing" : "";

  const catalogue = Object.keys(locations).length > 0 ? locations : FALLBACK_LOCATIONS;
  const countries = Object.keys(catalogue);
  const cityOptions = catalogue[form.country] || [];
  const isTemp = (form.access_type || "").toLowerCase() === "temporary";

  return (
    <div className="nova-form">
      <FormField label="Access Type" required>
        <select
          className={fieldClass("access_type")}
          value={form.access_type || ""}
          onChange={(e) => setForm({ ...form, access_type: e.target.value, end_date: "" })}
        >
          <option value="">Select...</option>
          <option value="permanent">Permanent (ongoing access)</option>
          <option value="temporary">Temporary (visit for a date range)</option>
        </select>
      </FormField>

      <FormField label="Country" required>
        <select
          className={fieldClass("country")}
          value={form.country || ""}
          onChange={(e) => setForm({ ...form, country: e.target.value, location: "" })}
        >
          <option value="">Select Country...</option>
          {countries.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
      </FormField>

      <FormField label="Location" required>
        <select
          className={fieldClass("location")}
          value={form.location || ""}
          onChange={onF("location")}
          disabled={!form.country}
        >
          <option value="">Select Location...</option>
          {cityOptions.map((l) => <option key={l} value={l}>{l}</option>)}
        </select>
      </FormField>

      <div style={{ display: "grid", gridTemplateColumns: isTemp ? "1fr 1fr" : "1fr", gap: 10 }}>
        <FormField label="Start Date" required>
          <input
            className={fieldClass("start_date")}
            type="date"
            value={form.start_date || ""}
            onChange={onF("start_date")}
          />
        </FormField>

        {/* end_date ONLY for temporary access - dynamic field handling */}
        {isTemp && (
          <FormField label="End Date" required>
            <input
              className={fieldClass("end_date")}
              type="date"
              value={form.end_date || ""}
              onChange={onF("end_date")}
            />
          </FormField>
        )}
      </div>

      <FormField label="Reason" required hint="e.g. team off-site, customer meeting, regular work from office">
        <textarea
          className={fieldClass("reason")}
          rows={2}
          value={form.reason || ""}
          onChange={onF("reason")}
        />
      </FormField>
    </div>
  );
}
