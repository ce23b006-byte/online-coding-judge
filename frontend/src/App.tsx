import { useEffect, useState } from "react";

const API = "http://127.0.0.1:8000";

type Problem = {
  id: number; title: string; description: string;
  difficulty: string; starter_code: string;
};

type Submission = {
  id: number; problem_id: number; language: string;
  status: string; execution_time_ms: number | null; created_at: string;
};

export default function App() {
  const [problems, setProblems] = useState<Problem[]>([]);
  const [selected, setSelected] = useState<Problem | null>(null);
  const [code, setCode] = useState("");
  const [language, setLanguage] = useState("python");
  const [token, setToken] = useState(localStorage.getItem("token") || "");
  const [message, setMessage] = useState("");
  const [submissions, setSubmissions] = useState<Submission[]>([]);

  useEffect(() => {
    fetch(`${API}/problems/`).then(r => r.json()).then(setProblems);
  }, []);

  async function loginDemo() {
    const username = prompt("Username") || "";
    const password = prompt("Password") || "";
    const r = await fetch(`${API}/auth/login`, {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({username, password})
    });
    const data = await r.json();
    if (r.ok) {
      localStorage.setItem("token", data.access_token);
      setToken(data.access_token);
      setMessage("Logged in");
    } else setMessage(data.detail || "Login failed");
  }

  async function submit() {
    if (!selected || !token) return setMessage("Login first.");
    setMessage("Running...");
    const r = await fetch(`${API}/submissions/`, {
      method: "POST",
      headers: {"Content-Type": "application/json", Authorization: `Bearer ${token}`},
      body: JSON.stringify({problem_id: selected.id, language, source_code: code})
    });
    const data = await r.json();
    setMessage(r.ok ? `${data.status} — ${data.execution_time_ms ?? 0} ms` : (data.detail || "Submission failed"));
    loadSubmissions();
  }

  async function loadSubmissions() {
    if (!token) return;
    const r = await fetch(`${API}/submissions/mine`, {
      headers: {Authorization: `Bearer ${token}`}
    });
    if (r.ok) setSubmissions(await r.json());
  }

  return (
    <main className="page">
      <header>
        <h1>Code Judge</h1>
        <button onClick={loginDemo}>{token ? "Logged in" : "Login"}</button>
      </header>

      <section className="layout">
        <aside>
          <h2>Problems</h2>
          {problems.map(p => (
            <button className="problem" key={p.id} onClick={() => {
              setSelected(p); setCode(p.starter_code);
            }}>
              <b>{p.title}</b><span>{p.difficulty}</span>
            </button>
          ))}
        </aside>

        <section className="editor">
          {selected ? <>
            <h2>{selected.title}</h2>
            <p>{selected.description}</p>
            <div className="toolbar">
              <select value={language} onChange={e => setLanguage(e.target.value)}>
                <option value="python">Python</option>
                <option value="cpp">C++</option>
              </select>
              <button onClick={submit}>Submit</button>
            </div>
            <textarea value={code} onChange={e => setCode(e.target.value)} />
            <div className="result">{message}</div>
          </> : <p>Select a problem.</p>}

          <h2>My submissions</h2>
          <button onClick={loadSubmissions}>Refresh</button>
          <ul>
            {submissions.map(s => (
              <li key={s.id}>{s.status} — {s.language} — {s.execution_time_ms ?? "-"} ms</li>
            ))}
          </ul>
        </section>
      </section>
    </main>
  );
}
