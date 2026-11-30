"use server";
import { cookies } from "next/headers";
import { backendUrl } from "@/lib/api/backend";

export type InboxItem = { id: number; mensagem: string };

async function inboxRequest(accountId: number, path: string, method: string) {
  const token = (await cookies()).get("session");
  if (!token) return null;
  const options = {
    headers: { Cookie: `session=${token.value}` },
    cache: "no-store",
  } as const;
  try {
    const account = await fetch(backendUrl("/conta"), options);
    if (!account.ok || ((await account.json()) as { id: number }).id !== accountId)
      return null;
    return await fetch(backendUrl(path), { ...options, method });
  } catch {
    return null;
  }
}

export async function loadInbox(accountId: number): Promise<InboxItem[] | null> {
  const response = await inboxRequest(accountId, "/notificacoes", "GET");
  if (!response?.ok) return null;
  const items = (await response.json()) as (InboxItem & { tipo: string })[];
  return items.filter((item) => item.tipo === "interesse");
}

export async function clearInbox(accountId: number, lastId: number): Promise<boolean> {
  if (!Number.isSafeInteger(lastId) || lastId < 1) return false;
  const response = await inboxRequest(
    accountId,
    `/notificacoes/interesse/ate/${lastId}`,
    "DELETE",
  );
  return response?.ok ?? false;
}
