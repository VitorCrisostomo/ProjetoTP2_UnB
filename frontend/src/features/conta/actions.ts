"use server";

import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { backendUrl, errorMessage, getList, send, type ActionResult } from "@/lib/api";
import { field } from "@/lib/form";
import type { Notice } from "@/lib/types";

async function post(path: string, data: object) {
  return fetch(backendUrl(path), {
    method: "POST",
    cache: "no-store",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

/** Autentica no Flask e guarda o cookie de sessão dele no navegador. */
async function authenticate(email: string, senha: string): Promise<ActionResult> {
  try {
    const response = await post("/login", { email, senha });
    if (response.status >= 500)
      return {
        error: "O servidor de autenticação encontrou um erro. Tente novamente.",
      };
    if (!response.ok)
      return { error: await errorMessage(response, "Não foi possível entrar.") };
    const session = response.headers
      .getSetCookie()
      .map((cookie) => /^session=([^;]+)/.exec(cookie)?.[1])
      .find(Boolean);
    if (!session) return { error: "O servidor não retornou uma sessão válida." };
    (await cookies()).set("session", session, {
      httpOnly: true,
      sameSite: "lax",
      path: "/",
      maxAge: 15 * 60,
      secure: process.env.NODE_ENV === "production",
    });
  } catch {
    return { error: "Não foi possível iniciar a sessão. Tente novamente." };
  }
  redirect("/mapa");
}

export async function login(_state: ActionResult, form: FormData) {
  return authenticate(field(form, "email").trim(), field(form, "senha"));
}

export async function register(_state: ActionResult, form: FormData) {
  const email = field(form, "email").trim();
  const senha = field(form, "senha");
  try {
    const response = await post("/contas", {
      nome: field(form, "nome").trim(),
      email,
      senha,
    });
    if (!response.ok)
      return { error: await errorMessage(response, "Não foi possível criar a conta.") };
  } catch {
    return { error: "Não foi possível criar a conta. Tente novamente." };
  }
  return authenticate(email, senha);
}

export async function logout(): Promise<void> {
  (await cookies()).delete("session");
  redirect("/login");
}

/** Altera nome, e-mail e, se preenchida, a senha (HU04). */
export async function updateAccount(form: FormData) {
  return send("/conta", "PUT", {
    nome: field(form, "nome").trim(),
    email: field(form, "email").trim(),
    senha: field(form, "senha") || undefined,
    confirmar: true,
  });
}

/** Exclui a própria conta e encerra a sessão (HU03). */
export async function deleteAccount(): Promise<ActionResult> {
  const result = await send("/conta", "DELETE", { confirmar: true });
  if (!result.error) await logout();
  return result;
}

/** Liga ou desliga os avisos de um tipo em uma região (HU10). */
export async function setNotificationPreference(
  regionId: number,
  typeId: number,
  enabled: boolean,
) {
  return send(
    `/notificacoes/preferencias/regioes/${regionId}/tipos/${typeId}`,
    enabled ? "PUT" : "DELETE",
    undefined,
    { fallback: "Não foi possível salvar a preferência. Tente novamente." },
  );
}

/** Avisos da conta autenticada (HU10 e HU16). */
export async function loadNotifications() {
  return getList<Notice>("/notificacoes", { auth: true });
}

/** Apaga os avisos até `lastId`, preservando os que chegaram depois. */
export async function clearNotifications(lastId: number) {
  return send(`/notificacoes/ate/${lastId}`, "DELETE", undefined, {
    revalidate: false,
  });
}
