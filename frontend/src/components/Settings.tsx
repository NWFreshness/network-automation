import { FormEvent, useState } from "react";
import { ApiClient } from "../api/client";

export function Settings({ client }: { client: ApiClient }) {
  const [tacacsUsername, setTacacsUsername] = useState("");
  const [tacacsPassword, setTacacsPassword] = useState("");
  const [selectedAiProvider, setSelectedAiProvider] = useState("openai");
  const [openaiApiKey, setOpenaiApiKey] = useState("");
  const [deepseekApiKey, setDeepseekApiKey] = useState("");
  const [saved, setSaved] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    await client.put("/settings", {
      tacacs_username: tacacsUsername,
      tacacs_password: tacacsPassword,
      selected_ai_provider: selectedAiProvider,
      openai_api_key: openaiApiKey,
      deepseek_api_key: deepseekApiKey
    });
    setSaved(true);
  }

  return (
    <section>
      <h2>Settings</h2>
      <form className="form-grid" onSubmit={submit}>
        <input placeholder="TACACS username" value={tacacsUsername} onChange={(event) => setTacacsUsername(event.target.value)} />
        <input placeholder="TACACS password" type="password" value={tacacsPassword} onChange={(event) => setTacacsPassword(event.target.value)} />
        <select value={selectedAiProvider} onChange={(event) => setSelectedAiProvider(event.target.value)}>
          <option value="openai">OpenAI</option>
          <option value="deepseek">DeepSeek</option>
        </select>
        <input placeholder="OpenAI API key" type="password" value={openaiApiKey} onChange={(event) => setOpenaiApiKey(event.target.value)} />
        <input placeholder="DeepSeek API key" type="password" value={deepseekApiKey} onChange={(event) => setDeepseekApiKey(event.target.value)} />
        <button type="submit">Save settings</button>
      </form>
      {saved && <p>Settings saved.</p>}
    </section>
  );
}
