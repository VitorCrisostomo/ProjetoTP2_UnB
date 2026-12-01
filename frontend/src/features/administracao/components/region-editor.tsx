"use client";

import { useState } from "react";
import { ActionDialog } from "@/components/action-dialog";
import { useMapClick, type ClickableMap } from "@/features/mapa/google-maps";
import { field } from "@/lib/form";
import type { Position, Region } from "@/lib/types";
import { createRegion, deleteRegion } from "../actions";

/**
 * Cria uma região a partir de dois cantos opostos clicados no mapa, ou confirma
 * a exclusão da região escolhida no mapa (HU18).
 */
export function RegionEditor({
  map,
  deleting,
  clearDeletion,
}: {
  map: ClickableMap;
  deleting: Region | null;
  clearDeletion: () => void;
}) {
  const [selecting, setSelecting] = useState(false);
  const [first, setFirst] = useState<Position | null>(null);
  const [bounds, setBounds] = useState<Omit<Region, "id" | "nome"> | null>(null);
  const [error, setError] = useState("");

  function reset() {
    setSelecting(false);
    setFirst(null);
    setBounds(null);
    setError("");
  }

  useMapClick(
    map,
    selecting
      ? (point) => {
          if (!first) return setFirst(point);
          if (first.lat === point.lat || first.lng === point.lng)
            return setError("Escolha um canto oposto que defina uma área.");
          setBounds({
            lat_min: Math.min(first.lat, point.lat),
            lat_max: Math.max(first.lat, point.lat),
            lon_min: Math.min(first.lng, point.lng),
            lon_max: Math.max(first.lng, point.lng),
          });
          setSelecting(false);
        }
      : null,
  );

  return (
    <div className="actions">
      {selecting ? (
        <>
          <span role="status">
            {first
              ? "Clique no canto oposto da região."
              : "Clique no primeiro canto da região."}
          </span>
          <button type="button" onClick={reset}>
            Cancelar
          </button>
          {error && <p role="alert">{error}</p>}
        </>
      ) : (
        <button type="button" className="primary" onClick={() => setSelecting(true)}>
          Adicionar região
        </button>
      )}
      {bounds && (
        <ActionDialog
          title="Adicionar região"
          confirmLabel="Salvar região"
          onClose={reset}
          onConfirm={async (form) => {
            const nome = field(form, "nome").trim();
            return nome
              ? createRegion({ ...bounds, nome })
              : { error: "Informe o nome da região." };
          }}
        >
          <label>
            Nome da região
            <input name="nome" required />
          </label>
        </ActionDialog>
      )}
      {deleting && (
        <ActionDialog
          title="Excluir região"
          confirmLabel="Confirmar exclusão"
          onClose={clearDeletion}
          onConfirm={() => deleteRegion(deleting.id)}
        >
          <p>
            Confirma a exclusão da região <strong>{deleting.nome}</strong>?
          </p>
        </ActionDialog>
      )}
    </div>
  );
}
