

import { FileText, Download } from "lucide-react";
import { BASE_URL } from "../../api/client";

const MONTHS = ["","January","February","March","April","May","June",
                "July","August","September","October","November","December"];

const DOC_TYPE_LABEL = {
  salary:         "Salary Slip",
  insurance:      "Insurance Policy",
  medical:        "Medical Record",
  hr_policy:      "HR Policy",
  holiday_policy: "Holiday Policy",
  global:         "Organization Document",
  other:          "Document",
};

function formatValue(v) {
  if (v === null || v === undefined || v === "") return "—";
  if (typeof v === "number") return v.toLocaleString();
  return String(v);
}

function pickHighlightFields(doc) {
  const out = [];
  const p = doc.parsed_data || {};

  if (doc.doc_type === "salary") {
    if (p.net_pay)        out.push(["Net Pay",       `₹ ${formatValue(p.net_pay)}`]);
    if (p.gross_earnings) out.push(["Gross Earnings",`₹ ${formatValue(p.gross_earnings)}`]);
    if (p.basic)          out.push(["Basic",         `₹ ${formatValue(p.basic)}`]);
    if (p.hra)            out.push(["HRA",           `₹ ${formatValue(p.hra)}`]);
    if (p.special_allowance) out.push(["Special Allowance", `₹ ${formatValue(p.special_allowance)}`]);
    if (p.tax_deduction)  out.push(["Tax",           `₹ ${formatValue(p.tax_deduction)}`]);
    if (p.pf_deduction)   out.push(["PF",            `₹ ${formatValue(p.pf_deduction)}`]);
    if (p.employee_name)  out.push(["Employee",      p.employee_name]);
  } else if (doc.doc_type === "insurance") {
    if (p.policy_no)      out.push(["Policy No",     p.policy_no]);
    if (p.sum_insured)    out.push(["Sum Insured",   `₹ ${formatValue(p.sum_insured)}`]);
    if (p.premium)        out.push(["Premium",       `₹ ${formatValue(p.premium)}`]);
    if (p.coverage_start) out.push(["Coverage Start",p.coverage_start]);
    if (p.coverage_end)   out.push(["Coverage End",  p.coverage_end]);
    if (p.insurer)        out.push(["Insurer",       p.insurer]);
  } else if (doc.doc_type === "medical") {
    if (p.hospital)        out.push(["Hospital",     p.hospital]);
    if (p.claim_amount)    out.push(["Claim Amount", `₹ ${formatValue(p.claim_amount)}`]);
    if (p.approved_amount) out.push(["Approved",     `₹ ${formatValue(p.approved_amount)}`]);
    if (p.treatment_date)  out.push(["Treatment Date", p.treatment_date]);
  } else if (doc.doc_type === "global") {
    if (doc.title)         out.push(["Title", doc.title]);
    if (doc.year)          out.push(["Year",  doc.year]);
  } else {
    if (doc.title) out.push(["Title", doc.title]);
    if (doc.year)  out.push(["Year",  doc.year]);
  }
  return out;
}

export function DocumentPresenter({ doc }) {
  if (!doc) {
    return <div className="doc-presenter-empty">No document selected.</div>;
  }

  const typeLabel = DOC_TYPE_LABEL[doc.doc_type] || "Document";
  const monthLabel = doc.month ? MONTHS[doc.month] : "";
  const subTitle = [monthLabel, doc.year].filter(Boolean).join(" ");
  const highlights = pickHighlightFields(doc);
  const downloadUrl = doc.download_url
    ? (doc.download_url.startsWith("http") ? doc.download_url : `${BASE_URL.replace(/\/api$/, "")}${doc.download_url}`)
    : null;

  return (
    <div className="doc-presenter">
      <div className="doc-presenter-head">
        <div className="doc-presenter-icon"><FileText size={18} /></div>
        <div style={{ flex: 1 }}>
          <div className="doc-presenter-title">
            {doc.title || `${typeLabel}${subTitle ? " - " + subTitle : ""}`}
          </div>
          <div className="doc-presenter-sub">{typeLabel}{subTitle ? " · " + subTitle : ""}</div>
        </div>
      </div>

      {highlights.length > 0 && (
        <div className="doc-presenter-fields">
          {highlights.map(([label, val]) => (
            <div key={label}>
              <div className="doc-field-label">{label}</div>
              <div className="doc-field-value">{val}</div>
            </div>
          ))}
        </div>
      )}

      {downloadUrl && (
        <a className="doc-presenter-download" href={downloadUrl} target="_blank" rel="noreferrer">
          <Download size={14} /> Download PDF
        </a>
      )}

      <div style={{
        fontSize: 11, color: "#7d869a", padding: "8px 4px",
        borderTop: "1px dashed #e1e5ee", marginTop: "auto",
      }}>
        💬 Use the chat on the right to ask anything about this document.
      </div>
    </div>
  );
}
