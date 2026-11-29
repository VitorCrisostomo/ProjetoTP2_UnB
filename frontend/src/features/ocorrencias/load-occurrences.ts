import type { Occurrence } from "./components/occurrence-list";

export async function loadOccurrences(): Promise<Occurrence[] | null> {
  try {
    const baseUrl = process.env.BACKEND_URL ?? "http://127.0.0.1:5000";
    const response = await fetch(`${baseUrl}/ocorrencias`, { cache: "no-store" });
    if (response.ok) {
      const data: unknown = await response.json();
      if (Array.isArray(data)) return data as Occurrence[];
    }
  } catch {
    // As páginas apresentam a falha de conexão junto aos demais erros da API.
  }
  return null;
}
