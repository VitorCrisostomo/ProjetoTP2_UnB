"use client";

import { OccurrenceDeleteDialog } from "./occurrence-delete-dialog";
import { OccurrenceCreator } from "@/features/ocorrencias/components/occurrence-creator";
import type { OccurrenceType } from "@/features/ocorrencias/create-occurrence";
import { useState } from "react";
import { PageTabs } from "@/components/page-tabs";

export type { OccurrenceType };

const creationDay = new Intl.DateTimeFormat("sv-SE", {
  dateStyle: "short",
  timeZone: "America/Sao_Paulo",
});
const monthLabel = new Intl.DateTimeFormat("pt-BR", {
  month: "long",
  year: "numeric",
  timeZone: "UTC",
});

function searchText(value: string) {
  return value
    .normalize("NFD")
    .replace(/\p{Mark}/gu, "")
    .toLowerCase();
}

/** Dados necessários para apresentar uma ocorrência na lista. */
export type Occurrence = {
  id: number;
  tipo: string;
  autor_id?: number;
  autor_nome?: string | null;
  tipo_id?: number;
  descricao?: string;
  latitude: number;
  longitude: number;
  criada_em: string;
};

/** Apresenta o resumo público das ocorrências registradas. */
export function OccurrenceList({
  occurrences,
  managed,
  catalog,
  canDelete = false,
}: {
  occurrences: Occurrence[] | null;
  managed?: boolean;
  canDelete?: boolean;
  catalog?: OccurrenceType[] | null;
}) {
  const [deleting, setDeleting] = useState<Occurrence | null>(null);
  const [types, setTypes] = useState<string[]>([]);
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");
  const [query, setQuery] = useState("");
  const [month, setMonth] = useState("");
  const availableTypes = [...new Set(occurrences?.map(({ tipo }) => tipo))].sort(
    (a, b) => a.localeCompare(b, "pt-BR"),
  );
  const invalidPeriod = Boolean(start && end && start > end);
  const term = searchText(query.trim());
  const visible = occurrences?.filter(({ tipo, descricao, criada_em }) => {
    if (term && !searchText(`${tipo} ${descricao ?? ""}`).includes(term)) return false;
    if (types.length && !types.includes(tipo)) return false;
    if (!month && !start && !end) return true;
    const day = creationDay.format(new Date(criada_em));
    return (
      (!month || day.startsWith(month)) &&
      (!start || day >= start) &&
      (!end || day <= end)
    );
  });

  function browseMonth(offset: number) {
    const date = new Date(`${month}-01T00:00:00Z`);
    date.setUTCMonth(date.getUTCMonth() + offset);
    setMonth(date.toISOString().slice(0, 7));
  }

  const Container = managed ? "section" : "main";
  return (
    <Container className="occurrences-page">
      <div className="page-heading">
        {!managed && <p className="eyebrow">Técnicas de Programação 2 · UnB</p>}
        {managed ? <h2>Minhas ocorrências</h2> : <h1>Ocorrências</h1>}
        {!managed && <PageTabs active="/ocorrencias" admin={canDelete} />}
      </div>

      {availableTypes.length > 0 && (
        <section className="occurrence-filters" aria-label="Filtros de ocorrências">
          <div className="occurrence-period">
            {month ? (
              <>
                <button
                  type="button"
                  aria-label="Mês anterior"
                  onClick={() => browseMonth(-1)}
                >
                  ‹
                </button>
                <strong aria-live="polite">
                  {monthLabel.format(new Date(`${month}-01T00:00:00Z`))}
                </strong>
                <button
                  type="button"
                  aria-label="Próximo mês"
                  onClick={() => browseMonth(1)}
                >
                  ›
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setMonth("");
                    setStart("");
                    setEnd("");
                  }}
                >
                  Todo o período
                </button>
              </>
            ) : (
              <button
                type="button"
                onClick={() => {
                  const latest = (occurrences ?? []).reduce((latestDay, occurrence) => {
                    const day = creationDay.format(new Date(occurrence.criada_em));
                    return day > latestDay ? day : latestDay;
                  }, "");
                  setMonth(latest.slice(0, 7));
                  setStart("");
                  setEnd("");
                }}
              >
                Por mês
              </button>
            )}
          </div>
          <div className="occurrence-filter-bar">
            <input
              type="search"
              aria-label="Buscar ocorrências"
              placeholder="Buscar ocorrências…"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
            />
            <details>
              <summary>
                {types.length ? `Tipos (${types.length})` : "Todos os tipos"}
              </summary>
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
            </details>
            <details>
              <summary>{start || end ? "Datas selecionadas" : "Datas"}</summary>
              <fieldset>
                <legend>Data de criação</legend>
                <label>
                  Data inicial
                  <input
                    type="date"
                    value={start}
                    onChange={(event) => {
                      setMonth("");
                      setStart(event.target.value);
                    }}
                  />
                </label>
                <label>
                  Data final
                  <input
                    type="date"
                    value={end}
                    onChange={(event) => {
                      setMonth("");
                      setEnd(event.target.value);
                    }}
                  />
                </label>
              </fieldset>
            </details>
            <button
              type="button"
              onClick={() => {
                setTypes([]);
                setStart("");
                setEnd("");
                setMonth("");
                setQuery("");
              }}
            >
              Limpar filtros
            </button>
          </div>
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
        <section
          className="occurrence-results"
          aria-label="Resultados de ocorrências"
          tabIndex={0}
        >
          <ul className="occurrence-list">
            {visible.map((occurrence) => (
              <li className="occurrence-card" key={occurrence.id}>
                <h2>{occurrence.tipo}</h2>
                <p>Autor: {occurrence.autor_nome ?? "Nome não disponível"}</p>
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
                {canDelete && !managed && (
                  <button
                    className="occurrence-delete"
                    type="button"
                    onClick={() => setDeleting(occurrence)}
                  >
                    Excluir
                  </button>
                )}
                {managed && (
                  <OccurrenceCreator occurrence={occurrence} types={catalog ?? null} />
                )}
              </li>
            ))}
          </ul>
        </section>
      )}
      {canDelete && deleting && (
        <OccurrenceDeleteDialog
          occurrence={deleting}
          onClose={() => setDeleting(null)}
        />
      )}
    </Container>
  );
}
