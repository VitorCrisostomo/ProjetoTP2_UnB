"use client";

import { ActionDialog } from "@/components/action-dialog";
import { field } from "@/lib/form";
import type { Occurrence, OccurrenceType, Position } from "@/lib/types";
import { createOccurrence, updateOccurrence } from "../actions";

/**
 * Diálogo para registrar (HU05) ou editar (HU06) uma ocorrência. Ao editar,
 * só tipo e descrição mudam; ao registrar, `point` é o local escolhido no mapa.
 */
export function OccurrenceForm({
  occurrence,
  point,
  types,
  draft,
  onChangeLocation,
  onSaved,
  onClose,
}: {
  occurrence?: Occurrence;
  point: Position;
  types: OccurrenceType[];
  draft?: FormData | null;
  onChangeLocation?: (draft: FormData) => void;
  onSaved: () => void;
  onClose: () => void;
}) {
  const typeId = draft ? field(draft, "tipo_id") : String(occurrence?.tipo_id ?? "");
  const description = draft ? field(draft, "descricao") : (occurrence?.descricao ?? "");

  return (
    <ActionDialog
      title={occurrence ? "Editar ocorrência" : "Nova ocorrência"}
      onClose={onClose}
      onConfirm={async (form) => {
        const values = {
          tipo_id: Number(form.get("tipo_id")),
          descricao: field(form, "descricao").trim(),
        };
        if (!values.tipo_id || !values.descricao)
          return { error: "Escolha o tipo e descreva a ocorrência." };
        const result = occurrence
          ? await updateOccurrence(occurrence.id, values)
          : await createOccurrence({
              ...values,
              latitude: point.lat,
              longitude: point.lng,
            });
        if (!result.error) onSaved();
        return result;
      }}
    >
      <p>
        Local selecionado · {point.lat.toFixed(5)}, {point.lng.toFixed(5)}
      </p>
      {onChangeLocation && (
        <button
          type="button"
          onClick={(event) => onChangeLocation(new FormData(event.currentTarget.form!))}
        >
          Alterar localização
        </button>
      )}
      <label>
        Tipo de ocorrência
        <select name="tipo_id" required defaultValue={typeId}>
          <option value="">Selecione o tipo</option>
          {types.map((type) => (
            <option key={type.id} value={type.id}>
              {type.nome}
            </option>
          ))}
        </select>
      </label>
      <label>
        Detalhes
        <textarea name="descricao" required rows={4} defaultValue={description} />
      </label>
    </ActionDialog>
  );
}
