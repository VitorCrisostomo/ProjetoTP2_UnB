import { getList } from "@/lib/api";
import type { Occurrence, OccurrenceType } from "@/lib/types";

/** Ocorrências registradas, mais recentes primeiro (HU07). */
export const loadOccurrences = () => getList<Occurrence>("/ocorrencias");

/** Tipos de ocorrência ativos (HU15). */
export const loadTypes = () => getList<OccurrenceType>("/tipos");

/** Ocorrências acompanhadas pela conta da sessão (HU16). */
export const loadFollowed = () =>
  getList<Occurrence>("/acompanhamentos", { auth: true });
