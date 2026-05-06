import { ApiClient } from "../api/client";
export function Settings({ client: _client }: { client: ApiClient }) {
  return <section><h2>Settings</h2><p>Save TACACS credentials and AI provider keys.</p></section>;
}
