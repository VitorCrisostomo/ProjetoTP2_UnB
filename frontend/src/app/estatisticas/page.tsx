import { PageTabs } from "@/app/page-tabs";
import { loadRegions } from "@/features/mapa/load-regions";
import { backendUrl } from "@/lib/api/backend";

type RegionStatistics = {
  total: number;
  upvotes: number;
  downvotes: number;
  por_tipo: { tipo_id: number; tipo: string; total: number }[];
  evolucao: { mes: string; total: number }[];
};

const monthFormat = new Intl.DateTimeFormat("pt-BR", {
  month: "long",
  year: "numeric",
  timeZone: "UTC",
});

async function loadStatistics(regionId: number): Promise<RegionStatistics | null> {
  try {
    const response = await fetch(
      backendUrl(`/ocorrencias/estatisticas?regiao_id=${regionId}`),
      {
        cache: "no-store",
      },
    );
    if (response.ok) return (await response.json()) as RegionStatistics;
  } catch {
    // A falha de uma região é exibida no cartão correspondente.
  }
  return null;
}

export default async function StatisticsPage() {
  const regions = await loadRegions();
  const entries = await Promise.all(
    (regions ?? []).map(async (region) => ({
      region,
      statistics: await loadStatistics(region.id),
    })),
  );

  return (
    <main>
      <h1>Estatísticas</h1>
      <PageTabs active="/estatisticas" />
      {regions === null ? (
        <p className="state-message" role="alert">
          Não foi possível carregar as regiões.
        </p>
      ) : entries.length === 0 ? (
        <p className="state-message">Nenhuma região cadastrada.</p>
      ) : (
        <ul className="occurrence-list" aria-label="Estatísticas por região">
          {entries.map(({ region, statistics }) => (
            <li className="occurrence-card" key={region.id}>
              <h2>{region.nome}</h2>
              {statistics === null ? (
                <p role="alert">
                  Não foi possível carregar as estatísticas desta região.
                </p>
              ) : (
                <>
                  <p>
                    Total de ocorrências <strong>{statistics.total}</strong>
                  </p>
                  <p>
                    Upvotes <strong>{statistics.upvotes}</strong> · Downvotes{" "}
                    <strong>{statistics.downvotes}</strong>
                  </p>
                  {statistics.total === 0 ? (
                    <p>Nenhuma ocorrência registrada nesta região.</p>
                  ) : (
                    <>
                      <details>
                        <summary>Ocorrências por tipo</summary>
                        <ul>
                          {statistics.por_tipo.map(({ tipo_id, tipo, total }) => (
                            <li key={tipo_id}>
                              {tipo} · {total}
                            </li>
                          ))}
                        </ul>
                      </details>
                      <details>
                        <summary>Evolução mensal</summary>
                        <ul>
                          {statistics.evolucao.map(({ mes, total }) => (
                            <li key={mes}>
                              <time dateTime={mes}>
                                {monthFormat.format(new Date(`${mes}-01T00:00:00Z`))}
                              </time>{" "}
                              · {total}
                            </li>
                          ))}
                        </ul>
                      </details>
                    </>
                  )}
                </>
              )}
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
