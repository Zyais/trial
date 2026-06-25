import { useEffect, useState } from "react";
import { Download, Search } from "lucide-react";
import TopNav from "../../components/layout/TopNav";
import Footer from "../../components/layout/Footer";
import { ghdApi2 } from "../../api/endpoints";
import "./Helpdesk.css";

function fmt(d){ if(!d) return "—"; try{ return new Date(d).toLocaleString("en-GB"); }catch{ return d; } }

export default function ViewTicketPage() {
  const [reqs, setReqs] = useState([]);
  const [q, setQ] = useState("");
  useEffect(() => { ghdApi2.list().then((d) => setReqs((d.requests||[]).filter(r=>r.request_type!=="rfc"))).catch(()=>{}); }, []);
  const rows = reqs.filter((r) => !q || (r.ticket_no||"").toLowerCase().includes(q.toLowerCase()) || (r.catalogue_item||"").toLowerCase().includes(q.toLowerCase()));

  return (
    <div className="ghd-page">
      <TopNav />
      <div className="ghd-links"><span>My Links ▾</span><span>My Worklist ▾</span></div>
      <div className="ghd-view">
        <h2 className="ghd-view-title">View Ticket</h2>
        <div className="ghd-view-tabs"><span className="on">Active Tickets</span><span>Archive Tickets</span>
          <button className="ghd-export"><Download size={14}/> Export</button></div>
        <div className="ghd-search ghd-search-wide"><Search size={14}/><input placeholder="Type here for searching..." value={q} onChange={(e)=>setQ(e.target.value)}/></div>
        <table className="ghd-table">
          <thead><tr><th>Ticket Number</th><th>Status</th><th>Catalogue</th><th>Service</th><th>Logged Date</th><th>Request Type</th></tr></thead>
          <tbody>
            {rows.length===0 && <tr><td colSpan={6} className="ghd-empty">No tickets yet. Raise one from Nova or Register Ticket.</td></tr>}
            {rows.map((r)=>(
              <tr key={r.id}>
                <td>{r.ticket_no||r.id?.slice(-8)}</td>
                <td><span className={`ghd-status ${r.status}`}>{r.status}</span></td>
                <td>{r.catalogue}</td><td>{r.catalogue_item}</td>
                <td>{fmt(r.created_on)}</td><td>Ticket</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Footer />
    </div>
  );
}
