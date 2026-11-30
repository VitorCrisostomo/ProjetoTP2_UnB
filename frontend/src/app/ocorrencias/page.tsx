import { readSession } from "@/features/conta/session";
import { OccurrenceList } from "@/features/ocorrencias/components/occurrence-list";
import { loadOccurrences } from "@/features/ocorrencias/load-occurrences";

export default async function OccurrencesPage() {
  const [occurrences, account] = await Promise.all([loadOccurrences(), readSession()]);
  return (
    <OccurrenceList
      occurrences={occurrences}
      canDelete={account?.papel === "administrador"}
    />
  );
}
