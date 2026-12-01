"use client";

import { useState } from "react";
import { ActionDialog } from "@/components/action-dialog";
import type { Account } from "@/lib/types";
import { deleteAccount, updateAccount } from "../actions";

/** Botões e diálogos para editar (HU04) ou excluir (HU03) a própria conta. */
export function AccountActions({ account }: { account: Account }) {
  const [dialog, setDialog] = useState<"edit" | "delete" | null>(null);
  const [saved, setSaved] = useState(false);

  return (
    <div className="actions">
      <button type="button" onClick={() => setDialog("edit")}>
        Editar conta
      </button>
      <button type="button" onClick={() => setDialog("delete")}>
        Excluir conta
      </button>
      {saved && <span role="status">Conta atualizada.</span>}
      {dialog === "edit" && (
        <ActionDialog
          title="Editar conta"
          confirmLabel="Salvar alterações"
          onConfirm={async (form) => {
            const result = await updateAccount(form);
            setSaved(!result.error);
            return result;
          }}
          onClose={() => setDialog(null)}
        >
          <label>
            Nome
            <input
              name="nome"
              autoComplete="name"
              defaultValue={account.nome}
              required
            />
          </label>
          <label>
            E-mail
            <input
              name="email"
              type="email"
              autoComplete="email"
              defaultValue={account.email}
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
        </ActionDialog>
      )}
      {dialog === "delete" && (
        <ActionDialog
          title="Excluir conta"
          confirmLabel="Confirmar exclusão"
          onConfirm={deleteAccount}
          onClose={() => setDialog(null)}
        >
          <p>A exclusão é permanente e encerra sua sessão. Deseja excluir sua conta?</p>
        </ActionDialog>
      )}
    </div>
  );
}
