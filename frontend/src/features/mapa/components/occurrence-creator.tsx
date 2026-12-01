"use client";

import { useState } from "react";
import { OccurrenceForm } from "@/features/ocorrencias/components/occurrence-form";
import type { OccurrenceType, Position } from "@/lib/types";
import { useMapClick, type ClickableMap } from "../google-maps";

/** Escolha do local no mapa e registro de uma nova ocorrência (HU05). */
export function OccurrenceCreator({
  map,
  types,
}: {
  map: ClickableMap;
  types: OccurrenceType[] | null;
}) {
  const [selecting, setSelecting] = useState(false);
  const [point, setPoint] = useState<Position | null>(null);
  const [draft, setDraft] = useState<FormData | null>(null);
  const [saved, setSaved] = useState(false);

  useMapClick(
    map,
    selecting
      ? (clicked) => {
          setPoint(clicked);
          setSelecting(false);
        }
      : null,
  );

  return (
    <div className="actions">
      {selecting ? (
        <>
          <span role="status">Selecione no mapa a localização da ocorrência.</span>
          <button type="button" onClick={() => setSelecting(false)}>
            Cancelar
          </button>
        </>
      ) : (
        <button
          type="button"
          className="primary"
          disabled={!types?.length}
          onClick={() => {
            setSaved(false);
            setSelecting(true);
          }}
        >
          Adicionar ocorrência
        </button>
      )}
      {types === null && (
        <span role="alert">Não foi possível carregar os tipos de ocorrência.</span>
      )}
      {types?.length === 0 && <span>Nenhum tipo de ocorrência ativo.</span>}
      {saved && <span role="status">Ocorrência registrada.</span>}
      {point && types && (
        <OccurrenceForm
          point={point}
          types={types}
          draft={draft}
          onChangeLocation={(current) => {
            setDraft(current);
            setPoint(null);
            setSelecting(true);
          }}
          onSaved={() => setSaved(true)}
          onClose={() => {
            setPoint(null);
            setDraft(null);
          }}
        />
      )}
    </div>
  );
}
