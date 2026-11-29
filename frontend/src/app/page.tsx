import { OccurrenceList } from "@/features/ocorrencias/components/occurrence-list";

export default async function Home() {
  let occurrences = null;

  try {
    const baseUrl = process.env.BACKEND_URL ?? "http://127.0.0.1:5000";
    const response = await fetch(`${baseUrl}/ocorrencias`, { cache: "no-store" });

    if (response.ok) {
      const data: unknown = await response.json();
      if (Array.isArray(data)) {
        occurrences = data;
      }
    }
  } catch {
    // Falhas de rede usam o estado de erro da lista.
  }

  return <OccurrenceList occurrences={occurrences} />;
}
