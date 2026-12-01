import { revalidatePath } from "next/cache";
import { cookies } from "next/headers";

/** Resultado das ações: vazio em caso de sucesso ou com a mensagem de erro. */
export type ActionResult = { error?: string };

export const SESSION_EXPIRED = "Sua sessão expirou. Entre novamente.";

/** URL de um caminho da API Flask (`BACKEND_URL`, padrão `http://127.0.0.1:5000`). */
export function backendUrl(path: string) {
  const base = process.env.BACKEND_URL ?? "http://127.0.0.1:5000";
  return `${base.replace(/\/+$/, "")}${path}`;
}

/** Cabeçalho com o cookie de sessão do Flask, ou null sem sessão. */
export async function sessionHeaders(): Promise<Record<string, string> | null> {
  const session = (await cookies()).get("session");
  return session ? { Cookie: `session=${session.value}` } : null;
}

/** Mensagem `erro` devolvida pelo backend, ou o texto padrão. */
export async function errorMessage(response: Response, fallback: string) {
  try {
    const data = (await response.json()) as { erro?: unknown } | null;
    return typeof data?.erro === "string" ? data.erro : fallback;
  } catch {
    return fallback;
  }
}

/**
 * GET na API. Com `auth`, envia a sessão e devolve null sem consultar se não
 * houver login. Devolve null em qualquer falha.
 */
export async function getJson<T>(
  path: string,
  { auth = false } = {},
): Promise<T | null> {
  try {
    const headers = auth ? await sessionHeaders() : {};
    if (!headers) return null;
    const response = await fetch(
      backendUrl(path),
      auth ? { headers, cache: "no-store" } : { cache: "no-store" },
    );
    return response.ok ? ((await response.json()) as T) : null;
  } catch {
    return null;
  }
}

/** GET de uma lista. Devolve null em falha ou resposta que não seja lista. */
export async function getList<T>(path: string, options = { auth: false }) {
  const data = await getJson<unknown>(path, options);
  return Array.isArray(data) ? (data as T[]) : null;
}

/** Envia uma alteração autenticada e atualiza as páginas em caso de sucesso. */
export async function send(
  path: string,
  method: "POST" | "PUT" | "DELETE",
  body?: object,
  { fallback = "Não foi possível salvar a alteração.", revalidate = true } = {},
): Promise<ActionResult> {
  const headers = await sessionHeaders();
  if (!headers) return { error: SESSION_EXPIRED };
  try {
    const response = await fetch(backendUrl(path), {
      method,
      headers: body ? { ...headers, "Content-Type": "application/json" } : headers,
      body: body && JSON.stringify(body),
    });
    if (response.status === 401) return { error: SESSION_EXPIRED };
    if (!response.ok) return { error: await errorMessage(response, fallback) };
  } catch {
    return { error: fallback };
  }
  if (revalidate) revalidatePath("/", "layout");
  return {};
}
