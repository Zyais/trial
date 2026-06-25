

import { useEffect, useState, useRef, Fragment } from "react";
import { useNavigate } from "react-router-dom";
import {
  Sparkles, Send, Mic, MicOff, Volume2, VolumeX, X, ChevronRight,
  CheckCircle2, XCircle, Loader2, RotateCcw, FileText, MessageSquare,
  HelpCircle,
} from "lucide-react";

import { useVoice } from "./useVoice";
import { useNovaSession } from "./useNovaSession";
import {
  NOVA_NAME, STAGES, STAGE_DESCRIPTIONS, AGENT_LABEL, RESULT_ROUTE,
  FREQUENT_TASKS,
} from "./constants";
import { Tour, shouldShowTour } from "./Tour";
import { LeaveForm }     from "./forms/LeaveForm";
import { TimesheetForm } from "./forms/TimesheetForm";
import { GhdForm }       from "./forms/GhdForm";
import { LocationForm }  from "./forms/LocationForm";
import { DocumentPresenter } from "./DocumentPresenter";
import "./Nova.css";

export default function Nova() {
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState("");
  const [showTour, setShowTour] = useState(false);
  const [showTrace, setShowTrace] = useState(false);
  const inputRef = useRef(null);

  const onTranscript = (text) => {
    setInput(text);
    // small UX delay so the user sees what was transcribed
    setTimeout(() => start(text), 300);
  };

  const voice = useVoice({ onTranscript });
  const sess = useNovaSession({ speak: voice.speak });
  const { step, currentAgent, stageStatuses,
          form, setForm, formMeta,
          picker, presented, docHistory,
          resultMessage, violations, trace, submitting,
          start, submitForm, pickOption, askFollowup, reset } = sess;

  // Auto-show tutorial on first open
  useEffect(() => {
    if (open && shouldShowTour()) setShowTour(true);
  }, [open]);

  // Focus the input box whenever the modal opens or returns to idle
  useEffect(() => {
    if (open && step === "idle") inputRef.current?.focus();
  }, [open, step]);

  const handleSubmit = () => {
    if (!input.trim()) return;
    start(input);
    setInput("");
  };

  const goToResult = () => {
    const route = RESULT_ROUTE[currentAgent];
    if (route) navigate(route);
    setOpen(false);
    reset();
  };

  const closeAndReset = () => { setOpen(false); reset(); setInput(""); };

  const splitView = step === "presented";

  if (!open) {
    return (
      <button
        className="nova-fab"
        title={`Ask ${NOVA_NAME}`}
        onClick={() => setOpen(true)}
      >
        <Sparkles size={20} />
        <span className="nova-fab-text">{NOVA_NAME}</span>
        <span className="nova-fab-pulse" />
      </button>
    );
  }

  return (
    <div className="nova-overlay" onClick={(e) => e.target === e.currentTarget && closeAndReset()}>
      <div className={`nova-modal ${splitView ? "split" : ""}`}>

        {/* ============== HEADER ============== */}
        <div className="nova-header">
          <div className="nova-header-l">
            <div className="nova-avatar"><Sparkles size={16} /></div>
            <div>
              <div className="nova-title">{NOVA_NAME}</div>
              <div className="nova-sub">
                {currentAgent ? `${AGENT_LABEL[currentAgent]} Agent` : "Your AI assistant"}
              </div>
            </div>
          </div>
          <div className="nova-header-r">
            <button
              className="nova-icon-btn"
              title="Replay tutorial"
              onClick={() => setShowTour(true)}
            >
              <HelpCircle size={16} />
            </button>
            <button
              className="nova-icon-btn"
              title={voice.ttsEnabled ? "Mute voice replies" : "Enable voice replies"}
              onClick={() => voice.setTtsEnabled(!voice.ttsEnabled)}
            >
              {voice.ttsEnabled ? <Volume2 size={16} /> : <VolumeX size={16} />}
            </button>
            <button className="nova-icon-btn" title="Reset" onClick={reset}>
              <RotateCcw size={16} />
            </button>
            <button className="nova-icon-btn" onClick={closeAndReset} title="Close">
              <X size={16} />
            </button>
          </div>
        </div>

        {/* ============== PIPELINE ============== */}
        {(step !== "idle") && (
          <div className="nova-pipeline">
            {STAGES.map((stage, i) => (
              <StageDot key={stage} label={stage} status={stageStatuses[i]} idx={i} />
            ))}
          </div>
        )}

        {/* ============== BODY ============== */}
        <div className="nova-body-wrap">
          {/* LEFT side (or full when not split) */}
          <div className="nova-body">
            {step === "idle" && (
              <IdleView
                input={input} setInput={setInput}
                onSubmit={handleSubmit}
                inputRef={inputRef}
                voice={voice}
                onPick={(p) => start(p)}
              />
            )}

            {step === "processing" && (
              <div className="nova-processing">
                <Loader2 className="spin" size={28} color="#1f6feb" />
                <p>{currentAgent ? AGENT_LABEL[currentAgent] : "Working"}... please hold on</p>
              </div>
            )}

            {step === "form" && (
              <FormView
                agent={currentAgent}
                form={form} setForm={setForm}
                meta={formMeta}
                onSubmit={submitForm}
                submitting={submitting}
                voice={voice}
              />
            )}

            {step === "picker" && (
              <PickerView picker={picker} onPick={pickOption} />
            )}

            {step === "presented" && presented && (
              <DocumentPresenter doc={presented} />
            )}

            {step === "done" && (
              <ResultView
                ok message={resultMessage}
                showAction={!!RESULT_ROUTE[currentAgent]}
                onAction={goToResult}
                onClose={closeAndReset}
              />
            )}

            {step === "error" && (
              <ResultView
                ok={false} message={resultMessage} violations={violations}
                onClose={closeAndReset}
              />
            )}

            {/* Trace footer */}
            {trace && trace.length > 0 && step !== "idle" && (
              <div className="nova-trace">
                <button
                  className="nova-trace-toggle"
                  onClick={() => setShowTrace((s) => !s)}
                >
                  {showTrace ? "▼" : "▶"} Agent trace ({trace.length} step{trace.length === 1 ? "" : "s"})
                </button>
                {showTrace && (
                  <div className="nova-trace-list">
                    {trace.map((t, i) => (
                      <div key={i} className="nova-trace-item">
                        <span className="nova-trace-from">{t.from || "—"}</span>
                        <ChevronRight size={11} />
                        <span className="nova-trace-to">{t.to || "—"}</span>
                        {t.action && <span className="nova-trace-action">{t.action}</span>}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>

          {/* RIGHT side (only when document presented) */}
          {splitView && (
            <div className="nova-chat">
              <div className="nova-chat-head">
                <MessageSquare size={16} color="#1f6feb" />
                <span>Ask about this document</span>
              </div>
              <DocChat
                history={docHistory}
                onAsk={askFollowup}
                submitting={submitting}
                voice={voice}
              />
            </div>
          )}
        </div>

        {/* always-available bottom mic + quick close on presented step */}
        {(step !== "idle" && step !== "presented" && step !== "processing") && (
          <div className="nova-bottom-bar">
            <button
              className={`nova-mic-btn ${voice.recording ? "recording" : ""}`}
              onClick={voice.toggleRecording}
              title="Voice input"
              disabled={!voice.supported}
            >
              {voice.recording ? <MicOff size={14} /> : <Mic size={14} />}
            </button>
            <span className="nova-bottom-hint">
              {voice.recording ? "Listening..." : "Mic available at any step"}
            </span>
          </div>
        )}
      </div>

      {/* Tutorial overlay (renders on top of everything) */}
      {showTour && <Tour onDone={() => setShowTour(false)} />}
    </div>
  );
}


/* ========================================================================== *
 * Sub-components
 * ========================================================================== */

function StageDot({ label, status, idx }) {
  const Icon =
    status === "done"    ? CheckCircle2 :
    status === "running" ? Loader2 :
    status === "failed"  ? XCircle :
                            null;
  const cls = `nova-stage ${status || "pending"}`;
  return (
    <Fragment>
      <div className={cls} title={STAGE_DESCRIPTIONS[label]}>
        <div className="nova-stage-icon">
          {Icon ? <Icon size={14} className={status === "running" ? "spin" : ""} /> : (idx + 1)}
        </div>
        <span className="nova-stage-label">{label}</span>
      </div>
      {idx < 3 && <div className={`nova-stage-line ${status === "done" ? "done" : ""}`} />}
    </Fragment>
  );
}

function IdleView({ input, setInput, onSubmit, inputRef, voice, onPick }) {
  return (
    <div className="nova-idle">
      <div className="nova-greeting">
        <Sparkles size={18} color="#1f6feb" />
        <span>How can I help you today?</span>
      </div>

      <p className="nova-helptxt">
        Type or speak. I'll figure out which sub-agent handles it.
      </p>

      <div className="nova-input-row">
        <input
          ref={inputRef}
          className="nova-input"
          placeholder='Try "Apply sick leave tomorrow" or "Show last month salary slip"'
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && onSubmit()}
        />
        <button
          className={`nova-mic-btn ${voice.recording ? "recording" : ""}`}
          onClick={voice.toggleRecording}
          title="Voice input"
          disabled={!voice.supported}
        >
          {voice.recording ? <MicOff size={16} /> : <Mic size={16} />}
        </button>
        <button className="nova-send-btn" onClick={onSubmit} disabled={!input.trim()}>
          <Send size={15} />
        </button>
      </div>

      <div className="nova-quick">
        <div className="nova-quick-label">Frequent tasks</div>
        <div className="nova-quick-chips">
          {FREQUENT_TASKS.map((t) => (
            <button key={t.key} className="nova-chip" onClick={() => onPick(t.prompt)}>
              {t.label}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}

function FormView({ agent, form, setForm, meta, onSubmit, submitting }) {
  return (
    <div className="nova-form-wrap">
      {meta?.message && <div className="nova-msg">{meta.message}</div>}

      {meta?.violations?.length > 0 && (
        <div className="nova-violations">
          {meta.violations.map((v, i) => (
            <div key={i} className="nova-violation-row">
              {v.field && <b>{v.field}:</b>} {v.reason}
            </div>
          ))}
        </div>
      )}

      {agent === "LEAVE_AGENT" && (
        <LeaveForm form={form} setForm={setForm} missing={meta?.missing || []} />
      )}
      {agent === "TIMESHEET_AGENT" && (
        <TimesheetForm
          form={form} setForm={setForm}
          allowedDates={meta?.allowed_dates || []}
          missing={meta?.missing || []}
        />
      )}
      {agent === "GHD_AGENT" && (
        <GhdForm
          form={form} setForm={setForm}
          catalogues={meta?.catalogues || []}
          fieldOptions={meta?.field_options || {}}
          activeFields={meta?.active_fields || []}
          missing={meta?.missing || []}
        />
      )}
      {agent === "LOCATION_AGENT" && (
        <LocationForm
          form={form} setForm={setForm}
          locations={meta?.locations || {}}
          missing={meta?.missing || []}
        />
      )}

      <div className="nova-form-actions">
        <button className="nova-btn primary" onClick={() => onSubmit()} disabled={submitting}>
          {submitting ? "Submitting..." : "Submit"}
        </button>
      </div>
    </div>
  );
}

function PickerView({ picker, onPick }) {
  return (
    <div className="nova-picker">
      <p className="nova-picker-msg">{picker.message}</p>
      <div className="nova-picker-grid">
        {(picker.options || []).map((o) => (
          <button key={o.value} className="nova-picker-opt" onClick={() => onPick(o.value)}>
            {o.label}
          </button>
        ))}
      </div>
    </div>
  );
}

function ResultView({ ok, message, violations, showAction, onAction, onClose }) {
  return (
    <div className={`nova-result ${ok ? "ok" : "err"}`}>
      {ok ? (
        <CheckCircle2 size={52} color="#1f9d55" />
      ) : (
        <XCircle size={52} color="#d83030" />
      )}
      <h3>{ok ? "Task completed" : "Task failed"}</h3>
      <p>{message}</p>
      {!ok && violations && violations.length > 0 && (
        <ul className="nova-result-violations">
          {violations.map((v, i) => (
            <li key={i}>{v.reason}</li>
          ))}
        </ul>
      )}
      <div className="nova-form-actions">
        {ok && showAction && (
          <button className="nova-btn primary" onClick={onAction}>
            View
          </button>
        )}
        <button className="nova-btn" onClick={onClose}>
          {ok ? "Close" : "Try Again"}
        </button>
      </div>
    </div>
  );
}

function DocChat({ history, onAsk, submitting, voice }) {
  const [q, setQ] = useState("");
  const bottomRef = useRef(null);
  const localVoice = useVoice({
    onTranscript: (t) => { setQ(t); setTimeout(() => onAsk(t), 200); }
  });

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [history.length, submitting]);

  const submit = () => {
    if (!q.trim()) return;
    onAsk(q);
    setQ("");
  };

  return (
    <>
      <div className="doc-chat-history">
        {history.length === 0 && (
          <div className="doc-chat-empty">
            <Sparkles size={20} color="#1f6feb" />
            <p>Ask anything about this document.</p>
            <div className="doc-chat-suggestions">
              <button onClick={() => onAsk("What is the net pay?")}>What is the net pay?</button>
              <button onClick={() => onAsk("Summarize this document")}>Summarize this</button>
              <button onClick={() => onAsk("What are the key dates?")}>What are the key dates?</button>
            </div>
          </div>
        )}
        {history.map((m, i) => (
          <div key={i} className="doc-chat-pair">
            {m.q && <div className="doc-chat-bubble user">{m.q}</div>}
            <div className="doc-chat-bubble bot">
              {m.a}
            </div>
          </div>
        ))}
        {submitting && (
          <div className="doc-chat-bubble bot loading">
            <Loader2 size={12} className="spin" /> thinking...
          </div>
        )}
        <div ref={bottomRef} />
      </div>
      <div className="doc-chat-input-row">
        <input
          className="nova-input"
          placeholder="Ask a question about the document..."
          value={q}
          onChange={(e) => setQ(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && submit()}
        />
        <button
          className={`nova-mic-btn ${localVoice.recording ? "recording" : ""}`}
          onClick={localVoice.toggleRecording}
          disabled={!localVoice.supported}
        >
          {localVoice.recording ? <MicOff size={14} /> : <Mic size={14} />}
        </button>
        <button className="nova-send-btn" onClick={submit} disabled={!q.trim() || submitting}>
          <Send size={14} />
        </button>
      </div>
    </>
  );
}
