import { redirect } from "next/navigation";
import { readSession } from "@/features/conta/data";
import { getList } from "@/lib/api";
import type { Account } from "@/lib/types";

/** Conta administradora da sessão; redireciona visitantes e usuários comuns. */
export async function requireAdmin() {
  const account = await readSession();
  if (!account) redirect("/login");
  if (account.papel !== "administrador") redirect("/mapa");
  return account;
}

/** Contas cadastradas, com papel e restrição (HU14). */
export const loadUsers = () => getList<Account>("/contas", { auth: true });
