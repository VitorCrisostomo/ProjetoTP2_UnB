import { readSession } from "@/features/conta/session";
import { PageTabs } from "@/components/page-tabs";
import { loadRegions } from "@/features/mapa/load-regions";
import { loadStatistics } from "@/features/estatisticas/load-statistics";

const monthFormat = new Intl.DateTimeFormat("pt-BR", {
  month: "long",
  year: "numeric",
  timeZone: "UTC",
});

export default async function StatisticsPage() {
  const [regions, account] = await Promise.all([loadRegions(), readSession()]);
  const entries = await Promise.all(
    (regions ?? []).map(async (region) => ({
      region,
      statistics: await loadStatistics(region.id),
    })),
  );

  return (
    <main>
      <h1>Estatísticas</h1>
      <PageTabs active="/estatisticas" admin={account?.papel === "administrador"} />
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
