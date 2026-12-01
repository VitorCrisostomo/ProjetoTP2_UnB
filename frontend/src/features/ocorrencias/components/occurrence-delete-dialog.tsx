"use client";

import { ActionDialog } from "@/components/action-dialog";
import { formatDate, formatPosition } from "@/lib/format";
import type { Occurrence } from "@/lib/types";
import { deleteOccurrence } from "../actions";

/** Mostra os dados da ocorrência e pede confirmação antes de excluí-la (HU06, HU13). */
export function OccurrenceDeleteDialog({
  occurrence,
  onClose,
}: {
  occurrence: Occurrence;
  onClose: () => void;
}) {
  return (
    <ActionDialog
      title="Excluir ocorrência"
      confirmLabel="Confirmar exclusão"
      onConfirm={() => deleteOccurrence(occurrence.id)}
      onClose={onClose}
    >
      <p>
        <strong>{occurrence.tipo}</strong>
      </p>
      {occurrence.descricao && <p>{occurrence.descricao}</p>}
      <p>Registrada em {formatDate(occurrence.criada_em)}</p>
      <p>Localização {formatPosition(occurrence.latitude, occurrence.longitude)}</p>
      <p>Confirma a exclusão? Esta ação é permanente.</p>
    </ActionDialog>
  );
}
