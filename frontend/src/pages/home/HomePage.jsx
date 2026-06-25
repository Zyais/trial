import { useState } from "react";
import {
  Star, TrendingUp, KeyRound, Phone, Globe, MapPin, ChevronDown,
  UserCircle2, Calendar, Award, Bell, Plus, Users,
} from "lucide-react";
import TopNav from "../../components/layout/TopNav";
import Footer from "../../components/layout/Footer";
import Slideshow from "./Slideshow";
import heroImg from "../../assets/logo-rgb-white.png";

import "./HomePage.css";

const QUICK_LINKS = [
  "Digital Store", "HR Communication Hub", "DPO Contacts",
  "In-House Publications", "HR Policy Hub", "Resources", "TechCom Tips",
];

const RIGHT_RAIL_ITEMS = [
  { icon: <UserCircle2 size={18} color="#1f6feb" />, label: "Leaders Speak" },
  { icon: <Users size={18} color="#1f6feb" />,       label: "Campus Buzz" },
  { icon: <Calendar size={18} color="#e2a503" />,    label: "Event Calendar" },
];

const HALL_OF_FAME = ["Contextual Masters™", "Digital Champions", "Master Mentors"];

const ALL_NEWS = [
  {
    id: 1,
    title: "TCS launches SovereignSecure Cloud™ in Europe",
    category: "Headlines",
    when: "23 Hours Ago",
    image: "https://images.unsplash.com/photo-1551434678-e076c223a692?w=900&q=80",
  },
  {
    id: 2,
    title: "TCS & AMD AI Hackathon: Experience AI, now powered by AMD accelerated platform",
    category: "In Focus",
    when: "23 Hours Ago",
    image: "https://images.unsplash.com/photo-1677756119517-756a188d2d94?w=900&q=80",
    underline: true,
  },
  {
    id: 3,
    title: "What's really changing with the World Bank Group",
    category: "Headlines",
    when: "May 25, 2026",
    image: "https://images.unsplash.com/photo-1521737604893-d14cc237f11d?w=900&q=80",
  },
  {
    id: 4,
    title: "Monaco Magic: Two Podiums and Championship Lead for Jaguar TCS Racing",
    category: "In Focus",
    when: "May 22, 2026",
    image: "https://images.unsplash.com/photo-1594908900066-3f47337549d8?w=900&q=80",
  },
  {
    id: 5,
    title: "Global Accessibility Awareness Day (GAAD)",
    category: "In Focus",
    when: "May 21, 2026",
    image: "https://images.unsplash.com/photo-1577563908411-5077b6dc7624?w=900&q=80",
  },
  {
    id: 6,
    title: "FY'27 Appraisals now live on SPEED",
    category: "In Focus",
    when: "May 18, 2026",
    image: "https://images.unsplash.com/photo-1552664730-d307ca884978?w=900&q=80",
  },
];

const CATEGORIES = ["All", "Headlines", "In Focus", "Organizational Announcements", "Ultimatix & Internal IT"];

export default function HomePage() {
  const [region, setRegion] = useState("India");
  const [tab, setTab] = useState("All");
  const [favTab, setFavTab] = useState("Favourites");

  const visible = ALL_NEWS.filter((n) => tab === "All" || n.category === tab);

  return (
    <div className="home-page">
      <TopNav />
      <Slideshow />

      <main className="home-body">
        {/* ============ LEFT RAIL ============ */}
        <aside className="home-left">
          <div className="home-tabs card">
            <button
              className={`home-tab ${favTab === "Favourites" ? "active" : ""}`}
              onClick={() => setFavTab("Favourites")}
            >
              <Star size={14} color="#f5b400" fill="#f5b400" /> Favourites
            </button>
            <button
              className={`home-tab ${favTab === "Trending" ? "active" : ""}`}
              onClick={() => setFavTab("Trending")}
            >
              <TrendingUp size={14} color="#e2a503" /> Trending
            </button>
          </div>

          <div className="card home-quick-links">
            <div className="card-title">
              <KeyRound size={14} color="#e2a503" /> Quick Links
            </div>
            {QUICK_LINKS.map((q) => (
              <div key={q} className="home-quick-item">{q}</div>
            ))}
          </div>

          <div className="card home-helpline">
            <div className="card-title"><Phone size={14} color="#c41a1a" /> Helpline</div>
            <p className="muted small">24x7 support for emergencies and queries.</p>
          </div>

          <div className="card home-diversity">
            <div className="diversity-icon">⚥</div>
            <div className="diversity-label">Culture & Diversity</div>
          </div>

          <div className="card home-stats">
            <div className="home-stats-row">
              <UserCircle2 size={16} color="#1f6feb" />
              <span className="muted small">Users logged-in</span>
              <span className="home-stat-val">10,152</span>
            </div>
          </div>
        </aside>

        {/* ============ CENTER FEED ============ */}
        <section className="home-center">
          <div className="card home-region card-flat">
            <div className="home-region-tab"><Globe size={14} /> Global</div>
            <div className="home-region-tab active">
              <MapPin size={14} /> {region}
              <ChevronDown size={14} />
            </div>
            <a className="home-news-archives">News Archives</a>
          </div>

          <div className="home-cat-tabs">
            {CATEGORIES.map((c) => (
              <button
                key={c}
                className={`home-cat-tab ${c === tab ? "active" : ""}`}
                onClick={() => setTab(c)}
              >
                {c}
              </button>
            ))}
          </div>

          <div className="home-news-grid">
            {visible.map((n) => (
              <article key={n.id} className="news-card card">
                <div className="news-img" style={{ backgroundImage: `url(${n.image})` }}>
                <img className="news-mini-tcs" src={heroImg} alt="" />
                  
                  {/* <span className="news-mini-tcs">tcs</span> */}
                  <span className="news-mini-tata">TATA</span>
                </div>
                <div className="news-body">
                  <h4 className={n.underline ? "underline" : ""}>{n.title}</h4>
                  <div className="news-meta">
                    <span>{n.when}</span>
                    <span className="dot">|</span>
                    <span className="news-cat">{n.category}</span>
                  </div>
                </div>
              </article>
            ))}
          </div>
          <a className="home-view-more">View More News</a>
        </section>

        {/* ============ RIGHT RAIL ============ */}
        <aside className="home-right">
          <div className="card home-magazine">
            <div className="home-mag-actions">
              <button className="btn">Read Online</button>
              <button className="btn">Download</button>
            </div>
            <div className="home-mag-badge">@tcs</div>
          </div>

          {RIGHT_RAIL_ITEMS.map((i) => (
            <div key={i.label} className="card home-rail-item">
              {i.icon} <span>{i.label}</span>
            </div>
          ))}

          <div className="card home-hof">
            <div className="card-title">
              <Award size={14} color="#e2a503" /> Hall of Fame
            </div>
            {HALL_OF_FAME.map((h) => (
              <div key={h} className="home-hof-item">{h}</div>
            ))}
          </div>

          <div className="card home-broadcast">
            <div className="home-broadcast-head">
              <UserCircle2 size={20} color="#7d869a" />
              <div>
                <div className="home-broadcast-title">Internal Broadcast - 25 May 2026</div>
                <div className="muted small">by Internal Broadcast</div>
              </div>
            </div>
          </div>
        </aside>
      </main>

      {/* Floating notifications button */}
      {/* <button className="home-notif-fab">
        <Bell size={16} />
        Notifications
        <Plus size={16} />
      </button> */}

      <Footer />
    </div>
  );
}
