import { getJson } from "@/lib/api";
import type { RegionStatistics } from "@/lib/types";

/** Estatísticas de uma região (HU11). */
export const loadStatistics = (regionId: number) =>
  getJson<RegionStatistics>(`/ocorrencias/estatisticas?regiao_id=${regionId}`);
