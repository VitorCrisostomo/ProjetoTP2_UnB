/** Dados necessários para apresentar uma ocorrência na lista. */
export type Occurrence = {
  id: number;
  tipo: string;
  latitude: number;
  longitude: number;
  criada_em: string;
};

/** Apresenta o resumo público das ocorrências registradas. */
export function OccurrenceList({ occurrences }: { occurrences: Occurrence[] | null }) {
  return (
    <main className="occurrences-page">
      <div className="page-heading">
        <p className="eyebrow">Técnicas de Programação 2 · UnB</p>
        <h1>Ocorrências</h1>
      </div>

      {occurrences === null ? (
        <p className="state-message" role="alert">
          Não foi possível carregar as ocorrências.
        </p>
      ) : occurrences.length === 0 ? (
        <p className="state-message">Nenhuma ocorrência registrada até agora.</p>
      ) : (
        <ul className="occurrence-list">
          {occurrences.map((occurrence) => (
            <li className="occurrence-card" key={occurrence.id}>
              <h2>{occurrence.tipo}</h2>
              <p>
                {occurrence.latitude.toLocaleString("pt-BR", {
                  maximumFractionDigits: 4,
                })}{" "}
                ·{" "}
                {occurrence.longitude.toLocaleString("pt-BR", {
                  maximumFractionDigits: 4,
                })}
              </p>
              <time dateTime={occurrence.criada_em}>
                {new Intl.DateTimeFormat("pt-BR", {
                  dateStyle: "short",
                  timeZone: "America/Sao_Paulo",
                }).format(new Date(occurrence.criada_em))}
              </time>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
