"use server";

import { revalidatePath } from "next/cache";
import { cookies } from "next/headers";
import { backendUrl } from "@/lib/api/backend";

export async function manageType(id: number | null, name: string | null) {
  if (id !== null && (!Number.isSafeInteger(id) || id < 1))
    return { error: "Tipo inválido." };
  if (name === null ? id === null : typeof name !== "string" || !name.trim())
    return { error: "Informe o nome do tipo." };
  const session = (await cookies()).get("session");
  if (!session) return { error: "Sua sessão expirou. Entre novamente." };
  const path =
    id === null ? "/tipos" : `/tipos/${id}${name === null ? "/desativar" : ""}`;
  const fallback = "Não foi possível salvar a alteração.";
  try {
    const response = await fetch(backendUrl(path), {
      method: id !== null && name !== null ? "PUT" : "POST",
      headers: {
        Cookie: `session=${session.value}`,
        "Content-Type": "application/json",
      },
      body: name === null ? undefined : JSON.stringify({ nome: name.trim() }),
    });
    if (!response.ok) {
      const data = (await response.json()) as { erro?: unknown } | null;
      return { error: typeof data?.erro === "string" ? data.erro : fallback };
    }
  } catch {
    return { error: fallback };
  }
  for (const page of [
    "/administracao/regioes",
    "/mapa",
    "/conta",
    "/ocorrencias",
    "/estatisticas",
  ])
    revalidatePath(page);
  return {};
}
