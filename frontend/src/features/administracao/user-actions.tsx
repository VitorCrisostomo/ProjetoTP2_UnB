"use client";

import { useId, useRef, useState, useTransition } from "react";
import { manageUser } from "./manage-user";

export function UserActions({
  id,
  name,
  email,
  restricted,
}: {
  id: number;
  name: string;
  email: string;
  restricted: boolean;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const titleId = useId();
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState("");
  const [pending, startTransition] = useTransition();
  const restrictionLabel = restricted ? "Remover restrição" : "Restringir conta";
  const title = deleting ? "Excluir conta" : restrictionLabel;

  function open(remove: boolean) {
    setDeleting(remove);
    setError("");
    dialog.current?.showModal();
  }

  function confirm() {
    if (pending) return;
    startTransition(async () => {
      setError("");
      try {
        const result = await manageUser(id, deleting ? null : !restricted);
        if (result.error) setError(result.error);
        else dialog.current?.close();
      } catch {
        setError(
          "Não foi possível concluir a operação. Confira a lista antes de tentar novamente.",
        );
      }
    });
  }

  return (
    <div className="map-creation">
      <button type="button" onClick={() => open(false)}>
        {restrictionLabel}
      </button>
      <button type="button" onClick={() => open(true)}>
        Excluir conta
      </button>
      <dialog
        ref={dialog}
        className="occurrence-dialog"
        aria-labelledby={titleId}
        onCancel={(event) => {
          if (pending) event.preventDefault();
        }}
      >
        <h2 id={titleId}>{title}</h2>
        <p>
          <strong>{name}</strong> · {email}
        </p>
        <p>
          {deleting
            ? "Confirma a exclusão permanente desta conta?"
            : "Confirma a alteração da restrição desta conta?"}
        </p>
        {error && <p role="alert">{error}</p>}
        <footer>
          <button
            type="button"
            disabled={pending}
            onClick={() => dialog.current?.close()}
          >
            Cancelar
          </button>
          <button
            type="button"
            className="map-primary"
            disabled={pending}
            onClick={confirm}
          >
            {pending ? "Aguarde…" : "Confirmar"}
          </button>
        </footer>
      </dialog>
    </div>
  );
}
