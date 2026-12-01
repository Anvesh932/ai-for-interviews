import { useCallback, useEffect, useState } from "react";
import { api, type Application, type Candidate, type Job, type Score } from "./api/screening";

const sectionStyle = { border: "1px solid #ccc", borderRadius: 8, padding: "1rem", marginBottom: "1rem" };
const inputStyle = { margin: "0.25rem", padding: "0.4rem", border: "1px solid #ccc", borderRadius: 4 };
const buttonStyle = { margin: "0.25rem", padding: "0.4rem 0.8rem", cursor: "pointer" };

export default function Screening() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [applications, setApplications] = useState<Application[]>([]);
  const [scores, setScores] = useState<Record<number, Score[]>>({});
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  // forms
  const [jobTitle, setJobTitle] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [candidateName, setCandidateName] = useState("");
  const [candidateEmail, setCandidateEmail] = useState("");
  const [candidatePhone, setCandidatePhone] = useState("");
  const [selectedCandidate, setSelectedCandidate] = useState("");
  const [selectedJob, setSelectedJob] = useState("");
  const [resumeFile, setResumeFile] = useState<File | null>(null);

  const refresh = useCallback(async () => {
    try {
      const [j, c, a] = await Promise.all([api.listJobs(), api.listCandidates(), api.listApplications()]);
      setJobs(j);
      setCandidates(c);
      setApplications(a);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const run = async (fn: () => Promise<unknown>, successMessage: string) => {
    setBusy(true);
    setError(null);
    try {
      await fn();
      await refresh();
    } catch (err) {
      setError(`${successMessage}: ${err instanceof Error ? err.message : String(err)}`);
    } finally {
      setBusy(false);
    }
  };

  const scoreApp = async (applicationId: number) => {
    await run(async () => {
      await api.scoreApplication(applicationId);
      const history = await api.listScores(applicationId);
      setScores((prev) => ({ ...prev, [applicationId]: history }));
    }, "Scoring failed");
  };

  const viewScores = async (applicationId: number) => {
    await run(async () => {
      const history = await api.listScores(applicationId);
      setScores((prev) => ({ ...prev, [applicationId]: history }));
    }, "Loading scores failed");
  };

  return (
    <div style={{ maxWidth: 860, margin: "0 auto" }}>
      {error && <p style={{ color: "#b91c1c" }}>{error}</p>}
      {busy && <p>Working…</p>}

      <section style={sectionStyle}>
        <h2 style={{ marginTop: 0 }}>1. Create a job</h2>
        <input style={inputStyle} placeholder="Job title" value={jobTitle} onChange={(e) => setJobTitle(e.target.value)} />
        <textarea
          style={{ ...inputStyle, width: "100%", display: "block" }}
          rows={3}
          placeholder="Job description"
          value={jobDescription}
          onChange={(e) => setJobDescription(e.target.value)}
        />
        <button style={buttonStyle} disabled={busy || !jobTitle || !jobDescription}
          onClick={() => run(async () => { await api.createJob(jobTitle, jobDescription); setJobTitle(""); setJobDescription(""); }, "Job creation failed")}>
          Create job
        </button>
        <ul>{jobs.map((j) => <li key={j.id}>#{j.id} — {j.title}</li>)}</ul>
      </section>

      <section style={sectionStyle}>
        <h2 style={{ marginTop: 0 }}>2. Create a candidate</h2>
        <input style={inputStyle} placeholder="Name" value={candidateName} onChange={(e) => setCandidateName(e.target.value)} />
        <input style={inputStyle} placeholder="Email (optional)" value={candidateEmail} onChange={(e) => setCandidateEmail(e.target.value)} />
        <input style={inputStyle} placeholder="Phone (optional)" value={candidatePhone} onChange={(e) => setCandidatePhone(e.target.value)} />
        <button style={buttonStyle} disabled={busy || !candidateName}
          onClick={() => run(async () => { await api.createCandidate(candidateName, candidateEmail, candidatePhone); setCandidateName(""); setCandidateEmail(""); setCandidatePhone(""); }, "Candidate creation failed")}>
          Create candidate
        </button>
        <ul>{candidates.map((c) => <li key={c.id}>#{c.id} — {c.name}</li>)}</ul>
      </section>

      <section style={sectionStyle}>
        <h2 style={{ marginTop: 0 }}>3. Upload a resume (application)</h2>
        <select style={inputStyle} value={selectedCandidate} onChange={(e) => setSelectedCandidate(e.target.value)}>
          <option value="">Select candidate…</option>
          {candidates.map((c) => <option key={c.id} value={c.id}>#{c.id} {c.name}</option>)}
        </select>
        <select style={inputStyle} value={selectedJob} onChange={(e) => setSelectedJob(e.target.value)}>
          <option value="">Select job…</option>
          {jobs.map((j) => <option key={j.id} value={j.id}>#{j.id} {j.title}</option>)}
        </select>
        <input style={inputStyle} type="file" accept=".pdf,.txt" onChange={(e) => setResumeFile(e.target.files?.[0] ?? null)} />
        <button style={buttonStyle} disabled={busy || !selectedCandidate || !selectedJob || !resumeFile}
          onClick={() => run(async () => {
            await api.createApplication(Number(selectedCandidate), Number(selectedJob), resumeFile);
            setResumeFile(null);
          }, "Upload failed")}>
          Upload resume
        </button>
        <ul>
          {applications.map((a) => (
            <li key={a.id}>
              App #{a.id}: candidate {a.candidate_id} → job {a.job_id}
              {a.resume_filename ? ` (${a.resume_filename})` : " (no resume)"}
              {a.parsed ? ` — parsed ${a.parsed.skills.length} skills` : a.resume_text ? " — text only (AI key missing)" : ""}
              <button style={buttonStyle} onClick={() => scoreApp(a.id)} disabled={busy}>Score</button>
              <button style={buttonStyle} onClick={() => viewScores(a.id)} disabled={busy}>View scores</button>
              {scores[a.id]?.map((s) => (
                <div key={s.id} style={{ margin: "0.5rem 0", padding: "0.5rem", background: "#f6f6f6", borderRadius: 6 }}>
                  <strong>Run {s.run_number}: {s.overall_score}/100 — {s.recommendation}</strong> <em>({s.model_used})</em>
                  <div>skills {s.criteria.skills_match} · experience {s.criteria.experience_relevance} · education {s.criteria.education_fit}</div>
                  {s.strengths.length > 0 && <div>+: {s.strengths.join("; ")}</div>}
                  {s.gaps.length > 0 && <div>−: {s.gaps.join("; ")}</div>}
                </div>
              ))}
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
