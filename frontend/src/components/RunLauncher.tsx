import { ApiClient } from "../api/client";
export function RunLauncher({ client: _client }: { client: ApiClient }) {
  return <section><h2>Run Scripts</h2><p>Select targets, concurrency, and launch a run.</p></section>;
}
