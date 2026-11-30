import { cookies } from "next/headers";
import { backendUrl } from "@/lib/api/backend";

type User = {
  id: number;
  nome: string;
  email: string;
  papel: string;
  restrita: boolean;
};

export async function loadUsers(): Promise<User[] | null> {
  const session = (await cookies()).get("session");
  if (!session) return null;
  try {
    const response = await fetch(backendUrl("/contas"), {
      cache: "no-store",
      headers: { Cookie: `session=${session.value}` },
    });
    if (response.ok) {
      const data: unknown = await response.json();
      if (Array.isArray(data)) return data as User[];
    }
  } catch {
    // A página apresenta a falha da consulta.
  }
  return null;
}
