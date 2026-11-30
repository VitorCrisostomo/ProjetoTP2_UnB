import { cookies } from "next/headers";
import { backendUrl } from "@/lib/api/backend";

type Account = {
  id: number;
  nome: string;
  email: string;
  papel: string;
};

export async function readSession(): Promise<Account | null> {
  const session = (await cookies()).get("session");
  if (!session) return null;

  try {
    const response = await fetch(backendUrl("/conta"), {
      cache: "no-store",
      headers: { Cookie: `session=${session.value}` },
    });
    if (response.ok) return (await response.json()) as Account;
  } catch {
    // A navegação pública continua disponível quando o backend está fora do ar.
  }
  return null;
}
