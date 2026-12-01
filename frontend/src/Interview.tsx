import { useCallback, useEffect, useRef, useState } from "react";
import { api, type Application } from "./api/screening";

const API_BASE = "/api";

interface Evaluation {
  score: number;
  feedback: string;
  on_topic: boolean;
  red_flags: string[];
}

interface Turn {
  turn_number: number;
  topic: string;
  question: string;
  answer: string | null;
  evaluation: Evaluation | null;
}

interface Report {
  overall_score: number;
  summary: string;
  strengths: string[];
  gaps: string[];
  recommendation: string;
}

interface Snapshot {
  id: number;
  application_id: number;
  status: string;
  topics: string[];
  turns: Turn[];
  report: Report | null;
}

const sectionStyle = { border: "1px solid #ccc", borderRadius: 8, padding: "1rem", marginBottom: "1rem" };
const turnStyle = { margin: "0.5rem 0", padding: "0.5rem", background: "#f6f6f6", borderRadius: 6 };

export default function Interview() {
  const [applications, setApplications] = useState<Application[]>([]);
  const [snapshot, setSnapshot] = useState<Snapshot | null>(null);
  const [answer, setAnswer] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [recording, setRecording] = useState(false);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  useEffect(() => {
    api.listApplications().then(setApplications).catch((e: unknown) => setError(String(e)));
  }, []);

  const load = useCallback(async (id: number) => {
    setBusy(true);
    try {
      const res = await fetch(`${API_BASE}/interviews/${id}`);
      setSnapshot(await res.json());
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }, []);

  const start = async (applicationId: number) => {
    setBusy(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/applications/${applicationId}/interviews`, { method: "POST" });
      if (!res.ok) {
        const body = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(body.detail);
      }
      const start = await res.json();
      await load(start.id);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  const toggleRecording = async () => {
    if (recording) {
      recorderRef.current?.stop();
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      chunksRef.current = [];
      recorder.ondataavailable = (e) => chunksRef.current.push(e.data);
      recorder.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        setRecording(false);
        const blob = new Blob(chunksRef.current, { type: recorder.mimeType });
        await submitVoice(blob);
      };
      recorder.start();
      recorderRef.current = recorder;
      setRecording(true);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  };

  const submitVoice = async (blob: Blob) => {
    if (!snapshot) return;
    setBusy(true);
    setError(null);
    try {
      const form = new FormData();
      form.set("audio", blob, "answer.webm");
      const res = await fetch(`${API_BASE}/interviews/${snapshot.id}/voice-answer`, {
        method: "POST",
        body: form,
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(body.detail);
      }
      const body = await res.json();
      setSnapshot(body);
      setAnswer("");
      // Play the synthesized question back.
      if (body.question_audio?.audio_base64 && audioRef.current) {
        audioRef.current.src = `data:${body.question_audio.mimetype};base64,${body.question_audio.audio_base64}`;
        await audioRef.current.play().catch(() => undefined);
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  const submit = async () => {
    if (!snapshot || !answer.trim()) return;
    setBusy(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/interviews/${snapshot.id}/answer`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answer }),
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(body.detail);
      }
      setSnapshot(await res.json());
      setAnswer("");
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  const lastOpenQuestion = snapshot?.turns.filter((t) => !t.answer).at(-1);

  return (
    <div style={{ maxWidth: 860, margin: "0 auto" }}>
      {error && <p style={{ color: "#b91c1c" }}>{error}</p>}
      {busy && <p>Working…</p>}

      <section style={sectionStyle}>
        <h2 style={{ marginTop: 0 }}>Applications</h2>
        <ul>
          {applications.map((a) => (
            <li key={a.id}>
              App #{a.id} (candidate {a.candidate_id} → job {a.job_id})
              {a.resume_text ? "" : " — no resume"}
              <button style={{ margin: "0.25rem", padding: "0.3rem 0.6rem", cursor: "pointer" }} disabled={busy} onClick={() => start(a.id)}>
                Start interview
              </button>
              <button style={{ margin: "0.25rem", padding: "0.3rem 0.6rem", cursor: "pointer" }} disabled={busy} onClick={() => load(a.id)}>
                Load latest interview for app #{a.id}
              </button>
            </li>
          ))}
        </ul>
      </section>

      {snapshot && (
        <section style={sectionStyle}>
          <h2 style={{ marginTop: 0 }}>
            Interview #{snapshot.id} — {snapshot.status}
          </h2>
          <p>Topics: {snapshot.topics.join(" · ")}</p>
          {snapshot.turns.map((t) => (
            <div key={t.turn_number} style={turnStyle}>
              <strong>Turn {t.turn_number} — {t.topic}</strong>
              <p style={{ margin: "0.25rem 0" }}>Q: {t.question}</p>
              {t.answer && <p style={{ margin: "0.25rem 0" }}>A: {t.answer}</p>}
              {t.evaluation && (
                <p style={{ margin: "0.25rem 0", color: "#555" }}>
                  Score {t.evaluation.score}/10 · {t.evaluation.on_topic ? "on topic" : "OFF TOPIC"}
                  {t.evaluation.red_flags.length > 0 ? ` · flags: ${t.evaluation.red_flags.join("; ")}` : ""}
                </p>
              )}
            </div>
          ))}

          {snapshot.status === "awaiting_answer" && lastOpenQuestion && (
            <div>
              <textarea
                style={{ width: "100%", display: "block", border: "1px solid #ccc", borderRadius: 4, padding: "0.4rem" }}
                rows={3}
                placeholder="Type your answer…"
                value={answer}
                onChange={(e) => setAnswer(e.target.value)}
              />
              <button style={{ margin: "0.5rem 0.25rem", padding: "0.4rem 0.8rem", cursor: "pointer" }} disabled={busy || !answer.trim()} onClick={submit}>
                Submit answer
              </button>
              <button
                style={{
                  margin: "0.5rem 0.25rem",
                  padding: "0.4rem 0.8rem",
                  cursor: "pointer",
                  background: recording ? "#b91c1c" : undefined,
                  color: recording ? "#fff" : undefined,
                }}
                disabled={busy}
                onClick={toggleRecording}
              >
                {recording ? "■ Stop recording" : "🎤 Record answer"}
              </button>
              <audio ref={audioRef} style={{ display: "none" }} />
            </div>
          )}

          {snapshot.report && (
            <div style={{ border: "2px solid #16a34a", borderRadius: 8, padding: "1rem" }}>
              <h3 style={{ marginTop: 0 }}>
                Final report: {snapshot.report.overall_score}/100 — {snapshot.report.recommendation}
              </h3>
              <p>{snapshot.report.summary}</p>
              <p><strong>Strengths:</strong> {snapshot.report.strengths.join("; ")}</p>
              <p><strong>Gaps:</strong> {snapshot.report.gaps.join("; ")}</p>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
