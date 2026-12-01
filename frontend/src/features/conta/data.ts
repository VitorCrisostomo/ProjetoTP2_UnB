import { cache } from "react";
import { getJson, getList } from "@/lib/api";
import type { Account, PreferenceRegion } from "@/lib/types";

/** Conta da sessão atual (uma consulta por requisição), ou null. */
export const readSession = cache(() => getJson<Account>("/conta", { auth: true }));

/** Preferências de notificação por região (HU10). */
export const loadNotificationPreferences = () =>
  getList<PreferenceRegion>("/notificacoes/preferencias/regioes", { auth: true });
