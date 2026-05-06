import { FormEvent, useState } from "react";
import { ApiClient } from "../api/client";

export function Login({ client }: { client: ApiClient }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [mode, setMode] = useState<"login" | "register">("login");

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (mode === "login") await client.login(username, password);
    else await client.register(username, password);
  }

  return (
    <main className="login-screen">
      <form onSubmit={submit} className="panel">
        <h1>Network Automation</h1>
        <input placeholder="Username" value={username} onChange={(event) => setUsername(event.target.value)} />
        <input placeholder="Password" type="password" value={password} onChange={(event) => setPassword(event.target.value)} />
        <button type="submit">{mode === "login" ? "Login" : "Create account"}</button>
        <button type="button" className="secondary" onClick={() => setMode(mode === "login" ? "register" : "login")}>
          {mode === "login" ? "Create account" : "Use existing account"}
        </button>
      </form>
    </main>
  );
}
