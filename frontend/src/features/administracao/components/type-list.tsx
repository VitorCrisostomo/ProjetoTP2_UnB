"use client";

import { useState } from "react";
import { ActionDialog } from "@/components/action-dialog";
import { field } from "@/lib/form";
import type { OccurrenceType } from "@/lib/types";
import { deactivateType, saveType } from "../actions";

type Editing = { type: OccurrenceType | null; remove: boolean };

/** Lista de tipos ativos com cadastro, edição e desativação (HU15). */
export function TypeList({ types }: { types: OccurrenceType[] | null }) {
  const [editing, setEditing] = useState<Editing | null>(null);

  return (
    <section aria-labelledby="type-list-title">
      <h2 id="type-list-title">Tipos de ocorrência permitidos</h2>
      <div className="actions">
        <button
          type="button"
          className="primary"
          onClick={() => setEditing({ type: null, remove: false })}
        >
          Adicionar tipo de ocorrência
        </button>
      </div>
      {types === null ? (
        <p role="alert">Não foi possível carregar os tipos.</p>
      ) : types.length === 0 ? (
        <p>Nenhum tipo de ocorrência permitido.</p>
      ) : (
        <section
          className="scroll"
          aria-label="Lista de tipos de ocorrência"
          tabIndex={0}
        >
          <ul className="list">
            {types.map((type) => (
              <li key={type.id} className="card">
                <strong>{type.nome}</strong>
                <div className="actions">
                  <button
                    type="button"
                    onClick={() => setEditing({ type, remove: false })}
                  >
                    Editar
                  </button>
                  <button
                    type="button"
                    className="danger"
                    onClick={() => setEditing({ type, remove: true })}
                  >
                    Excluir
                  </button>
                </div>
              </li>
            ))}
          </ul>
        </section>
      )}
      {editing?.remove && editing.type && (
        <ActionDialog
          title="Excluir tipo de ocorrência"
          confirmLabel="Confirmar exclusão"
          onConfirm={() => deactivateType(editing.type!.id)}
          onClose={() => setEditing(null)}
        >
          <p>
            Excluir o tipo {editing.type.nome} para novos registros? As ocorrências
            existentes serão preservadas.
          </p>
        </ActionDialog>
      )}
      {editing && !editing.remove && (
        <ActionDialog
          title={
            editing.type ? "Editar tipo de ocorrência" : "Adicionar tipo de ocorrência"
          }
          confirmLabel="Salvar"
          onConfirm={async (form) => {
            const name = field(form, "nome").trim();
            if (!name) return { error: "Informe o nome do tipo." };
            return saveType(editing.type?.id ?? null, name);
          }}
          onClose={() => setEditing(null)}
        >
          <label>
            Nome do tipo
            <input name="nome" required defaultValue={editing.type?.nome} />
          </label>
        </ActionDialog>
      )}
    </section>
  );
}
