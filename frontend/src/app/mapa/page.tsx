import { readSession } from "@/features/conta/data";
import { OccurrenceMap } from "@/features/mapa/components/occurrence-map";
import { loadRegions } from "@/features/mapa/data";
import { loadFollowed, loadOccurrences, loadTypes } from "@/features/ocorrencias/data";

export default async function MapPage() {
  const apiKey = process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY?.trim();
  if (!apiKey)
    return (
      <main>
        <h1>Mapa de ocorrências</h1>
        <p className="state-message" role="alert">
          Configure a chave do Google Maps em frontend/.env.local para visualizar o
          mapa.
        </p>
      </main>
    );

  const [occurrences, regions, account] = await Promise.all([
    loadOccurrences(),
    loadRegions(),
    readSession(),
  ]);
  const followed = account ? await loadFollowed() : null;
  return (
    <main className="fullscreen">
      <h1 className="visually-hidden">Mapa de ocorrências</h1>
      <OccurrenceMap
        apiKey={apiKey}
        occurrences={occurrences ?? []}
        regions={regions ?? []}
        types={account ? await loadTypes() : undefined}
        canModerate={account?.papel === "administrador"}
        accountId={account?.id}
        followed={followed?.map((occurrence) => occurrence.id)}
      >
        {occurrences === null && (
          <p className="state-message" role="alert">
            Não foi possível carregar as ocorrências do mapa.
          </p>
        )}
        {occurrences?.length === 0 && (
          <p className="state-message">Nenhuma ocorrência registrada até agora.</p>
        )}
      </OccurrenceMap>
    </main>
  );
}
