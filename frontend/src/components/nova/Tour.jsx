

import { useState } from "react";
import {
  Sparkles, X, Mic, Send, FileText, ChevronRight,
  CheckCircle2, Volume2, Workflow, MessageSquare, Zap, Lock, Globe,
} from "lucide-react";
import { NOVA_NAME, STAGES, STAGE_DESCRIPTIONS, AGENT_LABEL } from "./constants";

const TOUR_SEEN_KEY = "nova_seen_v2"; // v2 = bump to force re-show

const STEPS = [
  {
    title: `Meet ${NOVA_NAME}`,
    icon: <Sparkles size={32} color="#1f6feb" />,
    body: (
      <>
        <p>
          <b>{NOVA_NAME}</b> is your in-app AI assistant. Instead of clicking
          through Ultimatix to file a leave, fill a timesheet, or pull up a salary
          slip, just ask Nova in plain English. Nova takes care of the rest.
        </p>
        <ul className="nova-tour-bullets">
          <li><Zap size={14} color="#1f6feb" /> Skip the menus — type or speak.</li>
          <li><Lock size={14} color="#1f6feb" /> Acts on YOUR data — uses your logged-in identity.</li>
          <li><Workflow size={14} color="#1f6feb" /> Full audit trail of every agent step.</li>
        </ul>
      </>
    ),
  },
  {
    title: "Type or speak — your choice",
    icon: <Mic size={32} color="#1f6feb" />,
    body: (
      <>
        <p>
          Tell Nova what you need in your own words. Examples:
        </p>
        <ul className="nova-tour-bullets">
          <li>"Apply <b>sick leave</b> tomorrow"</li>
          <li>"Log <b>8 hours</b> on assigned task today"</li>
          <li>"Raise an <b>Outlook ticket</b> — can't access mailbox"</li>
          <li>"Show my <b>last month's salary slip</b>"</li>
          <li>"Request <b>temporary office access</b> next Monday"</li>
        </ul>
        <p>
          The <Mic size={12} /> mic button is available <b>at every step</b>, not
          just the start — you can dictate form values too.
        </p>
      </>
    ),
  },
  {
    title: "Five specialized sub-agents",
    icon: <Workflow size={32} color="#1f6feb" />,
    body: (
      <>
        <p>
          Nova routes your request to the right specialist behind the scenes:
        </p>
        <div className="nova-tour-agent-grid">
          <div className="nova-tour-agent-card"><b>Leave</b> Casual, sick, earned, flexi, LWP — applies on your behalf, pending HR approval.</div>
          <div className="nova-tour-agent-card"><b>Timesheet</b> Logs hours on assigned or unassigned tasks, even a whole week at once.</div>
          <div className="nova-tour-agent-card"><b>Helpdesk</b> Files tickets / RFCs for hardware, software, Outlook, VPN, access changes.</div>
          <div className="nova-tour-agent-card"><b>Documents</b> Pulls up salary slips, insurance, medical, HR policies, org announcements.</div>
          <div className="nova-tour-agent-card" style={{gridColumn:"span 2"}}><b>Office Access (RIGHTS)</b> Permanent or temporary access to TCS office locations.</div>
        </div>
      </>
    ),
  },
  {
    title: "Smart, adaptive forms",
    icon: <Send size={32} color="#1f6feb" />,
    body: (
      <>
        <p>
          When Nova needs a few more details it shows a <b>small inline form</b>
          with everything it already understood pre-filled. The form is
          context-aware:
        </p>
        <ul className="nova-tour-bullets">
          <li>Half-day option only shows when you're applying for a single day.</li>
          <li>Asset ID only appears for hardware tickets.</li>
          <li>RFC vs Ticket fields swap automatically based on the request type.</li>
          <li>End date only appears for temporary office access.</li>
        </ul>
      </>
    ),
  },
  {
    title: "Watch the 4-stage pipeline",
    icon: <CheckCircle2 size={32} color="#1f9d55" />,
    body: (
      <>
        <p>Every request flows through four stages with live status:</p>
        <div className="nova-tour-stages-mini">
          {STAGES.map((s) => (
            <div key={s} className="nova-tour-stage-mini">
              <b>{s}</b>
              {STAGE_DESCRIPTIONS[s].split(".")[0]}
            </div>
          ))}
        </div>
        <p style={{ marginTop: 14 }}>
          A green tick means success, a red cross means that exact stage failed —
          you'll see the precise reason. Nothing is left half-saved.
        </p>
      </>
    ),
  },
  {
    title: "Documents come with a chatbot",
    icon: <MessageSquare size={32} color="#1f6feb" />,
    body: (
      <>
        <p>
          When Nova presents a document — salary slip, insurance, HR policy,
          org announcement — the window <b>splits in two</b>:
        </p>
        <ul className="nova-tour-bullets">
          <li><FileText size={14} color="#1f6feb" /> <b>Left:</b> the document with structured fields and download.</li>
          <li><MessageSquare size={14} color="#1f6feb" /> <b>Right:</b> a chat you can ask anything about the document.</li>
        </ul>
        <p>
          Try: "What's my base pay?" · "Compare this month to March" ·
          "Summarize this policy" · "Has my CTC changed since I joined?"
        </p>
      </>
    ),
  },
  {
    title: "Tips & shortcuts",
    icon: <Volume2 size={32} color="#1f6feb" />,
    body: (
      <>
        <ul className="nova-tour-bullets">
          <li><b>Voice replies</b> — toggle the speaker icon in the header to have Nova read responses aloud.</li>
          <li><b>Reset</b> — the circular arrow at the top clears the session without closing the panel.</li>
          <li><b>Agent trace</b> — expand at the bottom of any active task to see the supervisor → sub-agent → validator hops.</li>
          <li><b>Frequent tasks</b> — pinned chips below the input give one-tap shortcuts to common requests.</li>
          <li><b>Replay tour</b> — the <b>?</b> icon in the header re-opens this walkthrough anytime.</li>
        </ul>
        <p style={{ marginTop: 12, fontWeight: 500, color: "#1f6feb" }}>
          You're ready. Ask Nova anything.
        </p>
      </>
    ),
  },
];

