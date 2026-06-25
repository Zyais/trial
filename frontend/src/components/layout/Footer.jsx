import "./Footer.css";
import heroImg from "../../assets/logo-rgb-white.png";

export default function Footer() {
  return (
    <footer className="ulti-footer">
      <div className="ulti-footer-left">
                <img className="tcs-mark" src={heroImg} alt="" />

        {/* <span className="tcs-mark">tcs</span> */}
        <span className="tcs-sub">TATA CONSULTANCY SERVICES</span>
      </div>
      <div className="ulti-footer-right">
        <span>Third Party Notices</span>
        <span>|</span>
        <span>Terms of Use</span>
        <span>|</span>
        <span>Browser and Display Compatibility</span>
        <span>|</span>
        <span>Accessibility Declaration</span>
        <span className="copyright">© 2026 Tata Consultancy Services</span>
      </div>
    </footer>
  );
}
