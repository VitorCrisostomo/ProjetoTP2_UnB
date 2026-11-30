"use server";

import { revalidatePath } from "next/cache";
import { cookies } from "next/headers";
import { backendUrl } from "@/lib/api/backend";

export async function manageUser(
  id: number,
  restriction: boolean | null,
): Promise<{ error?: string }> {
  if (
    !Number.isSafeInteger(id) ||
    id < 1 ||
    (restriction !== null && typeof restriction !== "boolean")
  )
    return { error: "Dados inválidos." };

  const session = (await cookies()).get("session");
  if (!session) return { error: "Sua sessão expirou. Entre novamente." };

  const deleting = restriction === null;
  const path = `/contas/${id}${deleting ? "" : "/restricao"}`;
  const fallback = "Não foi possível alterar a conta.";
  try {
    const response = await fetch(backendUrl(path), {
      method: deleting ? "DELETE" : "PUT",
      headers: {
        "Content-Type": "application/json",
        Cookie: `session=${session.value}`,
      },
      body: JSON.stringify(deleting ? { confirmar: true } : { restrita: restriction }),
    });
    if (!response.ok) {
      const data = (await response.json()) as { erro?: unknown };
      return { error: typeof data.erro === "string" ? data.erro : fallback };
    }
  } catch {
    return { error: fallback };
  }

  revalidatePath("/administracao/usuarios");
  return {};
}
