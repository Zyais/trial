import { useEffect, useState } from "react";
import { FileText, ChevronDown } from "lucide-react";
import TopNav from "../../components/layout/TopNav";
import Footer from "../../components/layout/Footer";
import { documentApi } from "../../api/endpoints";
import { BASE_URL } from "../../api/client";
import "./Documents.css";

const GROUPS = [
  { group: "My Letters", items: [
    { key: "global",   label: "Compensation" },
    { key: "hr_policy", label: "Official Letters" },
  ]},
  { group: "Earning and Retirals", items: [
    { key: "salary",   label: "Payslips" },
    { key: "insurance",label: "Provident Fund" },
  ]},
  { group: "Taxation", items: [
    { key: "medical",  label: "Tax" },
    { key: "holiday_policy", label: "Tax Statement" },
  ]},
  { group: "Calculator", items: [
    { key: "salary",   label: "Tax Calculator" },
    { key: "insurance",label: "EPS" },
  ]},
];

const MONTHS = ["","Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];

export default function DocumentsPage() {
  const [active, setActive] = useState("salary");
  const [activeLabel, setActiveLabel] = useState("Payslips");
  const [docs, setDocs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [country] = useState("India");

  useEffect(() => {
    setLoading(true);
    documentApi.list(active)
      .then((d) => setDocs(d.documents || []))
      .catch(() => setDocs([]))
      .finally(() => setLoading(false));
  }, [active]);

  const title = (d) => d.title || (d.month ? `${MONTHS[d.month]} ${d.year}` : `${d.year || ""}`);

  return (
    <div className="dp-page">
      <TopNav />
      <div className="dp-subbar">
        <span className="dp-folder">📁</span><b>My Documents</b>
        <span className="dp-sub-link">Home</span><span className="dp-sub-link">My App</span>
      </div>
      <div className="dp-ribbon">
        <span>Recently Released</span><span>FAQs</span>
        <span className="dp-spacer" /><span>Quick Download</span>
      </div>

      <div className="dp-body">
        <aside className="dp-side">
          <div className="dp-side-head"><FileText size={15}/> Document List</div>
          {GROUPS.map((g) => (
            <div key={g.group} className="dp-group">
              <div className="dp-group-title">{g.group}</div>
              {g.items.map((it) => (
                <div key={it.label}
                  className={`dp-side-item ${activeLabel===it.label?"on":""}`}
                  onClick={() => { setActive(it.key); setActiveLabel(it.label); }}>
                  {it.label}
                </div>
              ))}
            </div>
          ))}
        </aside>

        <main className="dp-main">
          <div className="dp-main-head">
            <span className="dp-down-arrow"><ChevronDown size={16}/></span>
            <span className="dp-spacer" />
            <span>Country: <b>{country}</b></span>
            <span>Period: <b>2026-2027</b></span>
          </div>

          {loading && <div className="dp-loading">Loading documents...</div>}
          {!loading && docs.length === 0 && (
            <div className="dp-empty">No documents found in “{activeLabel}”. Seed the backend or ask Nova to fetch one.</div>
          )}
          <div className="dp-grid">
            {docs.map((d) => (
              <a key={d.id} className="dp-doc"
                 href={`${BASE_URL.replace(/\/api$/,"")}/api/documents/view/${d.id}/`}
                 target="_blank" rel="noreferrer">
                <div className="dp-doc-icon"><FileText size={40} color="#c41a1a"/></div>
                <div className="dp-doc-name">{title(d)}</div>
              </a>
            ))}
          </div>
        </main>
      </div>
      <Footer />
    </div>
  );
}
