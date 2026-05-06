export type Site = { id: number; name: string; description: string | null; switch_count: number };
export type SwitchDevice = {
  id: number;
  site_id: number;
  name: string;
  host: string;
  device_type: string;
  description: string | null;
  enabled: boolean;
};
export type AutomationScript = {
  id: number;
  name: string;
  description: string | null;
  filename: string;
  created_by_user_id: number;
  created_at: string;
};
export type ScriptRun = {
  id: number;
  user_id: number;
  script_id: number;
  concurrency: number;
  status: string;
  started_at: string;
  ended_at: string | null;
};
export type DeviceRunResult = {
  id: number;
  run_id: number;
  switch_id: number;
  status: string;
  logs: string;
  output: string;
  error: string | null;
};
