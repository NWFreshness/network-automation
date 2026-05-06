import { FormEvent, useEffect, useRef, useState } from "react";
import { ApiClient } from "../api/client";
import { AutomationScript, DeviceRunResult, ScriptRun, SwitchDevice } from "../api/types";

type Mode = "all" | "selected";

const STATUS_CLASS: Record<string, string> = {
  pending: "pending",
  queued: "queued",
  running: "running",
  success: "success",
  failed: "failed",
  completed: "success"
};

function statusClass(status: string): string {
  return `status ${STATUS_CLASS[status] ?? "pending"}`;
}

export function RunLauncher({ client }: { client: ApiClient }) {
  const [scripts, setScripts] = useState<AutomationScript[]>([]);
  const [switches, setSwitches] = useState<SwitchDevice[]>([]);
  const [scriptId, setScriptId] = useState<number | "">("");
  const [mode, setMode] = useState<Mode>("all");
  const [selectedSwitchIds, setSelectedSwitchIds] = useState<number[]>([]);
  const [concurrency, setConcurrency] = useState(3);
  const [variablesText, setVariablesText] = useState("");
  const [run, setRun] = useState<ScriptRun | null>(null);
  const [events, setEvents] = useState<string[]>([]);
  const [results, setResults] = useState<DeviceRunResult[]>([]);
  const [error, setError] = useState<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    void (async () => {
      setScripts(await client.get<AutomationScript[]>("/scripts"));
      setSwitches(await client.get<SwitchDevice[]>("/inventory/switches"));
    })();
  }, [client]);

  useEffect(() => () => abortRef.current?.abort(), []);

  function toggleSwitch(id: number) {
    setSelectedSwitchIds((prev) =>
      prev.includes(id) ? prev.filter((value) => value !== id) : [...prev, id]
    );
  }

  function parseVariables(): Record<string, string> {
    const trimmed = variablesText.trim();
    if (!trimmed) return {};
    const parsed = JSON.parse(trimmed);
    if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
      throw new Error("Variables must be a JSON object");
    }
    return parsed as Record<string, string>;
  }

  async function streamRun(runId: number) {
    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;
    const token = localStorage.getItem("token");
    const response = await fetch(`/runs/${runId}/events`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      signal: controller.signal
    });
    if (!response.body) return;
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop() ?? "";
      for (const line of lines) {
        if (line.startsWith("data: ")) {
          const message = line.slice(6);
          setEvents((prev) => [...prev, message]);
          setResults(await client.get<DeviceRunResult[]>(`/runs/${runId}/results`));
          if (message === "Run completed" || message.startsWith("Run failed")) {
            controller.abort();
            return;
          }
        }
      }
    }
  }

  async function launch(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setEvents([]);
    setResults([]);
    if (scriptId === "") {
      setError("Select a script.");
      return;
    }
    let variables: Record<string, string>;
    try {
      variables = parseVariables();
    } catch (parseError) {
      setError((parseError as Error).message);
      return;
    }
    try {
      const created = await client.post<ScriptRun>("/runs", {
        script_id: scriptId,
        concurrency,
        all_enabled: mode === "all",
        switch_ids: mode === "selected" ? selectedSwitchIds : [],
        variables
      });
      setRun(created);
      void streamRun(created.id);
    } catch (launchError) {
      setError((launchError as Error).message);
    }
  }

  return (
    <section>
      <h2 data-eyebrow="04 — Execution">Launch run</h2>

      <div className="card">
        <h3>Configuration <small>{switches.length} switches available</small></h3>
        <form onSubmit={launch}>
          <div className="inline-form">
            <select value={scriptId} onChange={(event) => setScriptId(Number(event.target.value))} required>
              <option value="">Select script</option>
              {scripts.map((script) => (
                <option key={script.id} value={script.id}>{script.name}</option>
              ))}
            </select>
            <label>
              Concurrency
              <input
                type="number"
                min={1}
                max={25}
                value={concurrency}
                onChange={(event) => setConcurrency(Number(event.target.value))}
              />
            </label>
          </div>
          <div className="inline-form">
            <label className="radio">
              <input type="radio" checked={mode === "all"} onChange={() => setMode("all")} />
              All enabled switches
            </label>
            <label className="radio">
              <input type="radio" checked={mode === "selected"} onChange={() => setMode("selected")} />
              Pick switches
            </label>
          </div>
          {mode === "selected" && (
            <div className="switch-picker">
              {switches.map((item) => (
                <label key={item.id}>
                  <input
                    type="checkbox"
                    checked={selectedSwitchIds.includes(item.id)}
                    onChange={() => toggleSwitch(item.id)}
                  />
                  <span>{item.name} <span style={{ color: "var(--ink-faint)", fontFamily: "var(--mono)", fontSize: 11 }}>· {item.host}</span></span>
                </label>
              ))}
            </div>
          )}
          <textarea
            placeholder='Variables JSON, e.g. {"vlan": "10"}'
            value={variablesText}
            onChange={(event) => setVariablesText(event.target.value)}
            rows={3}
          />
          <div>
            <button type="submit">Launch run</button>
          </div>
        </form>
        {error && <p className="error">{error}</p>}
      </div>

      {run && (
        <div className="card">
          <h3>
            Run #{String(run.id).padStart(4, "0")}
            <small>{events.length} events</small>
          </h3>
          <ul className="event-log">
            {events.length === 0 && <li style={{ color: "var(--ink-faint)" }}>Waiting for events…</li>}
            {events.map((message, index) => <li key={index}>{message}</li>)}
          </ul>
          <table>
            <thead>
              <tr>
                <th>Switch</th>
                <th>Status</th>
                <th>Output</th>
              </tr>
            </thead>
            <tbody>
              {results.map((result) => {
                const switchInfo = switches.find((item) => item.id === result.switch_id);
                return (
                  <tr key={result.id}>
                    <td className="mono">{switchInfo?.name ?? `#${result.switch_id}`}</td>
                    <td><span className={statusClass(result.status)}>{result.status}</span></td>
                    <td><pre>{result.error ?? result.output ?? ""}</pre></td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
