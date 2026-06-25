

import { FormField } from "./FormField";

const PRETTY = {
  mail_box:               "Mail Box",
  preferred_time:         "Preferred Contact Time",
  issue_request_details:  "Issue / Request Details",
  asset_id:               "Asset ID",
  request_related_to:     "Request Related To",
  change_summary:         "Change Summary",
  business_justification: "Business Justification",
  rollback_plan:          "Rollback Plan",
};

export function GhdForm({
  form, setForm,
  catalogues = [], fieldOptions = {}, activeFields = [], missing = [],
}) {
  const onF = (f) => (e) => setForm({ ...form, [f]: e.target.value });
  const fieldClass = (f) => missing.includes(f) ? "nova-input-missing" : "";

  const cat = catalogues.find((c) => c.key === form.catalogue);
  const items = cat ? cat.items : [];
  const selectedItem = items.find((i) => i.key === form.catalogue_item);

  const itemFields =
    activeFields && activeFields.length > 0
      ? activeFields.filter((f) => !["catalogue", "catalogue_item", "description"].includes(f))
      : (selectedItem ? selectedItem.fields : []);

  return (
    <div className="nova-form">
      <FormField label="Request Type" required>
        <select
          value={form.request_type || "ticket"}
          onChange={onF("request_type")}
        >
          <option value="ticket">Ticket (Incident / Service Request)</option>
          <option value="rfc">RFC (Change Request)</option>
        </select>
      </FormField>

      <FormField label="Catalogue" required>
        <select
          className={fieldClass("catalogue")}
          value={form.catalogue || ""}
          onChange={(e) => setForm({ ...form, catalogue: e.target.value, catalogue_item: "" })}
        >
          <option value="">Select...</option>
          {catalogues.map((c) => <option key={c.key} value={c.key}>{c.name}</option>)}
        </select>
      </FormField>

      <FormField label="Service" required>
        <select
          className={fieldClass("catalogue_item")}
          value={form.catalogue_item || ""}
          onChange={onF("catalogue_item")}
          disabled={!form.catalogue}
        >
          <option value="">Select...</option>
          {items.map((i) => <option key={i.key} value={i.key}>{i.name}</option>)}
        </select>
      </FormField>

      <FormField label="Describe your issue" required>
        <textarea
          className={fieldClass("description")}
          rows={3}
          value={form.description || ""}
          onChange={onF("description")}
        />
      </FormField>

      {itemFields.map((f) => (
        <GhdDynamicField
          key={f}
          name={f}
          form={form}
          onChange={onF(f)}
          options={fieldOptions[f]}
          fieldClass={fieldClass(f)}
        />
      ))}
    </div>
  );
}

function GhdDynamicField({ name, form, onChange, options, fieldClass }) {
  const label = PRETTY[name] || name.replace(/_/g, " ");
  const value = form[name] || "";

  if (["change_summary", "business_justification", "rollback_plan", "issue_request_details"].includes(name)) {
    return (
      <FormField label={label} required>
        <textarea className={fieldClass} rows={2} value={value} onChange={onChange} />
      </FormField>
    );
  }

  if (options && options.length > 0) {
    return (
      <FormField label={label} required>
        <select className={fieldClass} value={value} onChange={onChange}>
          <option value="">Select...</option>
          {options.map((o) => <option key={o} value={o}>{o}</option>)}
        </select>
      </FormField>
    );
  }

  return (
    <FormField
      label={label}
      required
      hint={name === "asset_id" ? "Required only for hardware items. e.g. LAP12345" : undefined}
    >
      <input className={fieldClass} value={value} onChange={onChange} />
    </FormField>
  );
}
