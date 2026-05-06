import { FormEvent, useState } from "react";
import { ApiClient } from "../api/client";

export function Settings({ client }: { client: ApiClient }) {
  const [tacacsUsername, setTacacsUsername] = useState("");
  const [tacacsPassword, setTacacsPassword] = useState("");
  const [selectedAiProvider, setSelectedAiProvider] = useState("openai");
  const [openaiApiKey, setOpenaiApiKey] = useState("");
  const [deepseekApiKey, setDeepseekApiKey] = useState("");
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setSaved(false);
    try {
      await client.put("/settings", {
        tacacs_username: tacacsUsername,
        tacacs_password: tacacsPassword,
        selected_ai_provider: selectedAiProvider,
        openai_api_key: openaiApiKey,
        deepseek_api_key: deepseekApiKey
      });
      setSaved(true);
    } catch (saveError) {
      setError((saveError as Error).message);
    }
  }

  return (
    <section>
      <h2 data-eyebrow="06 — Account">Operator settings</h2>

      <div className="card">
        <h3>Credentials & providers <small>Encrypted at rest</small></h3>
        <p>
          TACACS credentials are required before any run. AI keys are optional, used only for the Drafts tab.
        </p>
        <form className="form-grid" onSubmit={submit}>
          <input placeholder="TACACS username" value={tacacsUsername} onChange={(event) => setTacacsUsername(event.target.value)} autoComplete="username" />
          <input placeholder="TACACS password" type="password" value={tacacsPassword} onChange={(event) => setTacacsPassword(event.target.value)} autoComplete="new-password" />
          <select value={selectedAiProvider} onChange={(event) => setSelectedAiProvider(event.target.value)}>
            <option value="openai">OpenAI</option>
            <option value="deepseek">DeepSeek</option>
          </select>
          <span />
          <input placeholder="OpenAI API key" type="password" value={openaiApiKey} onChange={(event) => setOpenaiApiKey(event.target.value)} autoComplete="off" />
          <input placeholder="DeepSeek API key" type="password" value={deepseekApiKey} onChange={(event) => setDeepseekApiKey(event.target.value)} autoComplete="off" />
          <button type="submit">Save settings</button>
        </form>
        {saved && <p style={{ color: "var(--moss)", fontFamily: "var(--mono)", fontSize: 12 }}>Settings saved.</p>}
        {error && <p className="error">{error}</p>}
      </div>
    </section>
  );
}
