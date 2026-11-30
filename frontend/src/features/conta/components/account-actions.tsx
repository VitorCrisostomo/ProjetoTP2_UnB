"use client";

import { useRef, useState, useTransition, type FormEvent } from "react";
import { deleteAccount, updateAccount } from "../auth-actions";

export function AccountActions({ name, email }: { name: string; email: string }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [mode, setMode] = useState<"edit" | "delete">("edit");
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(false);
  const [pending, startTransition] = useTransition();
  const editing = mode === "edit";

  function open(next: typeof mode) {
    setMode(next);
    setError("");
    setSaved(false);
    dialog.current?.showModal();
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending) return;
    const form = new FormData(event.currentTarget);
    setError("");
    startTransition(async () => {
      const result = editing ? await updateAccount(form) : await deleteAccount();
      if (result.error) setError(result.error);
      else {
        dialog.current?.close();
        setSaved(editing);
      }
    });
  }

  return (
    <div className="map-creation">
      <button type="button" onClick={() => open("edit")}>
        Editar conta
      </button>
      <button type="button" onClick={() => open("delete")}>
        Excluir conta
      </button>
      {saved && <span role="status">Conta atualizada.</span>}
      <dialog
        ref={dialog}
        className="occurrence-dialog"
        aria-labelledby="account-action-title"
        onCancel={(event) => {
          if (pending) event.preventDefault();
        }}
        onClose={() => dialog.current?.querySelector("form")?.reset()}
      >
        <h2 id="account-action-title">{editing ? "Editar conta" : "Excluir conta"}</h2>
        <form key={mode} className="auth-form" onSubmit={submit}>
          {editing ? (
            <>
              <label>
                Nome
                <input name="nome" autoComplete="name" defaultValue={name} required />
              </label>
              <label>
                E-mail
                <input
                  name="email"
                  type="email"
                  autoComplete="email"
                  defaultValue={email}
                  required
                />
              </label>
              <label>
                Nova senha (opcional)
                <input
                  name="senha"
                  type="password"
                  autoComplete="new-password"
                  minLength={8}
                />
              </label>
            </>
          ) : (
            <p>
              A exclusão é permanente e encerra sua sessão. Deseja excluir sua conta?
            </p>
          )}
          {error && <p role="alert">{error}</p>}
          <footer>
            <button
              type="button"
              disabled={pending}
              onClick={() => dialog.current?.close()}
            >
              Cancelar
            </button>
            <button className="map-primary" type="submit" disabled={pending}>
              {pending
                ? "Aguarde…"
                : editing
                  ? "Salvar alterações"
                  : "Confirmar exclusão"}
            </button>
          </footer>
        </form>
      </dialog>
    </div>
  );
}
