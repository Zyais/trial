import { useEffect, useState, useRef } from "react";
import { Pause, Play, ChevronsDown } from "lucide-react";
import "./Slideshow.css";
import heroImg from "../../assets/logo-rgb-white.png";
import heroImg1 from "../../assets/tata-white.png";

const SLIDES = [
  {
    id: 1,
    title: "TCS launches SovereignSecure Cloud™ in Europe",
    subtitle: "Empowering data-sovereign digital transformation.",
    badge: "Headlines",
    bg: "linear-gradient(135deg, #0a3d7c 0%, #1f6feb 100%)",
    image: "https://images.unsplash.com/photo-1551434678-e076c223a692?w=1600&q=80",
  },
  {
    id: 2,
    title: "TCS & AMD AI Hackathon",
    subtitle: "Experience AI, now powered by AMD accelerated platform",
    badge: "In Focus",
    cta: "Learn more & register",
    bg: "linear-gradient(135deg, #000 0%, #0a3d7c 50%, #000 100%)",
    image: "https://images.unsplash.com/photo-1677756119517-756a188d2d94?w=1600&q=80",
  },
  {
    id: 3,
    title: "Organisational Announcement",
    subtitle: "Global Hyperscaler leaders for the TCS Cloud Unit",
    speaker: { name: "Krishna Mohan", role: "Vice President & Global Head, TCS Cloud Business" },
    badge: "Organizational Announcement",
    bg: "linear-gradient(135deg, #000 0%, #0a1a3a 60%, #000 100%)",
  },
  {
    id: 4,
    title: "Monaco Magic: Two Podiums and Championship Lead",
    subtitle: "For Jaguar TCS Racing",
    badge: "In Focus",
    bg: "linear-gradient(135deg, #000 0%, #1a1a1a 100%)",
    image: "https://images.unsplash.com/photo-1594908900066-3f47337549d8?w=1600&q=80",
  },
  {
    id: 5,
    title: "FY'27 Appraisals now live on SPEED",
    subtitle: "Complete your goal setting before 30 June.",
    badge: "In Focus",
    bg: "linear-gradient(135deg, #1a3a7c 0%, #5b9cff 100%)",
    image: "https://images.unsplash.com/photo-1552664730-d307ca884978?w=1600&q=80",
  },
  {
    id: 6,
    title: "Global Accessibility Awareness Day (GAAD)",
    subtitle: "Design with intent. Develop with empathy. Deliver for all.",
    badge: "In Focus",
    bg: "linear-gradient(135deg, #0a4d7c 0%, #2ecadb 100%)",
  },
  {
    id: 7,
    title: "TCS Generative AI Center of Excellence",
    subtitle: "Accelerating enterprise adoption of AI.",
    badge: "Innovation",
    bg: "linear-gradient(135deg, #350c5e 0%, #c41a1a 100%)",
  },
];

export default function Slideshow() {
  const [idx, setIdx] = useState(0);
  const [paused, setPaused] = useState(false);
  const t = useRef();

  useEffect(() => {
    if (paused) return;
    t.current = setInterval(() => setIdx((i) => (i + 1) % SLIDES.length), 5000);
    return () => clearInterval(t.current);
  }, [paused]);

  const s = SLIDES[idx];

  return (
    <section className="hero-slideshow" style={{ background: s.bg }}>
      {s.image && (
        <div
          className="hero-slideshow-bg-img"
          style={{ backgroundImage: `url(${s.image})` }}
        />
      )}

      <div className="hero-slideshow-tcs">
      <img className="tcs-mark-large" src={heroImg} alt="" />
     </div>

      <div className="hero-slideshow-tata">
      <img className="tcs-mark-large" src={heroImg1} alt="" />

      </div>

      <div className="hero-slideshow-content">
        <div className="hero-badge">{s.badge}</div>
        <h1 className="hero-title">{s.title}</h1>
        {s.subtitle && <p className="hero-subtitle">{s.subtitle}</p>}
        {s.speaker && (
          <p className="hero-speaker">
            Message from <span className="hero-speaker-name">{s.speaker.name}</span>
            <br/>
            <span className="hero-speaker-role">{s.speaker.role}</span>
          </p>
        )}
        {s.cta && <button className="hero-cta">{s.cta}</button>}
      </div>

      <div className="hero-controls">
        <button className="hero-control-btn" onClick={() => setPaused(!paused)}>
          {paused ? <Play size={14} /> : <Pause size={14} />}
        </button>
        <div className="hero-dots">
          {SLIDES.map((_, i) => (
            <button
              key={i}
              className={`hero-dot ${i === idx ? "active" : ""}`}
              onClick={() => setIdx(i)}
            />
          ))}
        </div>
      </div>

      <div className="hero-scroll-hint"><ChevronsDown size={28} /></div>
    </section>
  );
}
