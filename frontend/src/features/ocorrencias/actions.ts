"use server";

import { revalidatePath } from "next/cache";
import {
  backendUrl,
  errorMessage,
  getJson,
  send,
  SESSION_EXPIRED,
  sessionHeaders,
} from "@/lib/api";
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

/** Operações de acompanhamento: passar a acompanhar ou deixar de acompanhar. */
export type FollowOperation = "acompanhar" | "deixar";

/**
 * Resultado do acompanhamento: `following` traz o estado confirmado pelo
 * backend (inclusive em 409 e 404), `message` o sucesso e `error` a falha.
 */
export type FollowResult = { following?: boolean; message?: string; error?: string };

const followMessages = {
  acompanhar: "Ocorrência acompanhada com sucesso.",
  deixar: "Acompanhamento removido com sucesso.",
};

/**
 * Acompanha ou deixa de acompanhar uma ocorrência de outro usuário (HU16).
 * Uma chamada faz uma única operação; operação ou `id` inválidos são
 * rejeitados sem consultar o backend. Sem `revalidate`, as páginas não são
 * recarregadas (usado no balão do mapa).
 */
export async function followOccurrence(
  id: number,
  operation: FollowOperation,
  { revalidate = true } = {},
): Promise<FollowResult> {
  if (!Number.isSafeInteger(id) || id <= 0 || !(operation in followMessages))
    return { error: "Operação inválida." };
  const headers = await sessionHeaders();
  if (!headers) return { error: SESSION_EXPIRED };
  const follow = operation === "acompanhar";
  const fallback = "Não foi possível alterar o acompanhamento.";
  let result: FollowResult;
  try {
    const response = await fetch(backendUrl(`/ocorrencias/${id}/acompanhamento`), {
      method: follow ? "POST" : "DELETE",
      headers,
    });
    if (response.status === 401) return { error: SESSION_EXPIRED };
    const error = response.ok ? "" : await errorMessage(response, fallback);
    if (response.ok) result = { following: follow, message: followMessages[operation] };
    else if (response.status === 409) result = { following: true, error };
    else if (!follow && error === "Acompanhamento não encontrado.")
      result = { following: false, error };
    else return { error };
  } catch {
    return { error: fallback };
  }
  if (revalidate) revalidatePath("/", "layout");
  return result;
}
