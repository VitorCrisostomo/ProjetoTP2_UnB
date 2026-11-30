"use server";

import { revalidatePath } from "next/cache";
import { cookies } from "next/headers";
import { backendUrl } from "@/lib/api/backend";

export type OccurrenceType = { id: number; nome: string };
export async function loadTypes(): Promise<OccurrenceType[] | null> {
  try {
    const response = await fetch(backendUrl("/tipos"), { cache: "no-store" });
    if (response.ok) {
      const data: unknown = await response.json();
      if (Array.isArray(data)) return data as OccurrenceType[];
    }
  } catch {
    // O mapa público continua disponível quando o catálogo não responde.
  }
  return null;
}

export async function createOccurrence({
  tipo_id,
  descricao,
  latitude,
  longitude,
}: {
  tipo_id: number;
  descricao: string;
  latitude: number;
  longitude: number;
}): Promise<{ error?: string }> {
  return mutate("/ocorrencias", "POST", { tipo_id, descricao, latitude, longitude });
}

export async function manageOccurrence(
  id: number,
  changes: { tipo_id: number; descricao: string } | null,
) {
  if (!Number.isSafeInteger(id) || id < 1) return { error: "Ocorrência inválida." };
  return mutate(
    "/ocorrencias/" + id,
    changes ? "PUT" : "DELETE",
    changes
      ? { tipo_id: changes.tipo_id, descricao: changes.descricao }
      : { confirmar: true },
  );
}

async function mutate(
  path: string,
  method: string,
  data: object,
): Promise<{ error?: string }> {
  const session = (await cookies()).get("session");
  const expired = {
    error: "Sua sessão expirou. Entre novamente para registrar a ocorrência.",
  };
  if (!session) return expired;
  const fallback = "Não foi possível salvar a alteração.";
  try {
    const response = await fetch(backendUrl(path), {
      method,
      headers: {
        "Content-Type": "application/json",
        Cookie: `session=${session.value}`,
      },
      body: JSON.stringify(data),
    });
    if (response.status === 401) return expired;
    if (!response.ok) {
      const data = (await response.json()) as { erro?: unknown } | null;
      return { error: typeof data?.erro === "string" ? data.erro : fallback };
    }
  } catch {
    return { error: fallback };
  }
  if (method !== "POST") revalidatePath("/conta");
  revalidatePath("/mapa");
  revalidatePath("/ocorrencias");
  return {};
}
