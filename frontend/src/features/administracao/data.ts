import { redirect } from "next/navigation";
import { readSession } from "@/features/conta/data";
import {
  backendUrl,
  errorMessage,
  getList,
  SESSION_EXPIRED,
  sessionHeaders,
} from "@/lib/api";
import type { Account, Report } from "@/lib/types";

/** Conta administradora da sessão; redireciona visitantes e usuários comuns. */
export async function requireAdmin() {
  const account = await readSession();
  if (!account) redirect("/login");
  if (account.papel !== "administrador") redirect("/mapa");
  return account;
}

/** Contas cadastradas, com papel e restrição (HU14). */
export const loadUsers = () => getList<Account>("/contas", { auth: true });

/**
 * Relatório do período `inicio`–`fim` (`AAAA-MM-DD`) (HU17), ou a mensagem de
 * erro devolvida pelo backend.
 */
export async function loadReport(
  inicio: string,
  fim: string,
): Promise<{ report: Report } | { error: string }> {
  const fallback = "Não foi possível gerar o relatório.";
  const headers = await sessionHeaders();
  if (!headers) return { error: SESSION_EXPIRED };
  const query = new URLSearchParams({ inicio, fim });
  try {
    const response = await fetch(backendUrl(`/ocorrencias/relatorio?${query}`), {
      headers,
      cache: "no-store",
    });
    if (response.status === 401) return { error: SESSION_EXPIRED };
    if (!response.ok) return { error: await errorMessage(response, fallback) };
    return { report: (await response.json()) as Report };
  } catch {
    return { error: fallback };
  }
}
