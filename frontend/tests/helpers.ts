import type { Occurrence } from "@/lib/types";

/** Ocorrência completa a partir dos campos que interessam ao teste. */
export function occurrence(fields: Partial<Occurrence> & { id: number }): Occurrence {
  return {
    tipo: "Buraco",
    tipo_id: 1,
    autor_id: 1,
    autor_nome: null,
    descricao: "",
    latitude: -15.8,
    longitude: -47.9,
    criada_em: "2026-11-29T12:00:00Z",
    ...fields,
  };
}

/** Faz o <dialog> do jsdom abrir e fechar como no navegador. */
export function enableDialogs() {
  HTMLDialogElement.prototype.showModal = function (this: HTMLDialogElement) {
    this.open = true;
  };
  HTMLDialogElement.prototype.close = function (this: HTMLDialogElement) {
    this.open = false;
  };
}
