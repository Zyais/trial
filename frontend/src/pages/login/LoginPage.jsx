import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Eye, EyeOff, RefreshCw, HelpCircle, UserCircle2 } from "lucide-react";
import { authApi } from "../../api/endpoints";
import { useAuth } from "../../context/AuthContext";
import logoUlti from "../../assets/logoulti.png";
import heroImg from "../../assets/logo-rgb-white.png";
import "./LoginPage.css";

export default function LoginPage() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [empId, setEmpId] = useState("");
  const [password, setPassword] = useState("");
  const [showPwd, setShowPwd] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleLogin = async () => {
    if (!empId.trim() || !password.trim()) {
      setError("Please enter your username and password.");
      return;
    }
    setLoading(true); setError("");
    try {
      const data = await authApi.login(empId, password);
      login(data.token, data.employee);
      navigate("/authcode");
    } catch (err) {
      setError(err.response?.data?.error || "Invalid username or password");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      {/* Top neutral strip to match screenshot */}
      <div className="login-top-strip" />

      <div className="login-shell">
        {/* LEFT */}
        <div className="login-left">
          <div className="login-left-inner">
            <div className="tcs-logo">
              {/* <img src={heroImg} alt="" /> */}
            </div>
          </div>
          <img className="login-illustration" src={heroImg} alt="" />
          <div className="login-left-footer">
            <p><b>Terms of Use | Browser and Display Compatibility</b></p>
            <p>Copyright © 2026 Tata Consultancy Services</p>
            <p>Entry to this site is restricted to employees and affiliates.</p>
          </div>
        </div>

        {/* RIGHT */}
        <div className="login-right">
          <div className="login-card">
            <img className="ultimatix-logo" src={logoUlti} alt="Ultimatix" />

            <div className="field">
              <label>Username</label>
              <div className="input-wrap">
                <input
                  type="text"
                  value={empId}
                  onChange={(e) => setEmpId(e.target.value)}
                  autoFocus
                />
                <Eye size={16} className="input-icon-faded" />
                <UserCircle2 size={18} className="input-icon" />
              </div>
            </div>

            <div className="field">
              <label>Password</label>
              <div className="input-wrap">
                <input
                  type={showPwd ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && handleLogin()}
                />
                <button
                  type="button"
                  className="input-icon-btn"
                  onClick={() => setShowPwd(!showPwd)}
                  aria-label="Toggle password visibility"
                >
                  {showPwd ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>

            {error && <div className="login-error">{error}</div>}

            <button
              className="login-proceed"
              onClick={handleLogin}
              disabled={loading}
            >
              {loading ? "Signing in..." : "Proceed"}
            </button>

            <div className="login-links">
              <span><RefreshCw size={14} /> Forgot Account Details?</span>
              <span className="divider">|</span>
              <span><HelpCircle size={14} /> Trouble Logging In?</span>
            </div>

            {/* <div className="demo-creds">
              <b>Demo Logins</b> (password: <code>password123</code>):<br />
              EMP1001 • EMP1002 • EMP1003 • EMP1004 • EMP1005 • EMP1006 • EMP1007
            </div> */}
          </div>
        </div>
      </div>
    </div>
  );
}
