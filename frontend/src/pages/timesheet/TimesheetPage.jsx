import { useEffect, useState, useMemo } from "react";
import { ChevronLeft, ChevronRight, Download, Loader2 } from "lucide-react";
import TopNav from "../../components/layout/TopNav";
import Footer from "../../components/layout/Footer";
import { timesheetApi } from "../../api/endpoints";
import "./TimesheetPage.css";

const MONTHS = ["January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December"];

const DAY_HEADERS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"];
function toLocalDateStr(date) {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, "0");
  const d = String(date.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}
function startOfMonthMatrix(year, month /* 1..12 */) {
  // Returns array of 6 weeks, each week is array of { day, inMonth, dateStr }
  const first = new Date(year, month - 1, 1);
  const firstWeekday = (first.getDay() + 6) % 7; // Mon=0
  const daysInMonth = new Date(year, month, 0).getDate();
  const cells = [];
  // leading days from previous month
  for (let i = 0; i < firstWeekday; i++) {
    const d = new Date(year, month - 1, -(firstWeekday - 1 - i));
    cells.push({
      day: d.getDate(),
      inMonth: false,
      dateStr: toLocalDateStr(d)
    });
  }
  for (let d = 1; d <= daysInMonth; d++) {
    const date = new Date(year, month - 1, d);
    cells.push({
      day: d,
      inMonth: true,
      dateStr: toLocalDateStr(date),
      weekday: (date.getDay() + 6) % 7,
    });
  }
  // while (cells.length < 42) {
  //   const last = cells[cells.length - 1];
  //   dateStr: toLocalDateStr(next), next.setDate(next.getDate() + 1);
  //   cells.push({
  //     day: next.getDate(),
  //     inMonth: false,
  //     dateStr: next.toISOString().slice(0, 10),
  //   });
  // }
  while (cells.length < 42) {
  const last = cells[cells.length - 1];
  const lastDate = new Date(last.dateStr + "T00:00:00"); // ✅ fix parsing issue

  const next = new Date(lastDate);
  next.setDate(lastDate.getDate() + 1);

  cells.push({
    day: next.getDate(),
    inMonth: false,
    dateStr: toLocalDateStr(next), // ✅ NO ISO
  });
}
  const weeks = [];
  for (let i = 0; i < 6; i++) weeks.push(cells.slice(i * 7, i * 7 + 7));
  return weeks;
}
function getAllowedDates() {
  const today = new Date();
  const result = [];

  const add = (d) => result.push(toLocalDateStr(d));

  const day = today.getDay(); // 0=Sun ... 6=Sat
  const date = today.getDate();

  const monday = new Date(today);
  monday.setDate(today.getDate() - ((day + 6) % 7));

  const friday = new Date(monday);
  friday.setDate(monday.getDate() + 4);

  const isLastWeek = (() => {
    const lastDay = new Date(today.getFullYear(), today.getMonth() + 1, 0).getDate();
    return date + (5 - ((day + 6) % 7)) > lastDay;
  })();

  // ✅ NORMAL RULES
  if (!isLastWeek) {
    if (day === 4) {
      // Thursday → Wed, Thu, Fri
      const wed = new Date(today);
      wed.setDate(today.getDate() - 1);
      const fri = new Date(today);
      fri.setDate(today.getDate() + 1);
      add(wed); add(today); add(fri);
    }
    else if (day === 5) {
      // Friday → Thu, Fri
      const thu = new Date(today);
      thu.setDate(today.getDate() - 1);
      add(thu); add(today);
    }
    else {
      // Default → yesterday + today
      const y = new Date(today);
      y.setDate(today.getDate() - 1);
      add(y); add(today);
    }
  }

  // ✅ LAST WEEK RULES
  else {
    const start = new Date(today);

    if (day === 1 || day === 2) {
      // Mon/Tue → full week (Mon-Fri)
      start.setDate(monday.getDate());
    } else {
      // Wed → Tue to Fri
      // Thu → Wed to Fri
      // Fri → Thu to Fri
      start.setDate(today.getDate() - 1);
    }

    let d = new Date(start);
    while (d <= friday) {
      add(new Date(d));
      d.setDate(d.getDate() + 1);
    }
  }

  return result;
}

