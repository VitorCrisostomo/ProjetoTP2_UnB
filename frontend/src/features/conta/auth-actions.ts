"use server";

import { revalidatePath } from "next/cache";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { backendUrl } from "@/lib/api/backend";

type State = { error?: string };
type Credentials = { email: string; senha: string };

async function sendAccountRequest(path: string, data: Credentials & { nome?: string }) {
  return fetch(backendUrl(path), {
    method: "POST",
    cache: "no-store",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

async function responseError(response: Response, fallback: string) {
  try {
    const data = (await response.json()) as { erro?: unknown };
    return typeof data.erro === "string" ? data.erro : fallback;
  } catch {
    return fallback;
  }
}

async function authenticate(
  credentials: Credentials,
  moderation: boolean,
): Promise<State> {
  try {
    const response = await sendAccountRequest("/login", credentials);
    if (response.status >= 500) {
      return {
        error: "O servidor de autenticação encontrou um erro. Tente novamente.",
      };
    }
    if (!response.ok) {
      return { error: await responseError(response, "Não foi possível entrar.") };
    }
    if (moderation) {
      const { papel } = (await response.json()) as { papel?: string };
      if (papel !== "administrador" && papel !== "moderador") {
        return { error: "Esta conta não tem acesso à moderação." };
      }
    }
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

function readText(form: FormData, name: string) {
  const value = form.get(name);
  return typeof value === "string" ? value : "";
}

function readCredentials(form: FormData) {
  return {
    email: readText(form, "email").trim(),
    senha: readText(form, "senha"),
  };
}

export async function login(_state: State, form: FormData): Promise<State> {
  return authenticate(readCredentials(form), form.get("moderacao") === "true");
}

export async function logout(): Promise<void> {
  (await cookies()).delete("session");
  redirect("/login");
}

export async function register(_state: State, form: FormData): Promise<State> {
  const credentials = readCredentials(form);
  try {
    const response = await sendAccountRequest("/contas", {
      nome: readText(form, "nome").trim(),
      ...credentials,
    });
    if (!response.ok) {
      return {
        error: await responseError(response, "Não foi possível criar a conta."),
      };
    }
  } catch {
    return { error: "Não foi possível criar a conta. Tente novamente." };
  }
  return authenticate(credentials, false);
}

async function mutateAccount(method: "PUT" | "DELETE", data: object): Promise<State> {
  const session = (await cookies()).get("session");
  if (!session) return { error: "Sua sessão expirou. Entre novamente." };

  const fallback =
    method === "PUT"
      ? "Não foi possível editar a conta."
      : "Não foi possível excluir a conta.";
  try {
    const response = await fetch(backendUrl("/conta"), {
      method,
      headers: {
        "Content-Type": "application/json",
        Cookie: `session=${session.value}`,
      },
      body: JSON.stringify({ ...data, confirmar: true }),
    });
    if (response.status === 401)
      return { error: "Sua sessão expirou. Entre novamente." };
    if (!response.ok || (method === "DELETE" && response.status !== 204)) {
      return { error: await responseError(response, fallback) };
    }
  } catch {
    return { error: fallback };
  }
  return {};
}

export async function updateAccount(form: FormData): Promise<State> {
  const { email, senha } = readCredentials(form);
  const result = await mutateAccount("PUT", {
    nome: readText(form, "nome").trim(),
    email,
    senha: senha || undefined,
  });
  if (!result.error) revalidatePath("/", "layout");
  return result;
}

export async function deleteAccount(): Promise<State> {
  const result = await mutateAccount("DELETE", {});
  if (result.error) return result;
  await logout();
  return {};
}
