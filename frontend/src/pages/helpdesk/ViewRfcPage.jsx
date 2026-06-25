import { useEffect, useState } from "react";
import { Download, Eye } from "lucide-react";
import TopNav from "../../components/layout/TopNav";
import Footer from "../../components/layout/Footer";
import { ghdApi2 } from "../../api/endpoints";
import "./Helpdesk.css";

function fmt(d){ if(!d) return "—"; try{ return new Date(d).toLocaleString("en-GB"); }catch{ return d; } }

export default function ViewRfcPage() {
  const [reqs, setReqs] = useState([]);
  useEffect(() => { ghdApi2.list().then((d)=>setReqs((d.requests||[]).filter(r=>r.request_type==="rfc"))).catch(()=>{}); }, []);

  return (
    <div className="ghd-page">
      <TopNav />
      <div className="ghd-links"><span>My Links ▾</span><span>My Worklist ▾</span></div>
      <div className="ghd-view">
        <div className="ghd-view-tabs"><span className="on">My Requests</span><span>My Drafts</span><span>Archived Requests</span>
          <button className="ghd-export"><Download size={14}/> Export</button></div>
        {reqs.length===0 && <div className="ghd-empty card" style={{padding:30}}>No RFCs yet. Raise one from Nova or Register RFC.</div>}
        {reqs.map((r)=>(
          <div key={r.id} className="ghd-rfc-card card">
            <div className="ghd-rfc-head">
              <span className={`ghd-status ${r.status}`}>{r.status}</span>
              <b>RFC No: {r.ticket_no||r.id?.slice(-8)}</b>
            </div>
            <div className="ghd-rfc-body">
              <div className="ghd-rfc-title">{r.catalogue_item}</div>
              <button className="ghd-rfc-view"><Eye size={14}/> View Details</button>
            </div>
            <div className="ghd-rfc-meta">
              <span>Logged: {fmt(r.created_on)}</span>
              <span>Catalogue: {r.catalogue}</span>
              <span>Description: {r.description?.slice(0,40)}</span>
            </div>
          </div>
        ))}
      </div>
      <Footer />
    </div>
  );
}
