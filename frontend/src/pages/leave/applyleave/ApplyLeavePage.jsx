import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  ChevronLeft, ChevronRight, ChevronsLeft, ChevronsRight,
  Phone, FolderOpen, Paperclip, Calendar as CalIcon, Home,
} from "lucide-react";
import TopNav from "../../../components/layout/TopNav";
import Footer from "../../../components/layout/Footer";
import { leaveApi } from "../../../api/endpoints";
import "./ApplyLeavePage.css";
import logoUlti from "../../../assets/logoulti.png";

const LEAVE_TYPES = [
  { value: "casual",         label: "Casual Leave" },
  { value: "sick",           label: "Sick Leave" },
  { value: "earned",         label: "Earned Leave" },
  { value: "advance_earned", label: "Advance Earned Leave" },
  { value: "adoption",       label: "Adoption Leave" },
  { value: "lwp",            label: "Leave Without Pay" },
  { value: "flexi",          label: "Flexi Holiday" },
];

const MONTHS = ["January","February","March","April","May","June",
                "July","August","September","October","November","December"];

function daysInMonth(y, m) { return new Date(y, m, 0).getDate(); }
function startWeekday(y, m) { return new Date(y, m - 1, 1).getDay(); }
function ymd(date) { return date.toISOString().slice(0, 10); }
function diffDays(a, b) {
  if (!a || !b) return 0;
  return Math.max(0, Math.round((new Date(b) - new Date(a)) / 86400000) + 1);
}

