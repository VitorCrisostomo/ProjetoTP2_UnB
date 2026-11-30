"use client";

import { useRef, useState, useTransition } from "react";
import type { OccurrenceType } from "@/features/ocorrencias/create-occurrence";
import { manageType } from "./manage-type";

export function TypeList({ types }: { types: OccurrenceType[] | null }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [selected, setSelected] = useState<OccurrenceType | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [name, setName] = useState("");
  const [error, setError] = useState("");
  const [pending, startTransition] = useTransition();
  function open(type: OccurrenceType | null, remove = false) {
    setSelected(type);
    setDeleting(remove);
    setName(type?.nome ?? "");
    setError("");
    dialog.current?.showModal();
  }
  return (
    <section aria-labelledby="type-list-title">
      <h2 id="type-list-title">Tipos de ocorrência permitidos</h2>
      <div className="map-creation">
        <button type="button" className="map-primary" onClick={() => open(null)}>
          Adicionar tipo de ocorrência
        </button>
      </div>
      {types === null ? (
        <p role="alert">Não foi possível carregar os tipos.</p>
      ) : types.length === 0 ? (
        <p>Nenhum tipo de ocorrência permitido.</p>
      ) : (
        <section
          className="occurrence-results type-results"
          aria-label="Lista de tipos de ocorrência"
          tabIndex={0}
        >
          <ul className="occurrence-list">
            {types.map((type) => (
              <li key={type.id} className="occurrence-card">
                <strong>{type.nome}</strong>
                <div className="map-creation">
                  <button type="button" onClick={() => open(type)}>
                    Editar
                  </button>
                  <button type="button" onClick={() => open(type, true)}>
                    Excluir
                  </button>
                </div>
              </li>
            ))}
          </ul>
        </section>
      )}
      <dialog
        ref={dialog}
        className="occurrence-dialog"
        aria-labelledby="type-title"
        onCancel={(e) => {
          if (pending) e.preventDefault();
        }}
      >
        <h2 id="type-title">
          {deleting
            ? "Excluir tipo de ocorrência"
            : selected
              ? "Editar tipo de ocorrência"
              : "Adicionar tipo de ocorrência"}
        </h2>
        <form
          className="auth-form"
          onSubmit={(e) => {
            e.preventDefault();
            if (pending) return;
            startTransition(async () => {
              try {
                const result = await manageType(
                  selected?.id ?? null,
                  deleting ? null : name,
                );
                if (result.error) setError(result.error);
                else dialog.current?.close();
              } catch {
                setError("Não foi possível concluir a operação.");
              }
            });
          }}
        >
          {deleting ? (
            <p>
              Excluir o tipo {selected?.nome} para novos registros? As ocorrências
              existentes serão preservadas.
            </p>
          ) : (
            <label>
              Nome do tipo
              <input required value={name} onChange={(e) => setName(e.target.value)} />
            </label>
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
            <button
              className="map-primary"
              disabled={pending || (!deleting && !name.trim())}
            >
              {deleting ? "Confirmar exclusão" : "Salvar"}
            </button>
          </footer>
        </form>
      </dialog>
    </section>
  );
}
