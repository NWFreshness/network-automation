import { FormEvent, useEffect, useState } from "react";
import { ApiClient } from "../api/client";
import { Site, SwitchDevice } from "../api/types";

export function Inventory({ client }: { client: ApiClient }) {
  const [sites, setSites] = useState<Site[]>([]);
  const [switches, setSwitches] = useState<SwitchDevice[]>([]);
  const [siteName, setSiteName] = useState("");
  const [switchName, setSwitchName] = useState("");
  const [host, setHost] = useState("");
  const [siteId, setSiteId] = useState<number | "">("");
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setSites(await client.get<Site[]>("/inventory/sites"));
    setSwitches(await client.get<SwitchDevice[]>("/inventory/switches"));
  }

  useEffect(() => { void load(); }, []);

  async function addSite(event: FormEvent) {
    event.preventDefault();
    setError(null);
    try {
      await client.post("/inventory/sites", { name: siteName });
      setSiteName("");
      await load();
    } catch (siteError) {
      setError((siteError as Error).message);
    }
  }

  async function addSwitch(event: FormEvent) {
    event.preventDefault();
    setError(null);
    try {
      await client.post("/inventory/switches", { site_id: siteId, name: switchName, host });
      setSwitchName("");
      setHost("");
      await load();
    } catch (switchError) {
      setError((switchError as Error).message);
    }
  }

  return (
    <section>
      <h2 data-eyebrow="01 — Inventory">Sites & switches</h2>

      <div className="card">
        <h3>Add site <small>{sites.length} registered</small></h3>
        <form className="inline-form" onSubmit={addSite}>
          <input placeholder="Site name (e.g. HQ)" value={siteName} onChange={(event) => setSiteName(event.target.value)} required />
          <button type="submit">Register site</button>
        </form>
      </div>

      <div className="card">
        <h3>Add switch <small>{switches.length} known</small></h3>
        <form className="inline-form" onSubmit={addSwitch}>
          <select value={siteId} onChange={(event) => setSiteId(Number(event.target.value))} required>
            <option value="">Select site</option>
            {sites.map((site) => <option key={site.id} value={site.id}>{site.name}</option>)}
          </select>
          <input placeholder="Switch name" value={switchName} onChange={(event) => setSwitchName(event.target.value)} required />
          <input placeholder="Hostname or IP" value={host} onChange={(event) => setHost(event.target.value)} required />
          <button type="submit">Add switch</button>
        </form>
        {error && <p className="error">{error}</p>}
      </div>

      <div className="card">
        <h3>Switch register <small>{switches.length} rows</small></h3>
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Host</th>
              <th>Type</th>
              <th>State</th>
            </tr>
          </thead>
          <tbody>
            {switches.length === 0 && (
              <tr><td colSpan={4} style={{ color: "var(--ink-faint)", fontStyle: "italic" }}>No switches yet — add one above or import a CSV.</td></tr>
            )}
            {switches.map((item) => (
              <tr key={item.id}>
                <td className="mono">{item.name}</td>
                <td className="mono">{item.host}</td>
                <td className="mono" style={{ color: "var(--ink-faint)" }}>{item.device_type}</td>
                <td>
                  <span className={`status ${item.enabled ? "success" : "pending"}`}>
                    {item.enabled ? "Enabled" : "Disabled"}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
