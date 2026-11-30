"use client";

import { useEffect, useRef, useState } from "react";
import {
  createOccurrence,
  manageOccurrence,
  type OccurrenceType,
} from "@/features/ocorrencias/create-occurrence";

type Position = { lat: number; lng: number };
export type SelectableMap = {
  addListener(
    event: "click",
    handler: (event: { latLng: { toJSON(): Position } | null }) => void,
  ): { remove(): void };
};

export function OccurrenceCreator({
  map,
  occurrence,
  types,
}: {
  map?: SelectableMap;
  occurrence?: import("@/features/ocorrencias/components/occurrence-list").Occurrence;
  types: OccurrenceType[] | null;
}) {
  const [mode, setMode] = useState<"edit" | "delete">("edit");
  const [selecting, setSelecting] = useState(false);
  const [point, setPoint] = useState<Position | null>(null);
  const [type, setType] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);
  const [saving, setSaving] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!selecting || !map) return;
    const listener = map.addListener("click", ({ latLng }) => {
      if (!latLng) return;
      setPoint(latLng.toJSON());
      setSelecting(false);
    });
    return () => listener.remove();
  }, [map, selecting]);

  useEffect(() => {
    if (point) dialog.current?.showModal();
  }, [point]);

  function close() {
    dialog.current?.close();
    setPoint(null);
    setSelecting(false);
    setType("");
    setDescription("");
    setError("");
    trigger.current?.focus();
  }

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!point || saving || (mode !== "delete" && (!type || !description.trim())))
      return;
    setSaving(true);
    try {
      const result = occurrence
        ? await manageOccurrence(
            occurrence.id,
            mode === "delete"
              ? null
              : { tipo_id: Number(type), descricao: description.trim() },
          )
        : await createOccurrence({
            tipo_id: Number(type),
            descricao: description.trim(),
            latitude: point.lat,
            longitude: point.lng,
          });
      if (result.error) setError(result.error);
      else {
        close();
        setSuccess(true);
      }
    } catch {
      setError("Falha de conexão. Verifique a listagem antes de tentar novamente.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="map-creation">
      {occurrence ? (
        <>
          {(["edit", "delete"] as const).map((action) => (
            <button
              type="button"
              key={action}
              onClick={() => {
                setMode(action);
                setType(String(occurrence.tipo_id ?? ""));
                setDescription(occurrence.descricao ?? "");
                setSuccess(false);
                setPoint({ lat: occurrence.latitude, lng: occurrence.longitude });
              }}
            >
              {action === "edit" ? "Editar" : "Excluir"}
            </button>
          ))}
        </>
      ) : (
        <button
          className="map-primary"
          ref={trigger}
          type="button"
          disabled={!types?.length}
          hidden={selecting}
          onClick={() => {
            setSuccess(false);
            setSelecting(true);
          }}
        >
          Adicionar ocorrência
        </button>
      )}
      {!types ? (
        <span role="alert">Não foi possível carregar os tipos de ocorrência.</span>
      ) : (
        types.length === 0 && <span>Nenhum tipo de ocorrência ativo.</span>
      )}
      {selecting && (
        <>
          <span role="status">Selecione no mapa a localização da ocorrência.</span>
          <button type="button" onClick={close}>
            Cancelar
          </button>
        </>
      )}
      {success && (
        <span role="status">
          {occurrence ? "Alteração salva." : "Ocorrência registrada."}
        </span>
      )}
      {point && (
        <dialog
          className="occurrence-dialog"
          ref={dialog}
          aria-labelledby={`title-${occurrence?.id ?? "new"}`}
          onCancel={(event) => {
            event.preventDefault();
            if (!saving) close();
          }}
        >
          <h2 id={`title-${occurrence?.id ?? "new"}`}>
            {occurrence
              ? mode === "edit"
                ? "Editar ocorrência"
                : "Excluir ocorrência"
              : "Nova ocorrência"}
          </h2>
          <p>
            Local selecionado · {point.lat.toFixed(5)}, {point.lng.toFixed(5)}
          </p>
          {!occurrence && (
            <button
              type="button"
              disabled={saving}
              onClick={() => {
                dialog.current?.close();
                setPoint(null);
                setError("");
                setSelecting(true);
              }}
            >
              Alterar localização
            </button>
          )}
          <form onSubmit={(event) => void submit(event)}>
            {mode === "delete" ? (
              <p>Confirma a exclusão de {occurrence?.tipo}? Esta ação é permanente.</p>
            ) : (
              <>
                <label>
                  Tipo de ocorrência
                  <select
                    required
                    value={type}
                    onChange={(e) => setType(e.target.value)}
                  >
                    <option value="">Selecione o tipo</option>
                    {types?.map((t) => (
                      <option key={t.id} value={t.id}>
                        {t.nome}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Detalhes
                  <textarea
                    required
                    rows={4}
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                  />
                </label>
              </>
            )}
            {error && <p role="alert">{error}</p>}
            <footer>
              <button type="button" disabled={saving} onClick={close}>
                Cancelar
              </button>
              <button
                className="map-primary"
                type="submit"
                disabled={
                  saving || (mode !== "delete" && (!type || !description.trim()))
                }
              >
                {saving ? "Registrando…" : "Confirmar"}
              </button>
            </footer>
          </form>
        </dialog>
      )}
    </div>
  );
}
