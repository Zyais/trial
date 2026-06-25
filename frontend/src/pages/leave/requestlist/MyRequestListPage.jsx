import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Filter, ArrowDownUp, Ban, Copy, Trash2, Archive, AlertTriangle, Home } from "lucide-react";
import TopNav from "../../../components/layout/TopNav";
import Footer from "../../../components/layout/Footer";
import { leaveApi } from "../../../api/endpoints";
import "./MyRequestListPage.css";
import logoUlti from "../../../assets/logoulti.png";

const LABEL = {
  casual:"Casual Leave", sick:"Sick Leave", earned:"Earned Leave",
  advance_earned:"Advance Earned", adoption:"Adoption Leave",
  lwp:"LWP", flexi:"Flexi Holiday", timesheet:"Timesheet Leave",
};

function fmt(d) { if (!d) return "—"; try { return new Date(d).toLocaleDateString("en-GB"); } catch { return d; } }

export default function MyRequestListPage() {
  const navigate = useNavigate();
  const [tab, setTab] = useState("recent");
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setLoading(true);
    leaveApi.list()
      .then((d) => setItems(d.leaves || []))
      .catch(() => setItems([]))
      .finally(() => setLoading(false));
  }, []);

  const statusClass = (s) => {
    if (s === "pending")   return "rs-status pending";
    if (s === "approved")  return "rs-status approved";
    if (s === "rejected" || s === "cancelled") return "rs-status rejected";
    return "rs-status";
  };
  const statusLabel = (s) =>
    s === "approved" ? "Approved" :
    s === "pending"  ? "Pending"  :
    s === "rejected" ? "Rejected" :
    s === "cancelled" ? "Cancelled" : s;

  return (
    <div className="rs-page">
      <TopNav />
      <div className="rs-blue">
        <img className="rs-logo-img" src={logoUlti} alt="Ultimatix" />
        <span className="rs-globe">🌐</span>
        <span className="rs-title">Apply Leave</span>
      </div>

      <div className="rs-shell">
        <div className="rs-breadcrumb">
          <Home size={14}/> <span>›</span>
          <a onClick={() => navigate("/global-ess")}>My Request Lists</a>
          <span>›</span> <span>Leave</span>
        </div>

        <h2 className="rs-head">My Request List</h2>

        <div className="rs-tabs">
          <button className={`rs-tab ${tab === "recent" ? "active" : ""}`} onClick={() => setTab("recent")}>RECENT REQUESTS</button>
          <button className={`rs-tab ${tab === "archived" ? "active" : ""}`} onClick={() => setTab("archived")}>ARCHIVED</button>
          <button className={`rs-tab ${tab === "system" ? "active" : ""}`} onClick={() => setTab("system")}>SYSTEM ARCHIVED</button>
          <span className="rs-flag"><AlertTriangle size={14} color="#e2a503"/> Active Timesheet Flag</span>
        </div>

        <div className="rs-actions">
          <button className="rs-action"><Filter size={14}/> FILTER</button>
          <button className="rs-action"><ArrowDownUp size={14}/> SORT</button>
          <span className="rs-spacer"/>
          <button className="rs-action"><Ban size={14}/> CANCEL</button>
          <button className="rs-action"><Copy size={14}/> COPY TO NEW</button>
          <button className="rs-action"><Trash2 size={14}/> DELETE DRAFT</button>
          <button className="rs-action"><Archive size={14}/> ARCHIVE</button>
        </div>

        <div className="rs-info">You have an active timesheet leave for the current month. Cancel/apply for</div>

        <table className="rs-table">
          <thead>
            <tr>
              <th><input type="checkbox"/></th>
              <th>Request Type</th><th>Request</th><th>Type</th>
              <th>Start Date</th><th>End Date</th><th>No of Days</th>
              <th>Status</th><th>Submit Date</th>
            </tr>
          </thead>
          <tbody>
            {loading && <tr><td colSpan={9} className="rs-loading">Loading...</td></tr>}
            {!loading && items.length === 0 && (
              <tr><td colSpan={9} className="rs-empty">No leave requests yet. Apply one from Nova or Apply Leave page.</td></tr>
            )}
            {items.map((l) => (
              <tr key={l.id}>
                <td><input type="checkbox"/></td>
                <td>{l.status === "cancelled" ? "Cancelled" : "New"}</td>
                <td>{l.id?.slice(-6)}</td>
                <td>{LABEL[l.leave_type] || l.leave_type}</td>
                <td>{fmt(l.start_date)}</td>
                <td>{fmt(l.end_date)}</td>
                <td>{l.num_days}</td>
                <td><span className={statusClass(l.status)}>{statusLabel(l.status)}</span></td>
                <td>{fmt(l.applied_on)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Footer />
    </div>
  );
}
