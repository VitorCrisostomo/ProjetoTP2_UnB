import { backendUrl } from "@/lib/api/backend";

type RegionStatistics = {
  total: number;
  upvotes: number;
  downvotes: number;
  por_tipo: { tipo_id: number; tipo: string; total: number }[];
  evolucao: { mes: string; total: number }[];
};

export async function loadStatistics(
  regionId: number,
): Promise<RegionStatistics | null> {
  try {
    const response = await fetch(
      backendUrl(`/ocorrencias/estatisticas?regiao_id=${regionId}`),
      {
        cache: "no-store",
      },
    );
    if (response.ok) return (await response.json()) as RegionStatistics;
  } catch {
    // A falha de uma região é exibida no cartão correspondente.
  }
  return null;
}
