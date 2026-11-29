"use client";

import { useState } from "react";
import Link from "next/link";

const creationDay = new Intl.DateTimeFormat("sv-SE", {
  dateStyle: "short",
  timeZone: "America/Sao_Paulo",
});

/** Dados necessários para apresentar uma ocorrência na lista. */
export type Occurrence = {
  id: number;
  tipo: string;
  descricao?: string;
  latitude: number;
  longitude: number;
  criada_em: string;
};

/** Apresenta o resumo público das ocorrências registradas. */
export function OccurrenceList({ occurrences }: { occurrences: Occurrence[] | null }) {
  const [types, setTypes] = useState<string[]>([]);
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");
  const availableTypes = [...new Set(occurrences?.map(({ tipo }) => tipo))].sort(
    (a, b) => a.localeCompare(b, "pt-BR"),
  );
  const invalidPeriod = Boolean(start && end && start > end);
  const visible = occurrences?.filter(({ tipo, criada_em }) => {
    if (types.length && !types.includes(tipo)) return false;
    if (!start && !end) return true;
    const day = creationDay.format(new Date(criada_em));
    return (!start || day >= start) && (!end || day <= end);
  });

  return (
    <main className="occurrences-page">
      <div className="page-heading">
        <p className="eyebrow">Técnicas de Programação 2 · UnB</p>
        <h1>Ocorrências</h1>
        <Link href="/mapa" className="occurrence-view-link" prefetch={false}>
          Ver mapa
        </Link>
      </div>

      {availableTypes.length > 0 && (
        <section className="occurrence-filters" aria-label="Filtros de ocorrências">
          <fieldset>
            <legend>Tipo de ocorrência</legend>
            {availableTypes.map((type) => (
              <label key={type}>
                <input
                  type="checkbox"
                  checked={types.includes(type)}
                  onChange={({ target: { checked } }) =>
                    setTypes((selected) =>
                      checked
                        ? [...selected, type]
                        : selected.filter((value) => value !== type),
                    )
                  }
                />
                {type}
              </label>
            ))}
          </fieldset>
          <fieldset>
            <legend>Data de criação</legend>
            <label>
              Data inicial
              <input
                type="date"
                value={start}
                onChange={(event) => setStart(event.target.value)}
              />
            </label>
            <label>
              Data final
              <input
                type="date"
                value={end}
                onChange={(event) => setEnd(event.target.value)}
              />
            </label>
          </fieldset>
          <button
            type="button"
            onClick={() => {
              setTypes([]);
              setStart("");
              setEnd("");
            }}
          >
            Limpar filtros
          </button>
        </section>
      )}

      {visible === undefined ? (
        <p className="state-message" role="alert">
          Não foi possível carregar as ocorrências.
        </p>
      ) : invalidPeriod ? (
        <p className="state-message" role="alert">
          A data final deve ser igual ou posterior à data inicial.
        </p>
      ) : visible.length === 0 ? (
        <p className="state-message" role="status">
          {availableTypes.length === 0
            ? "Nenhuma ocorrência registrada até agora."
            : "Nenhuma ocorrência corresponde aos filtros."}
        </p>
      ) : (
        <ul className="occurrence-list">
          {visible.map((occurrence) => (
            <li className="occurrence-card" key={occurrence.id}>
              <h2>{occurrence.tipo}</h2>
              <p>
                Localização:{" "}
                {occurrence.latitude.toLocaleString("pt-BR", {
                  maximumFractionDigits: 4,
                })}{" "}
                ·{" "}
                {occurrence.longitude.toLocaleString("pt-BR", {
                  maximumFractionDigits: 4,
                })}
              </p>
              <p>
                Criada em:{" "}
                <time dateTime={occurrence.criada_em}>
                  {new Intl.DateTimeFormat("pt-BR", {
                    dateStyle: "short",
                    timeZone: "America/Sao_Paulo",
                  }).format(new Date(occurrence.criada_em))}
                </time>
              </p>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
