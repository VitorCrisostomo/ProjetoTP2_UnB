"use client";

import { useState } from "react";
import { ActionDialog } from "@/components/action-dialog";
import type { Account } from "@/lib/types";
import { deleteUser, setRestriction } from "../actions";

/** Restrição (HU14) e exclusão da conta de outro usuário, com confirmação. */
export function UserActions({ user }: { user: Account }) {
  const [action, setAction] = useState<"restrict" | "delete" | null>(null);
  const restrictionLabel = user.restrita ? "Remover restrição" : "Restringir conta";

  return (
    <div className="actions">
      <button type="button" onClick={() => setAction("restrict")}>
        {restrictionLabel}
      </button>
      <button type="button" className="danger" onClick={() => setAction("delete")}>
        Excluir conta
      </button>
      {action && (
        <ActionDialog
          title={action === "delete" ? "Excluir conta" : restrictionLabel}
          onConfirm={() =>
            action === "delete"
              ? deleteUser(user.id)
              : setRestriction(user.id, !user.restrita)
          }
          onClose={() => setAction(null)}
        >
          <p>
            <strong>{user.nome}</strong> · {user.email}
          </p>
          <p>
            {action === "delete"
              ? "Confirma a exclusão permanente desta conta?"
              : "Confirma a alteração da restrição desta conta?"}
          </p>
        </ActionDialog>
      )}
    </div>
  );
}
