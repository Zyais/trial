/* Common field wrapper used by all sub-agent forms */

export function FormField({ label, required, hint, children }) {
  return (
    <div className="nova-form-row">
      <label>
        {label}{required && <span className="req"> *</span>}
      </label>
      {children}
      {hint && <div className="hint">{hint}</div>}
    </div>
  );
}
