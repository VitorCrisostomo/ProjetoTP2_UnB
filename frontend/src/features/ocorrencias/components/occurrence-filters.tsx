"use client";

import { formatMonth, localDay } from "@/lib/format";
import type { Occurrence } from "@/lib/types";

export type Filters = {
  query: string;
  types: string[];
  start: string;
  end: string;
  month: string;
};

export const noFilters: Filters = {
  query: "",
  types: [],
  start: "",
  end: "",
  month: "",
};

const normalize = (value: string) =>
  value
    .normalize("NFD")
    .replace(/\p{Mark}/gu, "")
    .toLowerCase();

/** Aplica busca sem acentos, tipos e período (dia de Brasília) às ocorrências. */
export function filterOccurrences(occurrences: Occurrence[], filters: Filters) {
  const term = normalize(filters.query.trim());
  return occurrences.filter(({ tipo, descricao, criada_em }) => {
    if (term && !normalize(`${tipo} ${descricao}`).includes(term)) return false;
    if (filters.types.length && !filters.types.includes(tipo)) return false;
    const day = localDay(criada_em);
    return (
      day.startsWith(filters.month) &&
      (!filters.start || day >= filters.start) &&
      (!filters.end || day <= filters.end)
    );
  });
}

function shiftMonth(month: string, offset: number) {
  const date = new Date(`${month}-01T00:00:00Z`);
  date.setUTCMonth(date.getUTCMonth() + offset);
  return date.toISOString().slice(0, 7);
}

/** Barra de filtros por texto, tipo, período e mês (HU09). */
export function OccurrenceFilters({
  occurrences,
  value,
  onChange,
}: {
  occurrences: Occurrence[];
  value: Filters;
  onChange: (filters: Filters) => void;
}) {
  const set = (changes: Partial<Filters>) => onChange({ ...value, ...changes });
  const types = [...new Set(occurrences.map(({ tipo }) => tipo))].sort((a, b) =>
    a.localeCompare(b, "pt-BR"),
  );
  const latestMonth = occurrences
    .map(({ criada_em }) => localDay(criada_em))
    .reduce((latest, day) => (day > latest ? day : latest), "")
    .slice(0, 7);

  return (
    <section className="filters" aria-label="Filtros de ocorrências">
      <div className="actions">
        {value.month ? (
          <>
            <button
              type="button"
              aria-label="Mês anterior"
              onClick={() => set({ month: shiftMonth(value.month, -1) })}
            >
              ‹
            </button>
            <strong aria-live="polite">{formatMonth(value.month)}</strong>
            <button
              type="button"
              aria-label="Próximo mês"
              onClick={() => set({ month: shiftMonth(value.month, 1) })}
            >
              ›
            </button>
            <button type="button" onClick={() => set({ month: "" })}>
              Todo o período
            </button>
          </>
        ) : (
          <button
            type="button"
            onClick={() => set({ month: latestMonth, start: "", end: "" })}
          >
            Por mês
          </button>
        )}
      </div>
      <div className="actions">
        <input
          type="search"
          aria-label="Buscar ocorrências"
          placeholder="Buscar ocorrências…"
          value={value.query}
          onChange={(event) => set({ query: event.target.value })}
        />
        <details>
          <summary>
            {value.types.length ? `Tipos (${value.types.length})` : "Todos os tipos"}
          </summary>
          <fieldset>
            <legend>Tipo de ocorrência</legend>
            {types.map((type) => (
              <label key={type}>
                <input
                  type="checkbox"
                  checked={value.types.includes(type)}
                  onChange={({ target: { checked } }) =>
                    set({
                      types: checked
                        ? [...value.types, type]
                        : value.types.filter((selected) => selected !== type),
                    })
                  }
                />
                {type}
              </label>
            ))}
          </fieldset>
        </details>
        <details>
          <summary>{value.start || value.end ? "Datas selecionadas" : "Datas"}</summary>
          <fieldset>
            <legend>Data de criação</legend>
            <label>
              Data inicial
              <input
                type="date"
                value={value.start}
                onChange={(event) => set({ start: event.target.value, month: "" })}
              />
            </label>
            <label>
              Data final
              <input
                type="date"
                value={value.end}
                onChange={(event) => set({ end: event.target.value, month: "" })}
              />
            </label>
          </fieldset>
        </details>
        <button type="button" onClick={() => onChange(noFilters)}>
          Limpar filtros
        </button>
      </div>
    </section>
  );
}
