import { PageTabs } from "@/components/page-tabs";
import { readSession } from "@/features/conta/session";
import { loadTypes } from "@/features/ocorrencias/create-occurrence";
import { OccurrenceMap } from "@/features/mapa/components/occurrence-map";
import { loadOccurrences } from "@/features/ocorrencias/load-occurrences";

import { loadRegions } from "@/features/mapa/load-regions";

export default async function MapPage() {
  const apiKey = process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY?.trim();
  const [occurrences, account, regions] = await Promise.all([
    apiKey ? loadOccurrences() : null,
    readSession(),
    apiKey ? loadRegions() : [],
  ]);
  const types = apiKey && account ? await loadTypes() : undefined;

  return (
    <main>
      <div className="page-heading">
        <p className="eyebrow">Técnicas de Programação 2 · UnB</p>
        <h1>Mapa de ocorrências</h1>
        <PageTabs active="/mapa" admin={account?.papel === "administrador"} />
      </div>
      {apiKey ? (
        <>
          {occurrences === null && (
            <p className="state-message" role="alert">
              Não foi possível carregar as ocorrências do mapa.
            </p>
          )}
          {occurrences?.length === 0 && (
            <p className="state-message">Nenhuma ocorrência registrada até agora.</p>
          )}
          <OccurrenceMap
            apiKey={apiKey}
            occurrences={occurrences ?? []}
            types={types}
            canDelete={account?.papel === "administrador"}
            regions={regions ?? []}
          />
        </>
      ) : (
        <p className="state-message" role="alert">
          Configure a chave do Google Maps em frontend/.env.local para visualizar o
          mapa.
        </p>
      )}
    </main>
  );
}
