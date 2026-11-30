"use client";

import { useEffect, useRef, useState } from "react";
import type { SelectableMap } from "@/features/ocorrencias/components/occurrence-creator";
import type { Region } from "@/features/mapa/load-regions";
import { manageRegion } from "./manage-region";

type Position = { lat: number; lng: number };
type Bounds = Omit<Region, "nome" | "id">;

export function RegionEditor({
  map,
  deleting,
  clearDeletion,
}: {
  map: SelectableMap;
  deleting: Region | null;
  clearDeletion: () => void;
}) {
  const [selecting, setSelecting] = useState(false);
  const [first, setFirst] = useState<Position | null>(null);
  const [bounds, setBounds] = useState<Bounds | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    if (!selecting || deleting) return;
    const listener = map.addListener("click", ({ latLng }) => {
      if (!latLng) return;
      const point = latLng.toJSON();
      if (!first) {
        setFirst(point);
        return;
      }
      if (first.lat === point.lat || first.lng === point.lng) {
        setError("Escolha um canto oposto que defina uma área.");
        return;
      }
      setError("");
      setBounds({
        lat_min: Math.min(first.lat, point.lat),
        lat_max: Math.max(first.lat, point.lat),
        lon_min: Math.min(first.lng, point.lng),
        lon_max: Math.max(first.lng, point.lng),
      });
      setSelecting(false);
    });
    return () => listener.remove();
  }, [selecting, first, map, deleting]);
  useEffect(() => {
    if (bounds || deleting) dialog.current?.showModal();
  }, [bounds, deleting]);
  function close() {
    dialog.current?.close();
    clearDeletion();
    setSelecting(false);
    setFirst(null);
    setBounds(null);
    setError("");
  }
  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const value = new FormData(event.currentTarget).get("nome");
    const name = typeof value === "string" ? value.trim() : "";
    if (busy || (!deleting && !bounds)) return;
    if (!deleting && !name) {
      setError("Informe o nome da região.");
      return;
    }
    setBusy(true);
    try {
      const result = await manageRegion(
        deleting ? deleting.id : { ...bounds!, nome: name },
      );
      if (result.error) setError(result.error);
      else close();
    } catch {
      setError("Falha ao salvar. Confira as regiões antes de tentar novamente.");
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="map-creation">
      {selecting ? (
        <>
          <span role="status">
            {first
              ? "Clique no canto oposto da região."
              : "Clique no primeiro canto da região."}
          </span>
          <button type="button" onClick={close}>
            Cancelar
          </button>
        </>
      ) : (
        <button
          className="map-primary"
          type="button"
          onClick={() => setSelecting(true)}
        >
          Adicionar região
        </button>
      )}
      {selecting && error && <p role="alert">{error}</p>}
      {(bounds || deleting) && (
        <dialog
          className="occurrence-dialog"
          ref={dialog}
          aria-labelledby="region-title"
          onCancel={(e) => {
            e.preventDefault();
            if (!busy) close();
          }}
        >
          <h2 id="region-title">{deleting ? "Excluir região" : "Adicionar região"}</h2>
          <form onSubmit={(e) => void submit(e)}>
            {deleting ? (
              <p>
                Confirma a exclusão da região <strong>{deleting.nome}</strong>?
              </p>
            ) : (
              <label>
                Nome da região
                <input name="nome" required />
              </label>
            )}
            {error && <p role="alert">{error}</p>}
            <footer>
              <button type="button" disabled={busy} onClick={close}>
                Cancelar
              </button>
              <button className="map-primary" type="submit" disabled={busy}>
                {busy ? "Aguarde…" : deleting ? "Confirmar exclusão" : "Salvar região"}
              </button>
            </footer>
          </form>
        </dialog>
      )}
    </div>
  );
}
