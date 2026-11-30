import { redirect } from "next/navigation";
import { readSession } from "@/features/conta/session";

export async function requireAdmin() {
  const account = await readSession();
  if (!account) redirect("/login");
  if (account.papel !== "administrador") redirect("/mapa");
  return account;
}
