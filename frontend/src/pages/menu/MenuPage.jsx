import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Search, Compass, X, AlertCircle } from "lucide-react";
import TopNav from "../../components/layout/TopNav";
import "./MenuPage.css";

const MENU_SERVICES = [
  { key: "requests", label: "Requests" },
  { key: "details",  label: "Details" },
  { key: "earnings", label: "Earnings" },
  { key: "help",     label: "Help, Concerns & Feedback" },
  { key: "learning", label: "Learning & Collaboration" },
];

const APPLICATIONS = [
  { key: "delivery",  label: "Delivery & Intellectual Property" },
  { key: "employee",  label: "Employee Services" },
  { key: "executive", label: "Executive Services, Governance & Reporting" },
  { key: "finance",   label: "Finance & Infrastructure" },
];

const TRENDING_ITEMS = [
  { label: "Global ESS",                    to: "/global-ess" },
  { label: "Timesheet Entry",               to: "/timesheet-entry" },
  { label: "iEvolve Learner",               to: "#" },
  { label: "My Documents",                  to: "#" },
  { label: "SPEED",                         to: "#" },
  { label: "TCS Global Helpdesk",           to: "#" },
  { label: "2Office",                       to: "#" },
  { label: "My Allocation & Utilization",   to: "#" },
  { label: "TCS India Health Insurance",    to: "#" },
  { label: "Project Resource Management",   to: "#" },
];

/* Employee Services sub-menu (shown when Employee Services chosen) */
const EMPLOYEE_SERVICES = {
  Benefits: ["Holiday Homes"],
  Concerns: ["Employee Concern", "TCS Occupational Health & Safety"],
  "Employee Self Services": [
    "Digital Profile 2.0", "Email selection on behalf", "Exciting Opportunities",
    "Form I-9", "Global ESS", "My Access & Privileges",
    "My Allocation & Utilization", "My Documents", "Personal Records",
    "Select Email", "Smart Identity Card", "Timesheet Entry",
  ],
  Feedback: ["Accommodation & Transport", "Ambient Comfort Feedback", "VOICE"],
  Health: ["TCS India Health Insurance", "TCS USA Health Benefits"],
  "Help & Support": ["TCS Global Helpdesk"],
  Policies: ["HR Policy Hub"],
  "Requisitions and Approvals": ["iAct"],
};

const ROUTE_MAP = {
  "Global ESS":              "/global-ess",
  "Timesheet Entry":         "/timesheet-entry",
  "My Documents":            "/documents",
  "My Allocation & Utilization": "/allocation",
  "TCS Global Helpdesk":     "/helpdesk",
  "2Office":                 "/2office",
  "HR Policy Hub":           "/documents",
};

export default function MenuPage() {
  const navigate = useNavigate();
  const [activeApp, setActiveApp] = useState(null);
  const [search, setSearch] = useState("");

  const goItem = (label) => {
    const route = ROUTE_MAP[label];
    if (route) navigate(route);
  };

  return (
    <div className="menu-page">
      <TopNav />

      <div className="menu-shell">
        {/* ---------- SIDE PANEL ---------- */}
        <aside className="menu-side">
          <button className="menu-tour-btn">
            <Compass size={14} color="#1f6feb" /> Menu Tour
          </button>

          <div className="menu-search">
            <Search size={14} color="#7d869a" />
            <input
              placeholder="Search Application"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <div className="menu-side-section">
            <div className="menu-side-head">
              My Services <a className="view-all">View All</a>
            </div>
            {MENU_SERVICES.map((s) => (
              <div key={s.key} className="menu-side-item">{s.label}</div>
            ))}
          </div>

          <div className="menu-side-section">
            <div className="menu-side-head">
              Applications <a className="view-all">View All</a>
            </div>
            {APPLICATIONS.map((a) => (
              <div
                key={a.key}
                className={`menu-side-item ${activeApp === a.key ? "active" : ""}`}
                onClick={() => setActiveApp(a.key)}
              >
                {a.label}
              </div>
            ))}
          </div>
        </aside>

        {/* ---------- MAIN PANEL ---------- */}
        <main className="menu-main">
          <div className="menu-main-head">
            <h3>{activeApp === "employee" ? "Employee Services" : "Menu Home"}</h3>
            <button className="menu-close" onClick={() => navigate("/home")}>
              <X size={18} />
            </button>
          </div>

          <div className="menu-notice">
            <AlertCircle size={14} />
            Applications marked with the exclamation icon
            <span className="menu-notice-icon"><AlertCircle size={11} /></span>
            can be accessed from TCS laptops via the TCS network or Zscaler Private
            Access (ZPA). <a>click here</a> for more details
          </div>

          {activeApp !== "employee" && (
            <div className="menu-cols">
              <div className="menu-col">
                <h4 className="menu-col-title">
                  <span className="star">★</span> Favourites
                </h4>
                <div className="menu-empty">No favourites yet</div>
              </div>

              <div className="menu-col">
                <h4 className="menu-col-title">
                  <span className="trend">📈</span> Trending
                </h4>
                {TRENDING_ITEMS.map((t) => (
                  <a key={t.label} className="menu-link" onClick={() => goItem(t.label)}>
                    {t.label}
                  </a>
                ))}
              </div>

              <div className="menu-col">
                <h4 className="menu-col-title">
                  <span className="featured">👑</span> Featured
                </h4>
                <div className="menu-featured-grid">
                  <div className="menu-featured-card">
                    <div className="menu-feat-img" style={{
                      background: "linear-gradient(135deg, #1a3a7c 0%, #1f6feb 100%)"
                    }}/>
                    <p>The Art of Saying Thank You.</p>
                  </div>
                  <div className="menu-featured-card">
                    <div className="menu-feat-img" style={{
                      background: "linear-gradient(135deg, #000 0%, #1f3060 100%)"
                    }}/>
                    <p>Learning Coach</p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeApp === "employee" && (
            <div className="menu-emp-grid">
              {Object.entries(EMPLOYEE_SERVICES).map(([group, items]) => (
                <div key={group} className="menu-emp-group">
                  <h4 className="menu-emp-head">{group}</h4>
                  {items.map((it) => (
                    <a key={it} className="menu-link" onClick={() => goItem(it)}>
                      {it}
                    </a>
                  ))}
                </div>
              ))}
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
