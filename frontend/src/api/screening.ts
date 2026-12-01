import { API_BASE } from "./health";

export interface Job {
  id: number;
  title: string;
  description: string;
  created_at: string;
}

export interface Candidate {
  id: number;
  name: string;
  email: string | null;
  phone: string | null;
  created_at: string;
}

export interface ParsedResume {
  name: string | null;
  email: string | null;
  phone: string | null;
  skills: string[];
  experience: { title: string | null; company: string | null; summary: string | null }[];
  education: { degree: string | null; institution: string | null; year: string | null }[];
}

export interface Application {
  id: number;
  candidate_id: number;
  job_id: number;
  resume_filename: string | null;
  resume_text: string | null;
  parsed: ParsedResume | null;
  parsed_at: string | null;
  created_at: string;
}

export interface Score {
  id: number;
  application_id: number;
  run_number: number;
  overall_score: number;
  criteria: { skills_match: number; experience_relevance: number; education_fit: number };
  strengths: string[];
  gaps: string[];
  recommendation: "strong_match" | "match" | "weak_match" | "no_match";
  model_used: string;
  created_at: string;
}

async function jsonOrThrow<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(body.detail ?? `request failed (${res.status})`);
  }
  return res.json();
}

export const api = {
  createJob: (title: string, description: string) =>
    fetch(`${API_BASE}/jobs`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, description }),
    }).then(jsonOrThrow<Job>),

  listJobs: () => fetch(`${API_BASE}/jobs`).then(jsonOrThrow<Job[]>),

  createCandidate: (name: string, email: string, phone: string) =>
    fetch(`${API_BASE}/candidates`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email: email || null, phone: phone || null }),
    }).then(jsonOrThrow<Candidate>),

  listCandidates: () => fetch(`${API_BASE}/candidates`).then(jsonOrThrow<Candidate[]>),

  createApplication: (candidateId: number, jobId: number, resume: File | null) => {
    const form = new FormData();
    form.set("candidate_id", String(candidateId));
    form.set("job_id", String(jobId));
    if (resume) form.set("resume", resume);
    return fetch(`${API_BASE}/applications`, { method: "POST", body: form }).then(jsonOrThrow<Application>);
  },

  listApplications: () => fetch(`${API_BASE}/applications`).then(jsonOrThrow<Application[]>),

  scoreApplication: (applicationId: number) =>
    fetch(`${API_BASE}/applications/${applicationId}/score`, { method: "POST" }).then(jsonOrThrow<Score>),

  listScores: (applicationId: number) =>
    fetch(`${API_BASE}/applications/${applicationId}/scores`).then(jsonOrThrow<Score[]>),
};
