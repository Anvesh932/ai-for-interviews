import { useEffect, useState } from "react";
import { fetchHealth, fetchReadiness, type Readiness } from "./api/health";

type State = { health: string | null; readiness: Readiness | null; error: string | null };

export default function App() {
  const [state, setState] = useState<State>({ health: null, readiness: null, error: null });

  useEffect(() => {
    Promise.all([fetchHealth(), fetchReadiness()])
      .then(([health, readiness]) => setState({ health: health.status, readiness, error: null }))
      .catch((err: unknown) =>
        setState({ health: null, readiness: null, error: err instanceof Error ? err.message : String(err) }),
      );
  }, []);

  return (
    <main style={{ fontFamily: "system-ui, sans-serif", maxWidth: 640, margin: "4rem auto", padding: "0 1rem" }}>
      <h1>ai-for-interviews</h1>
      <p>AI-powered HR screening platform. Bootstrap skeleton.</p>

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
    </main>
  );
}
