"use server";

import { getJson, send, sessionHeaders } from "@/lib/api";
import type { Vote, VoteSummary } from "@/lib/types";

/** Campos editáveis de uma ocorrência. */
export type OccurrenceDraft = { tipo_id: number; descricao: string };

/** Registra uma ocorrência no ponto escolhido (HU05). */
export async function createOccurrence(
  draft: OccurrenceDraft & { latitude: number; longitude: number },
) {
  return send("/ocorrencias", "POST", draft);
}

/** Altera tipo e descrição de uma ocorrência própria (HU06). */
export async function updateOccurrence(id: number, draft: OccurrenceDraft) {
  return send(`/ocorrencias/${id}`, "PUT", draft);
}

/** Exclui uma ocorrência própria ou, para a moderação, de outro autor (HU06, HU13). */
export async function deleteOccurrence(id: number) {
  return send(`/ocorrencias/${id}`, "DELETE", { confirmar: true });
}

/**
 * Registra (`1` ou `-1`) ou retira (`null`) o voto da conta, se `vote` for
 * informado, e devolve o resumo atualizado dos votos (HU12).
 */
export async function occurrenceVotes(id: number, vote?: Vote) {
  const path = `/ocorrencias/${id}/votos`;
  if (vote !== undefined)
    await send(path, vote ? "POST" : "DELETE", vote ? { valor: vote } : undefined, {
      revalidate: false,
    });
  const auth = (await sessionHeaders()) !== null;
  return getJson<VoteSummary>(path, { auth });
}
