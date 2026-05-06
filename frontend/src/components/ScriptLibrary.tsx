import { ChangeEvent, FormEvent, useEffect, useState } from "react";
import { ApiClient } from "../api/client";
import { AutomationScript } from "../api/types";

export function ScriptLibrary({ client }: { client: ApiClient }) {
  const [scripts, setScripts] = useState<AutomationScript[]>([]);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [source, setSource] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState<string | null>(null);

  async function load() {
    setScripts(await client.get<AutomationScript[]>("/scripts"));
  }

  useEffect(() => { void load(); }, []);

  async function handleFile(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    const text = await file.text();
    setSource(text);
    if (!name) setName(file.name.replace(/\.py$/i, ""));
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setStatus(null);
    try {
      await client.post<AutomationScript>("/scripts", {
        name,
        description: description || null,
        source
      });
      setStatus("Script saved to library.");
      setName("");
      setDescription("");
      setSource("");
      await load();
    } catch (saveError) {
      setError((saveError as Error).message);
    }
  }

  return (
    <section>
      <h2 data-eyebrow="02 — Library">Automation scripts</h2>

      <div className="card">
        <h3>New script <small>Upload or paste source</small></h3>
        <form onSubmit={submit}>
          <div className="inline-form">
            <input placeholder="Script name" value={name} onChange={(event) => setName(event.target.value)} required />
            <input placeholder="Description (optional)" value={description} onChange={(event) => setDescription(event.target.value)} />
          </div>
          <label>
            Upload .py file
            <input type="file" accept=".py,text/x-python" onChange={handleFile} />
          </label>
          <textarea
            placeholder={"# Python source. Must define:\n# def run(connection, device, variables, logger): ..."}
            value={source}
            onChange={(event) => setSource(event.target.value)}
            rows={14}
            required
          />
          <div>
            <button type="submit">Save script</button>
          </div>
        </form>
        {error && <p className="error">{error}</p>}
        {status && <p style={{ color: "var(--moss)", fontFamily: "var(--mono)", fontSize: 12 }}>{status}</p>}
      </div>

      <div className="card">
        <h3>Saved scripts <small>{scripts.length} entries</small></h3>
        <table>
          <thead>
            <tr>
              <th style={{ width: 60 }}>ID</th>
              <th>Name</th>
              <th>Description</th>
              <th>Created</th>
            </tr>
          </thead>
          <tbody>
            {scripts.length === 0 && (
              <tr><td colSpan={4} style={{ color: "var(--ink-faint)", fontStyle: "italic" }}>Library empty.</td></tr>
            )}
            {scripts.map((script) => (
              <tr key={script.id}>
                <td className="mono" style={{ color: "var(--ink-faint)" }}>#{String(script.id).padStart(3, "0")}</td>
                <td>{script.name}</td>
                <td style={{ color: "var(--ink-dim)" }}>{script.description ?? "—"}</td>
                <td className="mono" style={{ color: "var(--ink-faint)" }}>
                  {new Date(script.created_at).toLocaleString()}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
