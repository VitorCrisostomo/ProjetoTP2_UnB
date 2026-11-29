export function backendUrl(path: string) {
  const base = process.env.BACKEND_URL ?? "http://127.0.0.1:5000";
  return `${base.replace(/\/+$/, "")}${path}`;
}
