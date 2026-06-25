import { useNavigate } from "react-router-dom";

export default function NotFoundPage() {
  const navigate = useNavigate();
  return (
    <div style={{
      minHeight: "100vh", display: "flex", flexDirection: "column",
      alignItems: "center", justifyContent: "center", gap: 14, padding: 40,
      background: "var(--surface-1)",
    }}>
      <div style={{ fontSize: 72, fontWeight: 700, color: "#c41a1a" }}>404</div>
      <h2 style={{ margin: 0 }}>Page not found</h2>
      <p style={{ color: "var(--text-2)" }}>The page you're looking for doesn't exist.</p>
      <button className="btn primary" onClick={() => navigate("/home")}>Go Home</button>
    </div>
  );
}
