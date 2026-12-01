import { useEffect, useState } from "react";
import { fetchHealth, fetchReadiness, type Readiness } from "./api/health";
import Interview from "./Interview";
import Screening from "./Screening";

type State = { health: string | null; readiness: Readiness | null; error: string | null };

function PlatformStatus() {
  const [state, setState] = useState<State>({ health: null, readiness: null, error: null });

  useEffect(() => {
    Promise.all([fetchHealth(), fetchReadiness()])
      .then(([health, readiness]) => setState({ health: health.status, readiness, error: null }))
      .catch((err: unknown) =>
        setState({ health: null, readiness: null, error: err instanceof Error ? err.message : String(err) }),
      );
  }, []);

  return (
    <section style={{ border: "1px solid #ccc", borderRadius: 8, padding: "1rem" }}>
      <h2 style={{ marginTop: 0 }}>Platform status</h2>
      {state.error ? (
        <p style={{ color: "#b91c1c" }}>Backend unreachable: {state.error}</p>
      ) : (
        <ul>
          <li>Backend health: <strong>{state.health}</strong></li>
          <li>MySQL: <strong>{state.readiness?.checks.mysql}</strong></li>
          <li>ChromaDB: <strong>{state.readiness?.checks.chroma}</strong></li>
          <li>Overall: <strong>{state.readiness?.status}</strong> ({state.readiness?.checked_in_ms}ms)</li>
        </ul>
      )}
    </section>
  );
}

export default function App() {
  const [tab, setTab] = useState<"status" | "screening" | "interview">("screening");

  return (
    <main style={{ fontFamily: "system-ui, sans-serif", maxWidth: 900, margin: "3rem auto", padding: "0 1rem" }}>
      <h1>ai-for-interviews</h1>
      <p>AI-powered HR screening platform.</p>

      <nav style={{ marginBottom: "1.5rem" }}>
        <button onClick={() => setTab("screening")} style={{ padding: "0.4rem 1rem", cursor: "pointer", fontWeight: tab === "screening" ? 700 : 400 }}>
          Screening
        </button>
        <button onClick={() => setTab("interview")} style={{ padding: "0.4rem 1rem", cursor: "pointer", fontWeight: tab === "interview" ? 700 : 400 }}>
          Interview
        </button>
        <button onClick={() => setTab("status")} style={{ padding: "0.4rem 1rem", cursor: "pointer", fontWeight: tab === "status" ? 700 : 400 }}>
          Platform status
        </button>
      </nav>

      {tab === "status" ? <PlatformStatus /> : tab === "interview" ? <Interview /> : <Screening />}
    </main>
  );
}