export default function ApplyLeavePage() {
  const navigate = useNavigate();
  const today = new Date();
  const [year, setYear] = useState(today.getFullYear());
  const [month, setMonth] = useState(today.getMonth() + 1);
  const [balance, setBalance] = useState({ casual:0, sick:0, earned:0, advance_earned:0, adoption:0, lwp:0, flexi:0 });

  const [form, setForm] = useState({
    contact: "",
    start_date: "",
    end_date: "",
    leave_type: "",
    reason: "",
    half_day: "full",
    leave_for: "",
    files: [],
  });
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);

  useEffect(() => {
    leaveApi.balance().then((d) => setBalance(d.balance || balance)).catch(() => {});
  }, []);

  const numDays = useMemo(() => diffDays(form.start_date, form.end_date), [form.start_date, form.end_date]);
  const showHalfDay = numDays <= 1;
  const isAdoption = form.leave_type === "adoption";

  const valid =
    form.start_date && form.end_date && form.leave_type && form.reason.trim() &&
    (!isAdoption || form.leave_for.trim());

  const prevMonth = () => {
    if (month === 1) { setYear(year-1); setMonth(12); } else setMonth(month-1);
  };
  const nextMonth = () => {
    if (month === 12) { setYear(year+1); setMonth(1); } else setMonth(month+1);
  };

  const buildMatrix = () => {
    const cells = [];
    const sw = startWeekday(year, month);
    for (let i = 0; i < sw; i++) cells.push(null);
    for (let d = 1; d <= daysInMonth(year, month); d++) {
      cells.push(new Date(year, month-1, d));
    }
    while (cells.length % 7) cells.push(null);
    return cells;
  };

  const onPickDate = (date) => {
    if (!date) return;
    const ds = ymd(date);
    if (!form.start_date || form.end_date) {
      setForm({ ...form, start_date: ds, end_date: "" });
    } else if (ds < form.start_date) {
      setForm({ ...form, start_date: ds, end_date: form.start_date });
    } else {
      setForm({ ...form, end_date: ds });
    }
  };

  const cellClass = (date) => {
    if (!date) return "al-cell empty";
    const ds = ymd(date);
    const dow = date.getDay();
    let cls = "al-cell";
    if (dow === 0 || dow === 6) cls += " weekend";
    if (form.start_date && ds === form.start_date) cls += " start";
    if (form.end_date && ds === form.end_date)     cls += " end";
    if (form.start_date && form.end_date && ds > form.start_date && ds < form.end_date) {
      cls += " between";
    }
    return cls;
  };

  const onSubmit = async () => {
    setSubmitting(true); setResult(null);
    try {
      const payload = {
        leave_type: form.leave_type,
        start_date: form.start_date,
        end_date:   form.end_date,
        reason:     form.reason,
        half_day:   showHalfDay ? form.half_day : "full",
        leave_for:  isAdoption ? form.leave_for : "",
        contact:    form.contact,
      };
      const res = await leaveApi.apply(payload);
      setResult({ ok: true, msg: res.message || "Leave submitted (pending approval).", showList: true });
    } catch (e) {
      setResult({ ok: false, msg: e?.response?.data?.error || "Could not submit" });
    } finally { setSubmitting(false); }
  };

  return (
    <div className="al-page">
      <TopNav />

      <div className="al-blue">
        <img className="al-logo-img" src={logoUlti} alt="Ultimatix" />
        <span className="al-globe">🌐</span>
        <span className="al-title">Apply Leave</span>
      </div>

      <div className="al-shell">
        <div className="al-breadcrumb">
          <Home size={14} /> <span>›</span> <a onClick={() => navigate("/global-ess")}>Leave</a>
          <span>›</span> <span>Apply Leave</span>
        </div>

        <h2 className="al-head">Apply Leave</h2>

        <div className="al-grid">
          {/* LEFT: balance + calendar */}
          <aside className="al-left">
            <div className="card al-balance">
              <div className="al-balance-head">
                <span>Available Leave Balance:</span>
                <a>Balance Details</a>
              </div>
              <div className="al-balance-row">
                <span><b>FL:</b> {balance.flexi || 0}</span>
                <span><b>SL:</b> {balance.sick || 0}</span>
                <span><b>CL:</b> {balance.casual || 0}</span>
                <span><b>EL:</b> {balance.earned || 0}</span>
              </div>
              <a className="al-yearly">📅 Yearly View</a>

              <div className="al-calendar">
                <div className="al-cal-nav">
                  <button onClick={() => setYear(year - 1)}><ChevronsLeft size={14}/></button>
                  <button onClick={prevMonth}><ChevronLeft size={14}/></button>
                  <span>{MONTHS[month - 1]}, {year}</span>
                  <button onClick={nextMonth}><ChevronRight size={14}/></button>
                  <button onClick={() => setYear(year + 1)}><ChevronsRight size={14}/></button>
                </div>
                <div className="al-cal-grid">
                  {["Su","Mo","Tu","We","Th","Fr","Sa"].map((d) => (
                    <div key={d} className="al-cal-hdr">{d}</div>
                  ))}
                  {buildMatrix().map((d, i) => (
                    <div key={i} className={cellClass(d)} onClick={() => onPickDate(d)}>
                      {d ? d.getDate() : ""}
                    </div>
                  ))}
                </div>
              </div>

              <div className="al-legend">
                <span><i className="lg lg-hol"/> Holiday</span>
                <span><i className="lg lg-wk"/> Weekend</span>
                <span><i className="lg lg-flex"/> Flexi Holiday</span>
                <span><i className="lg lg-plan"/> Planned Leave</span>
                <span><i className="lg lg-appr"/> Approved Leave</span>
                <span><i className="lg lg-pend"/> Pending Leave</span>
              </div>
            </div>

            <div className="card al-flexi-box">
              <div className="al-flexi-head">
                <span>Holidays/Flexis:</span> <a>📅 Plan Leave</a>
              </div>
              <div className="al-flexi-row">
                <span className="al-flexi-dot blue"/> Fri, 1 May - May Day
              </div>
              <div className="al-flexi-row">
                <span className="al-flexi-dot purple"/> Wed, 27 May - Id-ul-juha/Bakri-Eid
              </div>
            </div>
          </aside>

          {/* RIGHT: form */}
          <div className="al-right">
            <div className="card al-contact">
              <div className="al-contact-row">
                <Phone size={16} color="#c41a1a"/>
                <span>Contact Number<span className="req">*</span></span>
                <input value={form.contact} onChange={(e) => setForm({...form, contact: e.target.value})}/>
              </div>
              <label className="al-contact-note">
                <input type="checkbox" defaultChecked/>
                <em>The contact details displayed will be applicable for all leave applications</em>
              </label>
            </div>

            <div className="card al-leave-form">
              <div className="al-leave-row">
                <div>
                  <label>Start Date <span className="req">*</span></label>
                  <input type="date" value={form.start_date} onChange={(e) => setForm({...form, start_date: e.target.value})}/>
                </div>
                <div>
                  <label>End Date <span className="req">*</span></label>
                  <input type="date" value={form.end_date} onChange={(e) => setForm({...form, end_date: e.target.value})}/>
                </div>
                <div>
                  <label>Leave Type <span className="req">*</span></label>
                  <select value={form.leave_type} onChange={(e) => setForm({...form, leave_type: e.target.value})}>
                    <option value="">Select</option>
                    {LEAVE_TYPES.map((l) => <option key={l.value} value={l.value}>{l.label}</option>)}
                  </select>
                </div>
                <div>
                  <label>No. of Days</label>
                  <input value={numDays} readOnly/>
                </div>
                <div className="al-detail-col">
                  <label>Detailed Reason <span className="req">*</span></label>
                  <input value={form.reason} onChange={(e) => setForm({...form, reason: e.target.value})}/>
                </div>
              </div>

              {/* Half-day option ONLY when single day */}
              {showHalfDay && (
                <div className="al-half-day">
                  <label>Day Type:</label>
                  <select value={form.half_day} onChange={(e) => setForm({...form, half_day: e.target.value})}>
                    <option value="full">Full Day</option>
                    <option value="first_half">First Half</option>
                    <option value="second_half">Second Half</option>
                  </select>
                </div>
              )}

              {/* Adoption: child name */}
              {isAdoption && (
                <div className="al-half-day">
                  <label>Child's Name <span className="req">*</span>:</label>
                  <input value={form.leave_for} onChange={(e) => setForm({...form, leave_for: e.target.value})}/>
                </div>
              )}

              <div className="al-upload">
                <div className="al-upload-head">
                  <FolderOpen size={14} color="#c41a1a"/> Upload Documents
                </div>
                <div className="al-drop">Drop documents here</div>
                <div className="al-supported">
                  Supported file type: pdf, png, jpg, jpeg, docx, doc, xls, xlsx, ppt, pptx, txt, ods, tiff, bmp
                  <br/>File size limit: 5 MB
                  <Paperclip size={14} className="al-attach"/>
                </div>
              </div>

              <a className="al-add-another">+ ADD ANOTHER LEAVE</a>

              {result && (
                <div className={`al-result ${result.ok ? "ok" : "err"}`}>
                  {result.msg}
                  {result.showList && (
                    <a className="al-goto-list" onClick={() => navigate("/global-ess/requestleave")}>
                      &nbsp;View in My Request List →
                    </a>
                  )}
                </div>
              )}

              <p className="al-disclaimer">Submit button will be enabled only after all the mandatory fields are filled..</p>

              <div className="al-actions">
                <button className="btn primary" disabled={!valid || submitting} onClick={onSubmit}>
                  {submitting ? "Submitting..." : "Submit"}
                </button>
                <button className="btn">Save As Draft</button>
                <button className="btn" onClick={() => setForm({
                  contact:"", start_date:"", end_date:"", leave_type:"", reason:"",
                  half_day:"full", leave_for:"", files:[],
                })}>Reset All</button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <Footer />
    </div>
  );
}
