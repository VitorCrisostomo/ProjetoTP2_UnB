"use server";

import { cookies } from "next/headers";
import { backendUrl } from "@/lib/api/backend";

type Vote = 1 | -1 | null;
type VoteSummary = {
  upvotes: number;
  downvotes: number;
  meu_voto: Vote;
  pode_votar: boolean;
};

export async function occurrenceVotes(
  id: number,
  vote?: Vote,
): Promise<VoteSummary | null> {
  if (!Number.isSafeInteger(id) || id <= 0) return null;
  const session = (await cookies()).get("session");
  const headers = new Headers();
  if (session) headers.set("Cookie", `session=${session.value}`);
  const url = backendUrl(`/ocorrencias/${id}/votos`);
  try {
    if (vote !== undefined) {
      if (!session || (vote !== null && vote !== 1 && vote !== -1)) return null;
      if (vote !== null) headers.set("Content-Type", "application/json");
      const response = await fetch(url, {
        method: vote === null ? "DELETE" : "POST",
        headers,
        body: vote === null ? undefined : JSON.stringify({ valor: vote }),
      });
      if (!response.ok && response.status !== 409) return null;
    }
    const response = await fetch(url, { headers, cache: "no-store" });
    return response.ok ? ((await response.json()) as VoteSummary) : null;
  } catch {
    return null;
  }
}
