import { useCallback, useState } from "react";
import { callAI, askDocumentFollowup } from "../../api/nova";
import { guessAgentFromPrompt, STAGES } from "./constants";

const FRESH = STAGES.map(() => "pending");

/**
 * Nova session state-machine.
 *
 * Steps: idle | form | picker | processing | presented | done | error
 *
 * IMPORTANT: errors are checked FIRST in the response handler so a stray
 * 'complete' path can never paint a fake green tick after a failure.
 */
export function useNovaSession({ speak } = {}) {
  const [step, setStep] = useState("idle");
  const [currentAgent, setCurrentAgent] = useState(null);
  const [stageStatuses, setStageStatuses] = useState(FRESH);

  const [form, setForm] = useState({});
  const [formMeta, setFormMeta] = useState({});

  const [picker, setPicker] = useState(null);
  const [presented, setPresented] = useState(null);
  const [docHistory, setDocHistory] = useState([]);

  const [resultMessage, setResultMessage] = useState("");
  const [violations, setViolations] = useState([]);
  const [trace, setTrace] = useState([]);
  const [submitting, setSubmitting] = useState(false);

  const handleResponse = useCallback((res) => {
    if (res.agent) setCurrentAgent(res.agent);
    if (res.trace) setTrace(res.trace);

    if (res.status === "error") {
      const ss = (res.steps || []).map((s) => s.status);
      setStageStatuses([...ss, ...FRESH].slice(0, 4));
      setResultMessage(res.message || "Something went wrong");
      setViolations(res.violations || []);
      setStep("error");
      speak && speak("Sorry, something went wrong");
      return;
    }

    if (res.status === "form") {
      setForm({ ...(res.prefilled_data || {}) });
      setFormMeta({
        catalogues:     res.catalogues,
        field_options:  res.field_options,
        allowed_dates:  res.allowed_dates,
        active_fields:  res.active_fields,
        message:        res.message,
        missing:        res.missing || [],
        violations:     res.violations || [],
        locations:      res.locations || null,
      });
      setStep("form");
      return;
    }

    if (res.status === "picker") {
      setPicker({
        picker_type: res.picker_type,
        doc_type:    res.doc_type,
        year:        res.year || null,
        options:     res.options || [],
        message:     res.message || "Select an option:",
      });
      setStep("picker");
      return;
    }

    if (res.status === "processing") {
      const ss = (res.steps || []).map((s) => s.status);
      setStageStatuses([...ss, ...FRESH].slice(0, 4));
      setStep("processing");
      return;
    }

    if (res.status === "complete") {
      // Trust the backend's per-stage statuses. If any stage came back
      // 'failed', this is NOT a success - show the failure, not a green tick.
      const backendSteps = (res.steps || []).map((s) => s.status);
      const anyFailed = backendSteps.includes("failed");
      const validatorFailed = res.validated === false || res.valid === false;

      if (anyFailed || validatorFailed) {
        const ss = backendSteps.length
          ? [...backendSteps, ...FRESH].slice(0, 4)
          : ["done", "done", "failed", "pending"];
        setStageStatuses(ss);
        setResultMessage(
          res.message ||
          (res.validation_reason ? `Validation failed: ${res.validation_reason}` : "Validation failed")
        );
        setViolations(res.violations || []);
        setStep("error");
        speak && speak("Validation failed, rolling back");
        return;
      }

      if (res.presented) {
        const ss = backendSteps.length ? [...backendSteps, ...FRESH].slice(0, 4) : ["done","done","done","done"];
        setStageStatuses(ss);
        setPresented(res.presented);
        const ans = res.answer || "";
        if (ans) setDocHistory((h) => [...h, { q: "", a: ans }]);
        setStep("presented");
        speak && speak(res.message || "Here is your document");
        return;
      }

      const ss = backendSteps.length ? [...backendSteps, ...FRESH].slice(0, 4) : ["done","done","done","done"];
      setStageStatuses(ss);
      setResultMessage(res.message || "Done");
      setStep("done");
      speak && speak(res.message || "Task completed successfully");
      return;
    }

    setResultMessage(res.message || "Not sure what to do with that.");
    setStep("error");
  }, [speak]);

  const start = useCallback(async (text) => {
    const t = (text || "").trim();
    if (!t) return;
    const guess = guessAgentFromPrompt(t);
    setCurrentAgent(guess);
    setStageStatuses(["running", "pending", "pending", "pending"]);
    setStep("processing");
    try {
      const res = await callAI(guess, { message: t });
      handleResponse(res);
    } catch (e) {
      const msg = e?.response?.data?.error || e?.response?.data?.message || "Couldn't reach the server.";
      setStageStatuses(["failed", "pending", "pending", "pending"]);
      setResultMessage(msg);
      setStep("error");
    }
  }, [handleResponse]);

  const submitForm = useCallback(async (extra = {}) => {
    if (!currentAgent) return;
    setSubmitting(true);
    setStageStatuses(["done", "running", "pending", "pending"]);
    setStep("processing");
    try {
      const res = await callAI(currentAgent, {
        message: { ...form, ...extra, _agent: currentAgent },
      });
      handleResponse(res);
    } catch (e) {
      const msg = e?.response?.data?.error || e?.response?.data?.message || "Something went wrong.";
      setStageStatuses(["done", "failed", "pending", "pending"]);
      setResultMessage(msg);
      setStep("error");
    } finally {
      setSubmitting(false);
    }
  }, [currentAgent, form, handleResponse]);

  const pickOption = useCallback(async (value) => {
    if (!picker) return;
    const msg = { _agent: "DOCUMENTS_AGENT", doc_type: picker.doc_type };
    if (picker.picker_type === "year")  msg.year  = value;
    if (picker.picker_type === "month") { msg.year = picker.year; msg.month = value; }
    setStageStatuses(["done", "running", "pending", "pending"]);
    setStep("processing");
    try {
      const res = await callAI("DOCUMENTS_AGENT", { message: msg });
      handleResponse(res);
    } catch (e) {
      setResultMessage(e?.response?.data?.error || "Something went wrong.");
      setStageStatuses(["done", "failed", "pending", "pending"]);
      setStep("error");
    }
  }, [picker, handleResponse]);

  const askFollowup = useCallback(async (question) => {
    if (!presented || !question.trim()) return;
    setSubmitting(true);
    try {
      const res = await askDocumentFollowup({
        doc_type: presented.doc_type,
        question: question.trim(),
        year:     presented.year,
        month:    presented.month,
      });
      const ans = res.answer || "(no answer found in this document)";
      setDocHistory((h) => [...h, { q: question.trim(), a: ans }]);
    } catch (e) {
      setDocHistory((h) => [...h, {
        q: question.trim(),
        a: "Couldn't reach the assistant. Please try again.",
      }]);
    } finally {
      setSubmitting(false);
    }
  }, [presented]);

  const reset = useCallback(() => {
    setStep("idle");
    setCurrentAgent(null);
    setStageStatuses(FRESH);
    setForm({}); setFormMeta({});
    setPicker(null); setPresented(null); setDocHistory([]);
    setResultMessage(""); setViolations([]); setTrace([]);
  }, []);

  return {
    step, currentAgent, stageStatuses,
    form, setForm, formMeta,
    picker, presented, docHistory,
    resultMessage, violations, trace, submitting,
    start, submitForm, pickOption, askFollowup, reset,
  };
}
