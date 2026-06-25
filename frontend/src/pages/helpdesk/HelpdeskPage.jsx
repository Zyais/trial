import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Bell, Search, TrendingUp, Clock, User, LogOut } from "lucide-react";
import TopNav from "../../components/layout/TopNav";
import Footer from "../../components/layout/Footer";
import { ghdApi2 } from "../../api/endpoints";
import "./Helpdesk.css";

const INCIDENT = ["Digital Infrastructure Services","Ultimatix Services","Administration Services","HR Services","Ultimatix Support Functions","Payroll Services","Corporate Data Center Tickets","Contact Center Voice - Avaya"];
const CHANGE = ["DIS Security","Software","ADS and DFS","Network","Access Management","Ultimatix","Corporate Data Center","Asset"];

export default function HelpdeskPage() {
  const navigate = useNavigate();
  const [reqs, setReqs] = useState([]);
  useEffect(() => { ghdApi2.list().then((d) => setReqs(d.requests || [])).catch(() => {}); }, []);

  const tickets = reqs.filter((r) => r.request_type !== "rfc");
  const rfcs = reqs.filter((r) => r.request_type === "rfc");

  return (
    <div className="ghd-page">
      <TopNav />
      <div className="ghd-subbar">
        <span className="ghd-app-icon">🌐</span><b>Global Help Desk</b>
        <span className="ghd-spacer" />
        <div className="ghd-search"><Search size={14}/><input placeholder="Search RFC/Ticket No." /></div>
        <TrendingUp size={16}/><Clock size={16}/><User size={16}/><LogOut size={16}/>
      </div>
      <div className="ghd-links"><span>My Links ▾</span><span>My Worklist ▾</span></div>

      <div className="ghd-welcome">
        <div className="ghd-welcome-l"><h2>Welcome</h2>
          <div className="ghd-welcome-btns">
            <button onClick={() => navigate("/helpdesk/register")}>Register Ticket</button>
            <button onClick={() => navigate("/helpdesk/register")}>Register RFC</button>
            <button onClick={() => navigate("/helpdesk/viewticket")}>View Ticket</button>
            <button onClick={() => navigate("/helpdesk/viewrfc")}>View RFC</button>
          </div>
        </div>
        <div className="ghd-welcome-r"><span>Ask IVA</span><span>•</span><span>Self-Help Videos</span></div>
      </div>

      <div className="ghd-body">
        <div className="ghd-col-left">
          <div className="ghd-stat-card"><h4>● Ticket</h4>
            <div className="ghd-stats">
              <div onClick={() => navigate("/helpdesk/viewticket")}><b>{tickets.length}</b><span>My Queue</span></div>
              <div><b>0</b><span>Common Queue</span></div>
            </div>
          </div>
          <div className="ghd-stat-card"><h4>● RFC</h4>
            <div className="ghd-stats">
              <div onClick={() => navigate("/helpdesk/viewrfc")}><b>{rfcs.length}</b><span>My Worklist</span></div>
              <div><b>0</b><span>Team Worklist</span></div>
            </div>
          </div>
          <div className="ghd-notif">
            <h4><Bell size={14}/> Notifications</h4>
            <div className="ghd-notif-item"><span className="ghd-new">NEW</span> Maintenance for TCS Public Domain — scheduled window 09 May.</div>
            <div className="ghd-notif-item"><span className="ghd-new">NEW</span> Ux Apps update for iOS devices — reinstall from UxApps.</div>
            <div className="ghd-notif-item"><span className="ghd-new">NEW</span> Change in Password policy — effective 15 Sep.</div>
          </div>
        </div>
        <div className="ghd-col-right">
          <Catalog title="Incident Management" items={INCIDENT} onPick={() => navigate("/helpdesk/register")} />
          <Catalog title="Change Management" items={CHANGE} onPick={() => navigate("/helpdesk/register")} />
        </div>
      </div>
      <Footer />
    </div>
  );
}

function Catalog({ title, items, onPick }) {
  return (
    <div className="ghd-catalog">
      <h4>{title}</h4>
      <div className="ghd-catalog-grid">
        {items.map((i) => (
          <button key={i} className="ghd-cat-card" onClick={onPick}>
            <span className="ghd-cat-icon">⚙</span><span>{i}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
