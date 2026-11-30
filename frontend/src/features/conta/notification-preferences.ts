"use server";

import { revalidatePath } from "next/cache";
import { cookies } from "next/headers";
import { backendUrl } from "@/lib/api/backend";

const regionsPath = "/notificacoes/preferencias/regioes";
export type RegionalType = { id: number; nome: string; habilitado: boolean };
export type PreferenceRegion = { id: number; nome: string; tipos: RegionalType[] };

export async function loadNotificationPreferences(): Promise<
  PreferenceRegion[] | null
> {
  const session = (await cookies()).get("session");
  if (!session) return null;
  try {
    const response = await fetch(backendUrl(regionsPath), {
      cache: "no-store",
      headers: { Cookie: `session=${session.value}` },
    });
    if (response.ok) return (await response.json()) as PreferenceRegion[];
  } catch {
    // Os demais controles da conta continuam disponíveis.
  }
  return null;
}

export async function setNotificationPreference(
  regionId: number,
  typeId: number,
  enabled: boolean,
) {
  if (
    ![regionId, typeId].every((id) => Number.isSafeInteger(id) && id > 0) ||
    typeof enabled !== "boolean"
  )
    return "Preferência inválida.";
  const expired = "Sua sessão expirou. Entre novamente.";
  const fallback = "Não foi possível salvar a preferência. Tente novamente.";
  const session = (await cookies()).get("session");
  if (!session) return expired;
  try {
    const response = await fetch(
      backendUrl(`${regionsPath}/${regionId}/tipos/${typeId}`),
      {
        method: enabled ? "PUT" : "DELETE",
        headers: { Cookie: `session=${session.value}` },
      },
    );
    if (response.status === 401) return expired;
    if (!response.ok) {
      const data = (await response.json()) as { erro?: unknown };
      return typeof data.erro === "string" ? data.erro : fallback;
    }
  } catch {
    return fallback;
  }
  revalidatePath("/conta");
  return null;
}
