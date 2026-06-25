import { useEffect, useState } from "react";
import { BarChart3, Briefcase } from "lucide-react";
import TopNav from "../../components/layout/TopNav";
import Footer from "../../components/layout/Footer";
import { employeeApi } from "../../api/endpoints";
import "./Allocation.css";

export default function AllocationPage() {
  const [tasks, setTasks] = useState([]);
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setLoading(true);
    Promise.all([
      employeeApi.tasks().then((d) => setTasks(d.tasks || [])).catch(() => {}),
      employeeApi.profile().then((d) => setProfile(d.employee || d)).catch(() => {}),
    ]).finally(() => setLoading(false));
  }, []);

  const totalAlloc = tasks.reduce((a, t) => a + (t.allocation || (t.is_assigned ? 100 : 0)), 0);
  const billable = tasks.filter((t) => t.is_assigned).length;

  return (
    <div className="al2-page">
      <TopNav />
      <div className="al2-subbar"><Briefcase size={16}/><b>My Allocation &amp; Utilization</b></div>

      <div className="al2-body">
        <div className="al2-cards">
          <div className="al2-stat"><span>Total Allocation</span><b>{Math.min(totalAlloc,100)}%</b></div>
          <div className="al2-stat"><span>Billable Tasks</span><b>{billable}</b></div>
          <div className="al2-stat"><span>Total Tasks</span><b>{tasks.length}</b></div>
          <div className="al2-stat"><span>Designation</span><b>{profile?.designation || "—"}</b></div>
        </div>

        <div className="al2-panel card">
          <h3><BarChart3 size={16}/> Current Allocations</h3>
          {loading && <div className="al2-empty">Loading...</div>}
          {!loading && tasks.length === 0 && <div className="al2-empty">No active allocations.</div>}
          <table className="al2-table">
            <thead><tr><th>Task ID</th><th>Project / Title</th><th>Type</th><th>Allocation %</th><th>Logged Hours</th></tr></thead>
            <tbody>
              {tasks.map((t) => {
                const alloc = t.allocation || (t.is_assigned ? 100 : 0);
                return (
                  <tr key={t.task_id}>
                    <td>{t.task_id}</td>
                    <td>{t.title}</td>
                    <td><span className={`al2-chip ${t.is_assigned?"on":"off"}`}>{t.is_assigned?"Billable":"Non-Billable"}</span></td>
                    <td>
                      <div className="al2-bar"><div className="al2-bar-fill" style={{width:`${alloc}%`}}/></div>
                      <span className="al2-pct">{alloc}%</span>
                    </td>
                    <td>{t.hours || 0}h</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
      <Footer />
    </div>
  );
}
