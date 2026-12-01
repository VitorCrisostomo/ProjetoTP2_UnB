"use server";

import { send } from "@/lib/api";
import type { Region } from "@/lib/types";

/** Cadastra uma região permitida (HU18). */
export async function createRegion(region: Omit<Region, "id">) {
  return send("/regioes", "POST", region);
}

/** Exclui uma região permitida (HU18). */
export async function deleteRegion(id: number) {
  return send(`/regioes/${id}`, "DELETE", { confirmar: true });
}

/** Cadastra (sem `id`) ou renomeia um tipo de ocorrência (HU15). */
export async function saveType(id: number | null, nome: string) {
  return id === null
    ? send("/tipos", "POST", { nome })
    : send(`/tipos/${id}`, "PUT", { nome });
}

/** Desativa um tipo, preservando as ocorrências que o usam (HU15). */
export async function deactivateType(id: number) {
  return send(`/tipos/${id}/desativar`, "POST");
}

/** Aplica ou remove a restrição de uma conta (HU14). */
export async function setRestriction(id: number, restrita: boolean) {
  return send(`/contas/${id}/restricao`, "PUT", { restrita });
}

/** Exclui a conta de outro usuário. */
export async function deleteUser(id: number) {
  return send(`/contas/${id}`, "DELETE", { confirmar: true });
}
