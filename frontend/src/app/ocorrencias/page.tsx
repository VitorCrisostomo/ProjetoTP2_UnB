import { readSession } from "@/features/conta/data";
import { OccurrenceList } from "@/features/ocorrencias/components/occurrence-list";
import { loadFollowed, loadOccurrences } from "@/features/ocorrencias/data";

export default async function OccurrencesPage() {
  const [occurrences, account] = await Promise.all([loadOccurrences(), readSession()]);
  const followed = account ? await loadFollowed() : null;
  return (
    <main className="fill">
      <h1>Ocorrências</h1>
      <OccurrenceList
        occurrences={occurrences}
        canModerate={account?.papel === "administrador"}
        accountId={account?.id}
        followed={followed?.map((occurrence) => occurrence.id)}
      />
    </main>
  );
}
