import { useEffect, useRef, useState } from "react";

export function useVoice({ onTranscript } = {}) {
  const [recording, setRecording] = useState(false);
  const [ttsEnabled, setTtsEnabled] = useState(false);
  const [supported, setSupported] = useState(true);
  const recRef = useRef(null);

  useEffect(() => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) { setSupported(false); return; }

    const rec = new SR();
    rec.continuous = false;
    rec.interimResults = false;
    rec.lang = "en-US";

    rec.onresult = (e) => {
      const spoken = e.results[0][0].transcript;
      setRecording(false);
      onTranscript && onTranscript(spoken);
    };
    rec.onerror = (e) => {
      if (e.error !== "aborted") console.error("Mic error:", e);
      setRecording(false);
    };
    rec.onend = () => setRecording(false);

    recRef.current = rec;
  }, [onTranscript]);

  const toggleRecording = () => {
    if (!recRef.current) {
      alert("Voice input not supported on this browser.");
      return;
    }
    try {
      recRef.current.abort();
      if (recording) { setRecording(false); return; }
      recRef.current.start();
      setRecording(true);
    } catch {
      setRecording(false);
    }
  };

  const speak = (msg) => {
    if (!ttsEnabled || !msg || !window.speechSynthesis) return;
    const u = new SpeechSynthesisUtterance(msg);
    u.rate = 1;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(u);
  };

  return { recording, toggleRecording, ttsEnabled, setTtsEnabled, speak, supported };
}
