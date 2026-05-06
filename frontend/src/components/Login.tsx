import { FormEvent, useState } from "react";
import { ApiClient } from "../api/client";

export function Login({ client }: { client: ApiClient }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [mode, setMode] = useState<"login" | "register">("login");
  const [error, setError] = useState<string | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    try {
      if (mode === "login") await client.login(username, password);
      else await client.register(username, password);
    } catch (loginError) {
      setError((loginError as Error).message);
    }
  }

  return (
    <main className="login-screen">
      <div className="panel">
        <header className="login-header">
          <span className="eyebrow">SYS / NET-AUTO / 0.1</span>
          <h1>
            Network <em>Console</em>
          </h1>
          <p>Authenticate to continue. Sessions are scoped per operator.</p>
        </header>
        <form onSubmit={submit}>
          <input
            placeholder="Username"
            value={username}
            onChange={(event) => setUsername(event.target.value)}
            autoComplete="username"
            required
          />
          <input
            placeholder="Password"
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            autoComplete={mode === "login" ? "current-password" : "new-password"}
            required
          />
          {error && <p className="error">{error}</p>}
          <button type="submit">{mode === "login" ? "Login" : "Create account"}</button>
          <button
            type="button"
            className="secondary"
            onClick={() => setMode(mode === "login" ? "register" : "login")}
          >
            {mode === "login" ? "Create account" : "Use existing account"}
          </button>
        </form>
        <footer className="login-footer">
          <span>LOCAL / SINGLE-NODE</span>
          <span className="live">SECURE LINK</span>
        </footer>
      </div>
    </main>
  );
}
