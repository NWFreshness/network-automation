import { FormEvent, useState } from "react";
import { ApiClient } from "../api/client";
import { AutomationScript } from "../api/types";

type GenerateResponse = { provider: string; source: string };

export function AiScriptCreator({ client }: { client: ApiClient }) {
  const [prompt, setPrompt] = useState("");
  const [generated, setGenerated] = useState<GenerateResponse | null>(null);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState<string | null>(null);

  async function generate(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setStatus(null);
    setGenerated(null);
    setBusy(true);
    try {
      const response = await client.post<GenerateResponse>("/ai/generate-script", { prompt });
      setGenerated(response);
    } catch (generateError) {
      setError((generateError as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function save() {
    if (!generated || !name) {
      setError("Provide a name before saving.");
      return;
    }
    setError(null);
    try {
      await client.post<AutomationScript>("/scripts", {
        name,
        description: description || null,
        source: generated.source
      });
      setStatus(`Saved "${name}" to the script library.`);
      setGenerated(null);
      setPrompt("");
      setName("");
      setDescription("");
    } catch (saveError) {
      setError((saveError as Error).message);
    }
  }

  return (
    <section>
      <h2 data-eyebrow="03 — Drafting">AI script drafts</h2>

      <div className="card">
        <h3>Prompt <small>Provider + key configured in Settings</small></h3>
        <p>
          The generated draft must define{" "}
          <code style={{ color: "var(--amber)" }}>run(connection, device, variables, logger)</code>.
          Always review before saving.
        </p>
        <form onSubmit={generate}>
          <textarea
            placeholder={'e.g. "collect show version + show inventory and return as JSON"'}
            value={prompt}
            onChange={(event) => setPrompt(event.target.value)}
            rows={5}
            required
          />
          <div>
            <button type="submit" disabled={busy}>
              {busy ? "Generating..." : "Generate draft"}
            </button>
          </div>
        </form>
        {error && <p className="error">{error}</p>}
        {status && <p style={{ color: "var(--moss)", fontFamily: "var(--mono)", fontSize: 12 }}>{status}</p>}
      </div>

      {generated && (
        <div className="card">
          <h3>
            Draft preview
            <small>provider: {generated.provider}</small>
          </h3>
          <pre>{generated.source}</pre>
          <div className="inline-form">
            <input placeholder="Script name" value={name} onChange={(event) => setName(event.target.value)} />
            <input placeholder="Description (optional)" value={description} onChange={(event) => setDescription(event.target.value)} />
            <button type="button" onClick={save}>Save to library</button>
          </div>
        </div>
      )}
    </section>
  );
}
