import { useNavigate } from "react-router-dom";
import logoUlti from "../../assets/logoulti.png";
// import heroImg from "../../assets/hero.png";
import "./AuthMethodPage.css";
import heroImg from "../../assets/logo-rgb-white.png";
import "./LoginPage.css";

export default function AuthMethodPage() {
  const navigate = useNavigate();
  return (
    <div className="auth-page">
      <div className="auth-top-strip" />
      <div className="auth-shell">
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
        <div className="auth-right">
          <div className="auth-card">
            <img className="auth-ultimatix-logo" src={logoUlti} alt="Ultimatix" />
            <p className="auth-prompt">Select Login Method</p>
            <div className="auth-method-buttons">
              <button className="auth-method-btn" onClick={() => navigate("/home")}>
                EasyAuth
              </button>
              <button className="auth-method-btn" onClick={() => navigate("/home")}>
                AuthCode
              </button>
            </div>
            <div className="auth-links">
              <a href="#">Forgot Account?</a>
              <a href="#">Trouble Logging In?</a>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
