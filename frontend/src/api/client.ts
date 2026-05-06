export class ApiClient {
  constructor(private token: string | null, private setToken: (token: string | null) => void) {}

  async request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const response = await fetch(path, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...(this.token ? { Authorization: `Bearer ${this.token}` } : {}),
        ...options.headers
      }
    });
    if (!response.ok) {
      throw new Error(await response.text());
    }
    return response.json() as Promise<T>;
  }

  async login(username: string, password: string): Promise<void> {
    const data = await this.request<{ access_token: string }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password })
    });
    this.setToken(data.access_token);
  }

  async register(username: string, password: string): Promise<void> {
    const data = await this.request<{ access_token: string }>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ username, password })
    });
    this.setToken(data.access_token);
  }

  get<T>(path: string): Promise<T> {
    return this.request<T>(path);
  }

  post<T>(path: string, body: unknown): Promise<T> {
    return this.request<T>(path, { method: "POST", body: JSON.stringify(body) });
  }

  put<T>(path: string, body: unknown): Promise<T> {
    return this.request<T>(path, { method: "PUT", body: JSON.stringify(body) });
  }
}
