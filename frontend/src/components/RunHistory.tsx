import { useEffect, useState } from "react";
import { ApiClient } from "../api/client";
import { DeviceRunResult, ScriptRun } from "../api/types";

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

export function RunHistory({ client }: { client: ApiClient }) {
  const [runs, setRuns] = useState<ScriptRun[]>([]);
  const [selected, setSelected] = useState<ScriptRun | null>(null);
  const [results, setResults] = useState<DeviceRunResult[]>([]);

  useEffect(() => {
    void (async () => {
      setRuns(await client.get<ScriptRun[]>("/runs"));
    })();
  }, [client]);

  async function openRun(run: ScriptRun) {
    setSelected(run);
    setResults(await client.get<DeviceRunResult[]>(`/runs/${run.id}/results`));
  }

  return (
    <section>
      <h2 data-eyebrow="05 — Archive">Run history</h2>

      <div className="card">
        <h3>Past runs <small>{runs.length} entries</small></h3>
        <table>
          <thead>
            <tr>
              <th style={{ width: 80 }}>ID</th>
              <th>Status</th>
              <th>Started</th>
              <th>Ended</th>
              <th style={{ width: 100 }}></th>
            </tr>
          </thead>
          <tbody>
            {runs.length === 0 && (
              <tr><td colSpan={5} style={{ color: "var(--ink-faint)", fontStyle: "italic" }}>No runs yet — launch one from the Run tab.</td></tr>
            )}
            {runs.map((run) => (
              <tr key={run.id}>
                <td className="mono" style={{ color: "var(--ink-faint)" }}>#{String(run.id).padStart(4, "0")}</td>
                <td><span className={statusClass(run.status)}>{run.status}</span></td>
                <td className="mono" style={{ color: "var(--ink-dim)" }}>{new Date(run.started_at).toLocaleString()}</td>
                <td className="mono" style={{ color: "var(--ink-dim)" }}>{run.ended_at ? new Date(run.ended_at).toLocaleString() : "—"}</td>
                <td><button className="ghost" onClick={() => openRun(run)}>Inspect</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {selected && (
        <div className="card">
          <h3>Run #{String(selected.id).padStart(4, "0")} <small>{results.length} devices</small></h3>
          <table>
            <thead>
              <tr>
                <th>Switch</th>
                <th>Status</th>
                <th>Output</th>
              </tr>
            </thead>
            <tbody>
              {results.map((result) => (
                <tr key={result.id}>
                  <td className="mono">#{result.switch_id}</td>
                  <td><span className={statusClass(result.status)}>{result.status}</span></td>
                  <td><pre>{result.error ?? result.output ?? ""}</pre></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
