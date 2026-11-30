"use client";

import { useEffect, useRef, useState } from "react";
import { manageOccurrence } from "@/features/ocorrencias/create-occurrence";
import type { Occurrence } from "@/features/ocorrencias/components/occurrence-list";

export function OccurrenceDeleteDialog({
  occurrence,
  onClose,
}: {
  occurrence: Occurrence;
  onClose: () => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    dialog.current?.showModal();
  }, []);

  async function confirm() {
    setPending(true);
    setError("");
    try {
      const result = await manageOccurrence(occurrence.id, null);
      if (result.error) setError(result.error);
      else onClose();
    } catch {
      setError(
        "Não foi possível concluir a exclusão. Confira a ocorrência antes de tentar novamente.",
      );
    } finally {
      setPending(false);
    }
  }

  return (
    <div className="map-creation">
      <dialog
        ref={dialog}
        className="occurrence-dialog"
        aria-labelledby="occurrence-delete-title"
        onCancel={(event) => {
          event.preventDefault();
          if (!pending) onClose();
        }}
      >
        <h2 id="occurrence-delete-title">Excluir ocorrência</h2>
        <p>
          <strong>{occurrence.tipo}</strong>
        </p>
        {occurrence.descricao && <p>{occurrence.descricao}</p>}
        <p>
          Registrada em{" "}
          {new Date(occurrence.criada_em).toLocaleDateString("pt-BR", {
            timeZone: "America/Sao_Paulo",
          })}
        </p>
        <p>
          Localização {occurrence.latitude.toFixed(5)},{" "}
          {occurrence.longitude.toFixed(5)}
        </p>
        <p>Confirma a exclusão? Esta ação é permanente.</p>
        {error && <p role="alert">{error}</p>}
        <footer>
          <button type="button" disabled={pending} onClick={onClose}>
            Cancelar
          </button>
          <button
            type="button"
            disabled={pending}
            className="map-primary"
            onClick={() => void confirm()}
          >
            {pending ? "Excluindo…" : "Confirmar exclusão"}
          </button>
        </footer>
      </dialog>
    </div>
  );
}
