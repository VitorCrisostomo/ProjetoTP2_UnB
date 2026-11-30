"use server";
import { cookies } from "next/headers";
import { backendUrl } from "@/lib/api/backend";

export type InboxItem = { id: number; mensagem: string };

export async function loadInbox(accountId: number): Promise<InboxItem[] | null> {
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
    const response = await fetch(backendUrl("/notificacoes"), options);
    return response.ok ? ((await response.json()) as InboxItem[]) : null;
  } catch {
    return null;
  }
}