function normalizeMonth(d) {
  const out = { entries: {}, holidays: [], approved_leaves: [] };
  if (!d) return out;
  for (const e of (d.entries || [])) {
    out.entries[e.date] = { hours: e.total_hours || 0, task_hours: e.task_hours || [] };
  }
  out.holidays = d.holidays || [];
  out.approved_leaves = d.approved_leaves || [];
  out.allowed_dates = d.allowed_dates || [];
  return out;
}

export default function TimesheetPage() {
  const today = new Date();
  const [year, setYear] = useState(today.getFullYear());
  const [month, setMonth] = useState(today.getMonth() + 1);
  const [data, setData] = useState({ entries: {}, holidays: [], approved_leaves: [] });
  const [selectedDate, setSelectedDate] = useState(toLocalDateStr(today));
  const [allowedDates, setAllowedDates] = useState([]);
  const [loading, setLoading] = useState(false);
  const [hoursInput, setHoursInput] = useState("");
  const [taskIntent, setTaskIntent] = useState("unassigned");
  const [submitMsg, setSubmitMsg] = useState(null);
  const [submitting, setSubmitting] = useState(false);



  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    timesheetApi.getMonth(year, month)
      .then((d) => { if (!cancelled) setData(normalizeMonth(d)); })
      .catch(() => { })
      .finally(() => !cancelled && setLoading(false));
    return () => { cancelled = true; };
  }, [year, month]);

   // useEffect(() => {
  //   timesheetApi.allowed()
  //     .then((d) => {
  //       const dates = d.allowed_dates || [];
  //       setAllowedDates(dates);
  //       if (dates.length && !dates.includes(selectedDate)) {
  //         setSelectedDate(dates[dates.length - 1]);
  //       }
  //     })
  //     .catch(() => {});
  // }, []);

  useEffect(() => {
    const dates = getAllowedDates();
    setAllowedDates(dates);

    if (dates.length && !dates.includes(selectedDate)) {
      setSelectedDate(dates[dates.length - 1]);
    }
  }, []);

  const isAllowed = (dateStr) => allowedDates.includes(dateStr);
  const isEditable = (dateStr) => {
    const d = new Date(dateStr);
    const day = d.getDay(); // 0 Sun, 6 Sat

    if (day === 0 || day === 6) return false; // ✅ block weekends
    return isAllowed(dateStr);
  };

  const weeks = useMemo(() => startOfMonthMatrix(year, month), [year, month]);

  // const cellClass = (cell) => {
  //   if (!cell.inMonth) return "ts-cell out";
  //   const entry = data.entries?.[cell.dateStr];
  //   const isHoliday = data.holidays?.some?.((h) => h.date === cell.dateStr);
  //   const onLeave   = data.approved_leaves?.some?.((l) => cell.dateStr >= l.start && cell.dateStr <= l.end);
  //   let base;
  //   if (isHoliday) base = "ts-cell holiday";
  //   else if (onLeave) base = "ts-cell leave";
  //   else if (entry?.hours >= 8) base = "ts-cell filled";
  //   else if (entry?.hours > 0)  base = "ts-cell partial";
  //   else base = "ts-cell empty";
  //   // Mark non-allowed days as locked (can't fill past/future beyond rules)
  //   if (!isAllowed(cell.dateStr)) base += " locked";
  //   return base;
  // };
  const cellClass = (cell) => {
    if (!cell.inMonth) return "ts-cell out";

    const entry = data.entries?.[cell.dateStr];

    const dateObj = new Date(cell.dateStr);
    const day = dateObj.getDay(); // 0=Sun, 6=Sat

    const isWeekend = day === 0 || day === 6;

    const isHoliday = data.holidays?.some?.((h) => h.date === cell.dateStr);
    const onLeave = data.approved_leaves?.some?.((l) => cell.dateStr >= l.start && cell.dateStr <= l.end);

    let base;
    if (isHoliday) base = "ts-cell holiday";
    else if (onLeave) base = "ts-cell leave";
    else if (entry?.hours >= 8) base = "ts-cell filled";
    else if (entry?.hours > 0) base = "ts-cell partial";
    else base = "ts-cell empty";

    // ✅ ALWAYS lock weekends
    if (isWeekend) {
      base += " locked";
    }
    // ✅ normal locking for other days
    else if (!isAllowed(cell.dateStr)) {
      base += " locked";
    }

    return base;
  };
  // const onCellClick = (cell) => {
  //   if (!cell.inMonth) return;
  //   if (!isAllowed(cell.dateStr)) {
  //     setSubmitMsg({ ok: false, text: "This date can't be filled. Only today/yesterday (and Thu→Fri or last-week-of-month exceptions) are allowed." });
  //     return;
  //   }
  //   setSubmitMsg(null);
  //   setSelectedDate(cell.dateStr);
  //   const e = data.entries?.[cell.dateStr];
  //   setHoursInput(e?.hours ? String(e.hours) : "");
  // };
  const onCellClick = (cell) => {
    if (!cell.inMonth) return;

    const dateObj = new Date(cell.dateStr);
    const day = dateObj.getDay();

    if (day === 0 || day === 6) {
      setSubmitMsg({ ok: false, text: "Weekend entries are not allowed." });
      return;
    }

    if (!isAllowed(cell.dateStr)) {
      setSubmitMsg({ ok: false, text: "This date can't be filled." });
      return;
    }

    setSubmitMsg(null);
    setSelectedDate(cell.dateStr);

    const e = data.entries?.[cell.dateStr];
    setHoursInput(e?.hours ? String(e.hours) : "");
  };
  const submitEntry = async () => {
    if (!isAllowed(selectedDate)) {
      setSubmitMsg({ ok: false, text: "Selected date is not open for timesheet entry." });
      return;
    }
    const hrs = parseFloat(hoursInput);
    if (!hrs || hrs <= 0 || hrs > 12) {
      setSubmitMsg({ ok: false, text: "Enter valid hours (0–12)." });
      return;
    }
    setSubmitting(true); setSubmitMsg(null);
    try {
      await timesheetApi.fill({
        date: selectedDate,
        hours: hrs,
        notes: taskIntent === "assigned" ? "Assigned Task" : "Training and development",
      });
      setSubmitMsg({ ok: true, text: `Logged ${hrs}h on ${selectedDate}.` });
      const refreshed = await timesheetApi.getMonth(year, month);
      setData(normalizeMonth(refreshed));
    } catch (e) {
      setSubmitMsg({ ok: false, text: e?.response?.data?.error || "Could not submit timesheet." });
    } finally { setSubmitting(false); }
  };

  const weekTotal = (week) =>
    week.reduce((acc, c) => acc + (data.entries?.[c.dateStr]?.hours || 0), 0);

  const prevMonth = () => {
    if (month === 1) { setYear(year - 1); setMonth(12); }
    else setMonth(month - 1);
  };
  const nextMonth = () => {
    if (month === 12) { setYear(year + 1); setMonth(1); }
    else setMonth(month + 1);
  };

  const selectedEntry = data.entries?.[selectedDate];
  const dailyTotal = selectedEntry?.hours || 0;

  return (
    <div className="ts-page">
      <TopNav />

      <div className="ts-subbar">
        <div className="ts-subbar-link active">Timesheet</div>
        <div className="ts-subbar-link">Home</div>
        <div className="ts-subbar-link">My Apps</div>
      </div>

      <div className="ts-banner">
        Completion of <b>Information Security Awareness</b> courses is a mandatory
        requirement for accessing all modules in <b>Ultimatix</b>, including <b>Timesheet</b>.
        Please ensure that you are always compliant to the requirement.
      </div>

      <p className="ts-enabled">Timesheet entry enabled till <b>31st {MONTHS[month - 1]} {year}</b></p>

      <div className="ts-main">
        {/* LEFT: Calendar */}
        <div className="ts-calendar card">
          <div className="ts-cal-head">
            <button onClick={prevMonth}><ChevronLeft size={16} /></button>
            <h3>{MONTHS[month - 1]} {year}</h3>
            <button onClick={nextMonth}><ChevronRight size={16} /></button>
          </div>
          {loading && <div className="ts-loading"><Loader2 size={14} className="spin" /> Loading...</div>}
          <div className="ts-grid">
            {DAY_HEADERS.map((h) => <div key={h} className="ts-hdr">{h}</div>)}
            <div className="ts-hdr ts-week-hdr">Weekly</div>

            {weeks.map((wk, wi) => (
              <div key={wi} className="ts-week" style={{ display: "contents" }}>
                {wk.map((c) => (
                  <div
                    key={c.dateStr}
                    className={`${cellClass(c)} ${selectedDate === c.dateStr ? "selected" : ""}`}
                    onClick={() => onCellClick(c)}
                    title={c.inMonth && !isAllowed(c.dateStr) ? "Not open for entry" : ""}
                  >
                    <div className="ts-cell-day">{c.day}</div>
                    <div className="ts-cell-hrs">{data.entries?.[c.dateStr]?.hours || 0}</div>
                  </div>
                ))}
                <div className="ts-week-total">{weekTotal(wk)}</div>
              </div>
            ))}
          </div>

          <div className="ts-legend">
            <span><i className="lg lg-filled" /> Filled Hours</span>
            <span><i className="lg lg-empty" /> Not Filled Hours</span>
            <span><i className="lg lg-partial" /> Partially Filled</span>
            <span><i className="lg lg-leave" /> Approved Leave</span>
            <span><i className="lg lg-holiday" /> Holiday</span>
            <span><i className="lg lg-locked" /> Locked (past/future)</span>
          </div>

          <a className="ts-download"><Download size={14} /> Download this month's Timesheet</a>
        </div>

        {/* RIGHT: Day editor */}
        <div className="ts-editor card">
          <div className="ts-editor-head">
            <h3>{new Date(selectedDate).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" })}</h3>
            <a className="ts-current-alloc">Current Allocation</a>
          </div>

      
          <div className="ts-task-block">
            <div className="ts-task-head">
              <label style={{ display: "flex", alignItems: "center", gap: 6, cursor: "pointer" }}>
                <input type="radio" name="taskIntent" checked={taskIntent === "assigned"}
                  onChange={() => setTaskIntent("assigned")} />
                Assigned Task
              </label>
              <span>{selectedEntry?.assigned_hours || 0} hour</span>
            </div>
            <a className="ts-claim">Claim Task</a>
          </div>

          <div className="ts-task-block expanded">
            <div className="ts-task-head">
              <label style={{ display: "flex", alignItems: "center", gap: 6, cursor: "pointer" }}>
                <input type="radio" name="taskIntent" checked={taskIntent === "unassigned"}
                  onChange={() => setTaskIntent("unassigned")} />
                Unassigned Task
              </label>
              <span><b>{dailyTotal} hours</b></span>
            </div>
            <div className="ts-task-row">
              <div className="ts-task-name">
                {taskIntent === "assigned" ? "Assigned Task" : "Training and development"}
              </div>
              <input
                className="ts-task-hrs" type="number" min="0" max="12" step="0.5"
                value={hoursInput}
                disabled={!isEditable(selectedDate)}

                onChange={(e) => setHoursInput(e.target.value)}
              />
            </div>
            <a className="ts-add-task">+ Add Task</a>
          </div>

          <div className="ts-total">Total : <b>{dailyTotal} hours</b></div>

          {submitMsg && (
            <div className={`ts-submit-msg ${submitMsg.ok ? "ok" : "err"}`}>{submitMsg.text}</div>
          )}

          <div className="ts-copy-options">
            <label><input type="radio" name="scope" defaultChecked /> Copy this day's efforts to other day/days</label>
            <label><input type="radio" name="scope" /> Copy to current week</label>
            <label><input type="radio" name="scope" /> Copy to current month</label>
          </div>

          <div className="ts-actions">
            <button className="btn primary" onClick={submitEntry} disabled={submitting || !isEditable(selectedDate)}>
              {submitting ? "Submitting..." : "Submit"}
            </button>
            <button className="btn" onClick={() => { setHoursInput(""); setSubmitMsg(null); }}>Reset</button>
          </div>
        </div>
      </div>

      <Footer />
    </div>
  );
}
