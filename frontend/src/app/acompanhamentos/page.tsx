import { redirect } from "next/navigation";
import { readSession } from "@/features/conta/data";
import { OccurrenceList } from "@/features/ocorrencias/components/occurrence-list";
import { loadFollowed } from "@/features/ocorrencias/data";

/** Ocorrências acompanhadas pela conta da sessão (HU16). */
export default async function FollowedPage() {
  const account = await readSession();
  if (!account) redirect("/login");
  const occurrences = await loadFollowed();
  return (
    <main className="fill">
      <h1>Ocorrências acompanhadas</h1>
      {occurrences?.length === 0 ? (
        <p className="state-message">Você ainda não acompanha nenhuma ocorrência.</p>
      ) : (
        <OccurrenceList
          occurrences={occurrences}
          accountId={account.id}
          followed={occurrences?.map((occurrence) => occurrence.id)}
          followedOnly
        />
      )}
    </main>
  );
}
