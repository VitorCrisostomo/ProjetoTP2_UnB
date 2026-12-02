"use client";

import {
  useEffect,
  useId,
  useRef,
  useState,
  useTransition,
  type ReactNode,
} from "react";
import type { ActionResult } from "@/lib/api";

/**
 * Diálogo modal de confirmação usado por todas as ações que alteram dados.
 * Fica aberto enquanto montado; `onConfirm` recebe os campos do formulário e,
 * se não houver erro, o diálogo chama `onClose`.
 */
export function ActionDialog({
  title,
  confirmLabel = "Confirmar",
  onConfirm,
  onClose,
  children,
}: {
  title: string;
  confirmLabel?: string;
  onConfirm: (form: FormData) => Promise<ActionResult>;
  onClose: () => void;
  children?: ReactNode;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const titleId = useId();
  const [error, setError] = useState("");
  const [pending, startTransition] = useTransition();

  useEffect(() => {
    const element = dialog.current;
    element?.showModal();
    return () => element?.close();
  }, []);

  function cancel() {
    if (!pending) onClose();
  }

  return (
    <dialog
      ref={dialog}
      className="dialog"
      aria-labelledby={titleId}
      onCancel={(event) => {
        event.preventDefault();
        cancel();
      }}
    >
      <h2 id={titleId}>{title}</h2>
      <form
        className="form"
        onSubmit={(event) => {
          event.preventDefault();
          const form = new FormData(event.currentTarget);
          startTransition(async () => {
            setError("");
            const result = await onConfirm(form).catch(() => ({
              error: "Não foi possível concluir a operação. Tente novamente.",
            }));
            const { error } = result;
            // Atualizações após `await` saem da transição; reabri-la faz o erro
            // aparecer junto com o botão reabilitado, e não enquanto `pending`.
            if (error) startTransition(() => setError(error));
            else onClose();
          });
        }}
      >
        {children}
        {error && <p role="alert">{error}</p>}
        <footer className="actions">
          <button type="button" disabled={pending} onClick={cancel}>
            Cancelar
          </button>
          <button type="submit" className="primary" disabled={pending}>
            {pending ? "Aguarde…" : confirmLabel}
          </button>
        </footer>
      </form>
    </dialog>
  );
}
