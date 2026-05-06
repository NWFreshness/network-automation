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

  async function load() {
    setSites(await client.get<Site[]>("/inventory/sites"));
    setSwitches(await client.get<SwitchDevice[]>("/inventory/switches"));
  }

  useEffect(() => { void load(); }, []);

  async function addSite(event: FormEvent) {
    event.preventDefault();
    await client.post("/inventory/sites", { name: siteName });
    setSiteName("");
    await load();
  }

  async function addSwitch(event: FormEvent) {
    event.preventDefault();
    await client.post("/inventory/switches", { site_id: siteId, name: switchName, host });
    setSwitchName("");
    setHost("");
    await load();
  }

  return (
    <section>
      <h2>Inventory</h2>
      <form className="inline-form" onSubmit={addSite}>
        <input placeholder="Site name" value={siteName} onChange={(event) => setSiteName(event.target.value)} />
        <button type="submit">Add site</button>
      </form>
      <form className="inline-form" onSubmit={addSwitch}>
        <select value={siteId} onChange={(event) => setSiteId(Number(event.target.value))}>
          <option value="">Select site</option>
          {sites.map((site) => <option key={site.id} value={site.id}>{site.name}</option>)}
        </select>
        <input placeholder="Switch name" value={switchName} onChange={(event) => setSwitchName(event.target.value)} />
        <input placeholder="Hostname or IP" value={host} onChange={(event) => setHost(event.target.value)} />
        <button type="submit">Add switch</button>
      </form>
      <table><tbody>{switches.map((item) => <tr key={item.id}><td>{item.name}</td><td>{item.host}</td><td>{item.device_type}</td></tr>)}</tbody></table>
    </section>
  );
}
