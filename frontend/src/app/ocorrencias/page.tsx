import { readSession } from "@/features/conta/data";
import { OccurrenceList } from "@/features/ocorrencias/components/occurrence-list";
import { loadOccurrences } from "@/features/ocorrencias/data";

export default async function OccurrencesPage() {
  const [occurrences, account] = await Promise.all([loadOccurrences(), readSession()]);
  return (
    <main className="fill">
      <h1>Ocorrências</h1>
      <OccurrenceList
        occurrences={occurrences}
        canModerate={account?.papel === "administrador"}
      />
    </main>
  );
}
