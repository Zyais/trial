import { useNavigate } from "react-router-dom";
import {
  Compass, Search, Bell, Calendar, Plane, Wallet, ClipboardList,
  Gift, ListChecks, ScrollText, FileBarChart, UserCircle2, HelpCircle,
  PiggyBank, ListTodo, Coins,
} from "lucide-react";
import TopNav from "../../components/layout/TopNav";
import Footer from "../../components/layout/Footer";
import "./GlobalEssPage.css";
import logoUlti from "../../assets/logoulti.png";

const SIDE = [
  { icon: <Calendar size={16} />,      label: "Leave" },
  { icon: <Plane size={16} />,         label: "Travel" },
  { icon: <Wallet size={16} />,        label: "Benefits and Taxes" },
  { icon: <ClipboardList size={16} />, label: "Claims and Advances" },
  { icon: <Gift size={16} />,          label: "Employee Perks" },
  { icon: <ListChecks size={16} />,    label: "My Request Lists" },
  { icon: <ScrollText size={16} />,    label: "Responsibilities" },
  { icon: <FileBarChart size={16} />,  label: "Reports" },
  { icon: <UserCircle2 size={16} />,   label: "My Profile" },
];

const TILES = [
  { key: "apply-leave",    label: "Apply for Leave",   color: "#138a72", icon: <Calendar size={28}/>,  to: "/applyleave" },
  { key: "apply-advance",  label: "Apply for Advance", color: "#a37423", icon: <Coins size={28}/>,    to: null },
  { key: "tax",            label: "Tax Manager",       color: "#c43770", icon: <PiggyBank size={28}/>, to: null },
  { key: "placeholder-1",  label: "Add more from 'Customize My Favourites'", color: "#1f6feb", placeholder: true },
  { key: "leave-req",      label: "Leave Requests",    color: "#1857c4", icon: <ListTodo size={28}/>,  to: "/global-ess/requestleave" },
  { key: "help",           label: "Help Center",       color: "#75337b", icon: <HelpCircle size={28}/>, to: "/helpdesk" },
  { key: "placeholder-2",  label: "Add more from 'Customize My Favourites'", color: "#1f6feb", placeholder: true },
  { key: "placeholder-3",  label: "Add more from 'Customize My Favourites'", color: "#1f6feb", placeholder: true },
  { key: "placeholder-4",  label: "Add more from 'Customize My Favourites'", color: "#1f6feb", placeholder: true },
  { key: "placeholder-5",  label: "Add more from 'Customize My Favourites'", color: "#1f6feb", placeholder: true },
  { key: "track",          label: "Track Request Workflow", color: "#d35400", icon: <ClipboardList size={28}/>, to: "/global-ess/requestleave" },
  { key: "worklist",       label: "My Worklist (FYA)", color: "#1f8a3a", icon: <ListChecks size={28}/>, to: null },
];

export default function GlobalEssPage() {
  const navigate = useNavigate();

  return (
    <div className="ess-page">
      <TopNav />

      <div className="ess-subbar">
        <span className="ess-subbar-link">Home</span>
        <span className="ess-subbar-divider">|</span>
        <span className="ess-subbar-link">My Apps</span>
        <span className="ess-spacer" />
        <span className="ess-subbar-link">Worklist</span>
        <span className="ess-subbar-link">Settings</span>
        <span className="ess-subbar-link">Logout</span>
      </div>

      <div className="ess-bluebar">
        <img className="ess-logo-img" src={logoUlti} alt="Ultimatix" />
        <span className="ess-globe">🌐</span>
        <span className="ess-title">Global ESS</span>
        <span className="ess-spacer" />
        <span>Welcome</span>
      </div>

      <div className="ess-main">
        {/* SIDE */}
        <aside className="ess-side">
          <div className="ess-search">
            <input placeholder="Quick Search" />
            <button><Search size={14} color="#fff" /></button>
          </div>
          {SIDE.map((s) => (
            <a
              key={s.label}
              className="ess-side-item"
              onClick={() => s.label === "Leave" && navigate("/applyleave")}
            >
              {s.icon} <span>{s.label}</span>
            </a>
          ))}
        </aside>

        {/* CONTENT */}
        <div className="ess-content">
          <div className="ess-content-head">
            <h2>Home</h2>
            <div className="ess-actions">
              <a className="ess-take-tour">
                <Compass size={14}/> Take a Tour
              </a>
              <button className="ess-icon-circle"><Bell size={14}/></button>
            </div>
          </div>

          <a className="ess-customize"><Compass size={14}/> Customize My Favourites</a>

          <div className="ess-tile-grid">
            {TILES.map((t) => (
              <button
                key={t.key}
                className={`ess-tile ${t.placeholder ? "placeholder" : ""}`}
                style={t.placeholder ? {} : { background: t.color }}
                onClick={() => t.to && navigate(t.to)}
                disabled={t.placeholder}
              >
                <span className="ess-tile-label">{t.label}</span>
                {t.icon && <span className="ess-tile-icon">{t.icon}</span>}
              </button>
            ))}
          </div>
        </div>
      </div>

      <Footer />
    </div>
  );
}
