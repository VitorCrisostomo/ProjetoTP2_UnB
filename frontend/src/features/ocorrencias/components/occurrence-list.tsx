"use client";

import { useMemo, useState } from "react";
import { formatDate, formatPosition } from "@/lib/format";
import type { Occurrence, OccurrenceType } from "@/lib/types";
import { OccurrenceDeleteDialog } from "./occurrence-delete-dialog";
import { filterOccurrences, noFilters, OccurrenceFilters } from "./occurrence-filters";
import { OccurrenceForm } from "./occurrence-form";

/**
 * Lista filtrável de ocorrências (HU07, HU09). Com `mine`, cada cartão permite
 * editar e excluir (HU06); com `canModerate`, permite excluir (HU13).
 */
export function OccurrenceList({
  occurrences,
  types = null,
  mine = false,
  canModerate = false,
}: {
  occurrences: Occurrence[] | null;
  types?: OccurrenceType[] | null;
  mine?: boolean;
  canModerate?: boolean;
}) {
  const [filters, setFilters] = useState(noFilters);
  const [editing, setEditing] = useState<Occurrence | null>(null);
  const [deleting, setDeleting] = useState<Occurrence | null>(null);
  const [notice, setNotice] = useState("");
  const visible = useMemo(
    () => occurrences && filterOccurrences(occurrences, filters),
    [occurrences, filters],
  );

  if (visible === null)
    return (
      <p className="state-message" role="alert">
        Não foi possível carregar as ocorrências.
      </p>
    );
  if (occurrences?.length === 0)
    return (
      <p className="state-message" role="status">
        Nenhuma ocorrência registrada até agora.
      </p>
    );

  return (
    <>
      <OccurrenceFilters
        occurrences={occurrences!}
        value={filters}
        onChange={setFilters}
      />
      {notice && <p role="status">{notice}</p>}
      {filters.start && filters.end && filters.start > filters.end ? (
        <p className="state-message" role="alert">
          A data final deve ser igual ou posterior à data inicial.
        </p>
      ) : visible.length === 0 ? (
        <p className="state-message" role="status">
          Nenhuma ocorrência corresponde aos filtros.
        </p>
      ) : (
        <section className="scroll" aria-label="Resultados de ocorrências" tabIndex={0}>
          <ul className="list">
            {visible.map((occurrence) => (
              <li className="card" key={occurrence.id}>
                <h2>{occurrence.tipo}</h2>
                {occurrence.descricao && <p>{occurrence.descricao}</p>}
                <p>Autor: {occurrence.autor_nome ?? "Nome não disponível"}</p>
                <p>
                  Localização:{" "}
                  {formatPosition(occurrence.latitude, occurrence.longitude)}
                </p>
                <p>
                  Criada em:{" "}
                  <time dateTime={occurrence.criada_em}>
                    {formatDate(occurrence.criada_em)}
                  </time>
                </p>
                <div className="actions">
                  {mine && (
                    <button type="button" onClick={() => setEditing(occurrence)}>
                      Editar
                    </button>
                  )}
                  {(mine || canModerate) && (
                    <button
                      type="button"
                      className="danger"
                      onClick={() => setDeleting(occurrence)}
                    >
                      Excluir
                    </button>
                  )}
                </div>
              </li>
            ))}
          </ul>
        </section>
      )}
      {editing && (
        <OccurrenceForm
          occurrence={editing}
          point={{ lat: editing.latitude, lng: editing.longitude }}
          types={types ?? []}
          onSaved={() => setNotice("Alteração salva.")}
          onClose={() => setEditing(null)}
        />
      )}
      {deleting && (
        <OccurrenceDeleteDialog
          occurrence={deleting}
          onClose={() => setDeleting(null)}
        />
      )}
    </>
  );
}
