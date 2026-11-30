import { PageTabs } from "@/components/page-tabs";
import { requireAdmin } from "@/features/administracao/admin-session";
import { OccurrenceMap } from "@/features/mapa/components/occurrence-map";
import { loadRegions } from "@/features/mapa/load-regions";

export default async function RegionsPage() {
  await requireAdmin();
  const apiKey = process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY?.trim();
  const regions = apiKey ? await loadRegions() : null;
  return (
    <main>
      <h1>Regiões Habilitadas</h1>
      <PageTabs active="/administracao/regioes" admin />
      {apiKey ? (
        <>
          {regions === null && (
            <p className="state-message" role="alert">
              Não foi possível carregar as regiões.
            </p>
          )}
          {regions?.length === 0 && (
            <p className="state-message">Nenhuma região cadastrada.</p>
          )}
          <OccurrenceMap
            apiKey={apiKey}
            occurrences={[]}
            regions={regions ?? []}
            manageRegions
            fitRegions
          />
        </>
      ) : (
        <p className="state-message" role="alert">
          Configure a chave do Google Maps para visualizar as regiões.
        </p>
      )}
    </main>
  );
}
