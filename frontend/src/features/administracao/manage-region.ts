"use server";

import { cookies } from "next/headers";
import { revalidatePath } from "next/cache";
import { backendUrl } from "@/lib/api/backend";
import type { Region } from "@/features/mapa/load-regions";

export async function manageRegion(
  region: Omit<Region, "id"> | number,
): Promise<{ error?: string }> {
  const deleting = typeof region === "number";
  if (deleting && (!Number.isSafeInteger(region) || region < 1))
    return { error: "Região inválida." };
  const session = (await cookies()).get("session");
  if (!session) return { error: "Sua sessão expirou. Entre novamente." };
  const fallback = "Não foi possível salvar a alteração da região.";
  try {
    const response = await fetch(
      backendUrl(deleting ? `/regioes/${region}` : "/regioes"),
      {
        method: deleting ? "DELETE" : "POST",
        headers: {
          "Content-Type": "application/json",
          Cookie: `session=${session.value}`,
        },
        body: JSON.stringify(deleting ? { confirmar: true } : region),
      },
    );
    if (!response.ok) {
      const data = (await response.json()) as { erro?: unknown };
      return { error: typeof data.erro === "string" ? data.erro : fallback };
    }
  } catch {
    return { error: fallback };
  }
  for (const path of ["/administracao/regioes", "/mapa", "/estatisticas"])
    revalidatePath(path);
  return {};
}