export function Tour({ onDone }) {
  const [i, setI] = useState(0);
  const step = STEPS[i];

  const finish = () => {
    localStorage.setItem(TOUR_SEEN_KEY, "1");
    onDone && onDone();
  };

  const next = () => (i < STEPS.length - 1 ? setI(i + 1) : finish());
  const back = () => i > 0 && setI(i - 1);

  return (
    <div className="nova-tour-backdrop" onClick={(e) => e.target === e.currentTarget && finish()}>
      <div className="nova-tour-card">
        <div className="nova-tour-header">
          <div className="nova-tour-progress">
            <Sparkles size={14} />
            <span>Getting Started · {i + 1} of {STEPS.length}</span>
          </div>
          <button className="nova-icon-btn" onClick={finish} title="Close (and never show again)">
            <X size={14} />
          </button>
        </div>

        <div className="nova-tour-body">
          <div className="nova-tour-illustration">
            <div className="nova-tour-icon">{step.icon}</div>
          </div>
          <h3 className="nova-tour-title">{step.title}</h3>
          {step.body}

          <div className="nova-tour-dots">
            {STEPS.map((_, idx) => (
              <span
                key={idx}
                className={`nova-tour-dot ${idx === i ? "active" : ""}`}
                onClick={() => setI(idx)}
              />
            ))}
          </div>
        </div>

        <div className="nova-tour-actions">
          <a className="nova-tour-skip" onClick={finish}>Skip tutorial</a>
          <div className="nova-tour-next-grp">
            {i > 0 && (
              <button className="nova-btn" onClick={back}>Back</button>
            )}
            <button className="nova-btn primary" onClick={next}>
              {i < STEPS.length - 1 ? "Next" : "Got it"}
              {i < STEPS.length - 1 && <ChevronRight size={14} />}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export function shouldShowTour() {
  return localStorage.getItem(TOUR_SEEN_KEY) !== "1";
}
