import { loadStatistics } from "@/features/estatisticas/data";
import { loadRegions } from "@/features/mapa/data";
import { formatMonth } from "@/lib/format";
import type { RegionStatistics } from "@/lib/types";

function Statistics({ statistics }: { statistics: RegionStatistics | null }) {
  if (!statistics)
    return <p role="alert">Não foi possível carregar as estatísticas desta região.</p>;
  return (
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
                  <time dateTime={mes}>{formatMonth(mes)}</time> · {total}
                </li>
              ))}
            </ul>
          </details>
        </>
      )}
    </>
  );
}

export default async function StatisticsPage() {
  const regions = await loadRegions();
  const statistics = await Promise.all(
    (regions ?? []).map((region) => loadStatistics(region.id)),
  );
  return (
    <main>
      <h1>Estatísticas</h1>
      {regions === null ? (
        <p className="state-message" role="alert">
          Não foi possível carregar as regiões.
        </p>
      ) : regions.length === 0 ? (
        <p className="state-message">Nenhuma região cadastrada.</p>
      ) : (
        <ul className="list" aria-label="Estatísticas por região">
          {regions.map((region, index) => (
            <li className="card" key={region.id}>
              <h2>{region.nome}</h2>
              <Statistics statistics={statistics[index]} />
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
