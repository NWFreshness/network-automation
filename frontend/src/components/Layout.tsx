import { Bot, Database, FileCode, History, LogOut, Play, Settings } from "lucide-react";
import { ReactNode } from "react";

const nav = [
  ["inventory", Database, "Inventory"],
  ["scripts", FileCode, "Scripts"],
  ["ai", Bot, "AI"],
  ["run", Play, "Run"],
  ["history", History, "History"],
  ["settings", Settings, "Settings"]
] as const;

export function Layout({
  children,
  view,
  setView,
  onLogout
}: {
  children: ReactNode;
  view: string;
  setView: (view: string) => void;
  onLogout: () => void;
}) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <h1>Network Automation</h1>
        {nav.map(([key, Icon, label]) => (
          <button className={view === key ? "active" : ""} key={key} onClick={() => setView(key)}>
            <Icon size={18} /> {label}
          </button>
        ))}
        <button onClick={onLogout}>
          <LogOut size={18} /> Logout
        </button>
      </aside>
      <main className="content">{children}</main>
    </div>
  );
}
