import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
  useLocation,
} from "react-router-dom";

import { useAuth } from "../context/AuthContext";

import LoginPage from "../pages/login/LoginPage";
import AuthMethodPage from "../pages/login/AuthMethodPage";
import HomePage from "../pages/home/HomePage";
import MenuPage from "../pages/menu/MenuPage";
import TimesheetPage from "../pages/timesheet/TimesheetPage";
import GlobalEssPage from "../pages/globaless/GlobalEssPage";
import ApplyLeavePage from "../pages/leave/applyleave/ApplyLeavePage";
import MyRequestListPage from "../pages/leave/requestlist/MyRequestListPage";
import HelpdeskPage from "../pages/helpdesk/HelpdeskPage";
import TicketRegisterPage from "../pages/helpdesk/TicketRegisterPage";
import ViewTicketPage from "../pages/helpdesk/ViewTicketPage";
import ViewRfcPage from "../pages/helpdesk/ViewRfcPage";
import DocumentsPage from "../pages/documents/DocumentsPage";
import AllocationPage from "../pages/allocation/AllocationPage";
import NotFoundPage from "../pages/NotFoundPage";

import Nova from "../components/nova/Nova";

function RequireAuth({ children }) {
  const { user } = useAuth();
  const loc = useLocation();
  if (!user) return <Navigate to="/login" state={{ from: loc }} replace />;
  return children;
}

function GlobalNova() {
  const loc = useLocation();
  const hide = ["/", "/login", "/authcode"];
  if (hide.includes(loc.pathname)) return null;
  return <Nova />;
}

export default function AppRoutes() {
  return (
    <Router>
      <GlobalNova />
      <Routes>
        <Route path="/"          element={<LoginPage />} />
        <Route path="/login"     element={<LoginPage />} />
        <Route path="/authcode"  element={<AuthMethodPage />} />

        <Route path="/home"  element={<RequireAuth><HomePage /></RequireAuth>} />
        <Route path="/menu"  element={<RequireAuth><MenuPage /></RequireAuth>} />

        <Route path="/timesheet-entry" element={<RequireAuth><TimesheetPage /></RequireAuth>} />

        <Route path="/global-ess"               element={<RequireAuth><GlobalEssPage /></RequireAuth>} />
        <Route path="/global-ess/applyleave"    element={<RequireAuth><ApplyLeavePage /></RequireAuth>} />
        <Route path="/applyleave"               element={<RequireAuth><ApplyLeavePage /></RequireAuth>} />
        <Route path="/global-ess/requestleave"  element={<RequireAuth><MyRequestListPage /></RequireAuth>} />

        <Route path="/helpdesk"             element={<RequireAuth><HelpdeskPage /></RequireAuth>} />
        <Route path="/helpdesk/register"    element={<RequireAuth><TicketRegisterPage /></RequireAuth>} />
        <Route path="/helpdesk/viewticket"  element={<RequireAuth><ViewTicketPage /></RequireAuth>} />
        <Route path="/helpdesk/viewrfc"     element={<RequireAuth><ViewRfcPage /></RequireAuth>} />

        <Route path="/documents"  element={<RequireAuth><DocumentsPage /></RequireAuth>} />
        <Route path="/allocation" element={<RequireAuth><AllocationPage /></RequireAuth>} />

        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </Router>
  );
}
