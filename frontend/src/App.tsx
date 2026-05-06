import { useMemo, useState } from "react";
import { ApiClient } from "./api/client";
import { AiScriptCreator } from "./components/AiScriptCreator";
import { Inventory } from "./components/Inventory";
import { Layout } from "./components/Layout";
import { Login } from "./components/Login";
import { RunHistory } from "./components/RunHistory";
import { RunLauncher } from "./components/RunLauncher";
import { ScriptLibrary } from "./components/ScriptLibrary";
import { Settings } from "./components/Settings";

export function App() {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem("token"));
  const [view, setView] = useState("inventory");
  const client = useMemo(
    () =>
      new ApiClient(token, (nextToken) => {
        if (nextToken) localStorage.setItem("token", nextToken);
        else localStorage.removeItem("token");
        setToken(nextToken);
      }),
    [token]
  );

  if (!token) return <Login client={client} />;

  return (
    <Layout view={view} setView={setView} onLogout={() => client["setToken"](null)}>
      {view === "settings" && <Settings client={client} />}
      {view === "inventory" && <Inventory client={client} />}
      {view === "scripts" && <ScriptLibrary client={client} />}
      {view === "ai" && <AiScriptCreator client={client} />}
      {view === "run" && <RunLauncher client={client} />}
      {view === "history" && <RunHistory client={client} />}
    </Layout>
  );
}
