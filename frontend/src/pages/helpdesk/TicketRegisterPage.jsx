import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import TopNav from "../../components/layout/TopNav";
import Footer from "../../components/layout/Footer";
import { ghdApi2 } from "../../api/endpoints";
import { useAuth } from "../../context/AuthContext";
import "./Helpdesk.css";

const PRETTY = { mail_box:"Mail Box", preferred_time:"Preferred Time", issue_request_details:"Issue / Request Details", asset_id:"Asset ID", request_related_to:"Request Related To", change_summary:"Change Summary", business_justification:"Business Justification", rollback_plan:"Rollback Plan" };

export default function TicketRegisterPage() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [cats, setCats] = useState([]);
  const [form, setForm] = useState({ request_type:"ticket", catalogue:"", catalogue_item:"", description:"", branch:"", location:"" });
  const [msg, setMsg] = useState(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => { ghdApi2.catalogues().then((d) => setCats(d.catalogues || [])).catch(() => {}); }, []);

  const cat = cats.find((c) => c.key === form.catalogue);
  const items = cat ? cat.items : [];
  const item = items.find((i) => i.key === form.catalogue_item);
  const dynFields = item ? item.fields.filter((f) => !["catalogue","catalogue_item","description"].includes(f)) : [];

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async () => {
    if (!form.catalogue || !form.catalogue_item || !form.description.trim()) {
      setMsg({ ok:false, t:"Select catalogue, service and describe the issue." }); return;
    }
    setBusy(true); setMsg(null);
    const extra = {}; dynFields.forEach((f) => { if (form[f]) extra[f] = form[f]; });
    try {
      const r = await ghdApi2.register({ ...form, extra_fields: extra });
      setMsg({ ok:true, t:`Registered: ${r.request?.ticket_no || "submitted"}` });
    } catch (e) { setMsg({ ok:false, t:e?.response?.data?.error || "Failed" }); }
    finally { setBusy(false); }
  };

  return (
    <div className="ghd-page">
      <TopNav />
      <div className="ghd-links"><span>My Links ▾</span><span>My Worklist ▾</span></div>
      <div className="ghd-reg">
        <h2 className="ghd-reg-title">{form.request_type === "rfc" ? "RFC Registration" : "Ticket Registration"}</h2>
        <div className="ghd-reg-grid">
          <div className="ghd-reg-main card">
            <label className="ghd-lbl">Request Type</label>
            <select value={form.request_type} onChange={set("request_type")}>
              <option value="ticket">Ticket</option><option value="rfc">RFC (Change Request)</option>
            </select>

            <label className="ghd-lbl">Select Catalog</label>
            <div className="ghd-cat-pick">
              {cats.map((c) => (
                <button key={c.key} className={`ghd-cat-chip ${form.catalogue===c.key?"on":""}`}
                  onClick={() => setForm({ ...form, catalogue:c.key, catalogue_item:"" })}>{c.name}</button>
              ))}
            </div>

            {items.length > 0 && (<>
              <label className="ghd-lbl">Service</label>
              <select value={form.catalogue_item} onChange={set("catalogue_item")}>
                <option value="">Select...</option>
                {items.map((i) => <option key={i.key} value={i.key}>{i.name}</option>)}
              </select>
            </>)}

            <label className="ghd-lbl">Describe your issue *</label>
            <textarea rows={3} value={form.description} onChange={set("description")} />

            {dynFields.map((f) => (
              <div key={f}>
                <label className="ghd-lbl">{PRETTY[f] || f}{f==="asset_id" ? " (hardware only)" : ""}</label>
                <input value={form[f] || ""} onChange={set(f)} />
              </div>
            ))}

            {msg && <div className={`ghd-msg ${msg.ok?"ok":"err"}`}>{msg.t}</div>}
            <div className="ghd-reg-actions">
              <button className="btn primary" disabled={busy} onClick={submit}>{busy?"Submitting...":"Submit"}</button>
              <button className="btn" onClick={() => navigate("/helpdesk")}>Cancel</button>
            </div>
          </div>

          <div className="ghd-reg-side card">
            <div className="ghd-reg-user">{user?.name || "Employee"}</div>
            <div className="ghd-reg-meta">✉ {user?.email}</div>
            <div className="ghd-reg-meta">💼 {user?.empId}</div>
            <label className="ghd-lbl">Branch *</label>
            <input value={form.branch} onChange={set("branch")} placeholder="e.g. TCS-Chennai" />
            <label className="ghd-lbl">Location *</label>
            <input value={form.location} onChange={set("location")} placeholder="e.g. Sholinganallur" />
          </div>
        </div>
      </div>
      <Footer />
    </div>
  );
}
