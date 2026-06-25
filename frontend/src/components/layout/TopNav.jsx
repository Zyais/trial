import { useNavigate, useLocation } from "react-router-dom";
import {
  Menu, LogOut, HelpCircle,
  CheckSquare, RefreshCcw, Search,
} from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import logoUlti from "../../assets/logoulti.png";
import "./TopNav.css";

const NAV_LINKS = [
  { key: "home",    label: "Home",                  to: "/home" },
  { key: "tcs-mag", label: "@tcs Magazine",         to: "#" },
  { key: "ceo",     label: "CEO Connect",           to: "#" },
  { key: "ve",      label: "Values & Ethics Hub",   to: "#", badge: "New!" },
  { key: "news",    label: "Unit News",             to: "#" },
  { key: "tcs-ai",  label: "tcs",                   to: "#", sup: "AI" },
];

export default function TopNav() {
  const navigate = useNavigate();
  const loc = useLocation();
  const { logout, user } = useAuth();

  return (
    <header className="top-nav">
      <button className="top-nav-menu" onClick={() => navigate("/menu")} title="Menu">
        <Menu size={22} />
      </button>

      <div className="top-nav-logo" onClick={() => navigate("/home")}>
        <img src={logoUlti} alt="Ultimatix" className="top-nav-logo-img" />
      </div>

      <nav className="top-nav-links">
        {NAV_LINKS.map((l) => (
          <a
            key={l.key}
            className={`top-nav-link ${loc.pathname === l.to ? "active" : ""}`}
            onClick={() => l.to !== "#" && navigate(l.to)}
          >
            {l.label}
            {l.sup && <sup>{l.sup}</sup>}
            {l.badge && <span className="top-nav-badge">{l.badge}</span>}
          </a>
        ))}
      </nav>

      <div className="top-nav-spacer" />

      <div className="top-nav-actions">
        <button className="top-nav-icon" title="Search"><Search size={16} /></button>
        <button className="top-nav-icon" title="Refresh"><RefreshCcw size={16} /></button>
        <button className="top-nav-icon" title="Tasks"><CheckSquare size={16} /></button>
        <span className="top-nav-divider">|</span>
        <button className="top-nav-icon" title="Help"><HelpCircle size={16} /></button>
        <div className="top-nav-avatar" title={user?.name || "Profile"}>
          {(user?.name || "U").charAt(0).toUpperCase()}
        </div>
        <button
          className="top-nav-icon"
          title="Sign out"
          onClick={() => { logout(); navigate("/login"); }}
        >
          <LogOut size={16} />
        </button>
      </div>
    </header>
  );
}
