import { Bot, Database, FileCode, History, LogOut, Play, Settings } from "lucide-react";
import { ReactNode } from "react";

const nav = [
  ["inventory", Database, "Inventory"],
  ["scripts", FileCode, "Scripts"],
  ["ai", Bot, "AI Drafts"],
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
        <h1>
          <span className="system-tag">CONSOLE / 0.1</span>
          Network<br />Automation
        </h1>
        <span className="nav-divider">Operations</span>
        {nav.map(([key, Icon, label]) => (
          <button className={view === key ? "active" : ""} key={key} onClick={() => setView(key)}>
            <Icon size={15} strokeWidth={1.6} /> {label}
          </button>
        ))}
        <div className="spacer" />
        <div className="signal">
          <div className="row"><span>Backend</span><span className="ok">ONLINE</span></div>
          <div className="row"><span>Mode</span><span>LOCAL</span></div>
        </div>
        <button className="logout" onClick={onLogout}>
          <LogOut size={14} strokeWidth={1.6} /> Logout
        </button>
      </aside>
      <main className="content">{children}</main>
    </div>
  );
}
