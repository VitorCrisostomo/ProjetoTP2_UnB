import { afterEach, beforeEach, expect, it, vi } from "vitest";
import {
  deleteAccount,
  login,
  logout,
  register,
  updateAccount,
} from "@/features/conta/auth-actions";
import { readSession } from "@/features/conta/session";

const { fetchMock, getCookie, setCookie, deleteCookie, redirect } = vi.hoisted(() => ({
  fetchMock: vi.fn<typeof fetch>(),
  getCookie: vi.fn(),
  setCookie: vi.fn(),
  deleteCookie: vi.fn(),
  redirect: vi.fn((path: string) => {
    throw new Error(path);
  }),
}));
vi.mock("next/headers", () => ({
  cookies: () =>
    Promise.resolve({ get: getCookie, set: setCookie, delete: deleteCookie }),
}));
vi.mock("next/navigation", () => ({ redirect }));
vi.mock("next/cache", () => ({ revalidatePath: vi.fn() }));

const account = { id: 1, nome: "Ana", email: "ana@example.invalid", papel: "usuario" };
const credentials = () => {
  const form = new FormData();
  form.set("nome", account.nome);
  form.set("email", account.email);
  form.set("senha", "Teste123");
  return form;
};
const loginResponse = (papel = "usuario") =>
  Response.json(
    { ...account, papel },
    { headers: { "Set-Cookie": "session=assinada; HttpOnly; Path=/" } },
  );

beforeEach(() => {
  vi.clearAllMocks();
  getCookie.mockReset();
  fetchMock.mockReset();
  vi.stubGlobal("fetch", fetchMock);
});

afterEach(() => vi.unstubAllGlobals());

it("mantém o cookie da sessão e redireciona para o mapa após o login", async () => {
  fetchMock.mockResolvedValueOnce(loginResponse());
  await expect(login({}, credentials())).rejects.toThrow("/mapa");
  expect(setCookie).toHaveBeenCalledWith(
    "session",
    "assinada",
    expect.objectContaining({
      httpOnly: true,
      sameSite: "lax",
      path: "/",
      maxAge: 900,
    }),
  );
});

it("encerra a sessão local e volta ao login", async () => {
  await expect(logout()).rejects.toThrow("/login");
  expect(deleteCookie).toHaveBeenCalledWith("session");
  expect(fetchMock).not.toHaveBeenCalled();
});

it("exige um papel autorizado para entrar pelo acesso de moderação", async () => {
  const form = credentials();
  form.set("moderacao", "true");
  fetchMock
    .mockResolvedValueOnce(loginResponse())
    .mockResolvedValueOnce(loginResponse("administrador"));
  await expect(login({}, form)).resolves.toEqual({
    error: "Esta conta não tem acesso à moderação.",
  });
  expect(setCookie).not.toHaveBeenCalled();
  await expect(login({}, form)).rejects.toThrow("/mapa");
});

it("cadastra uma conta e a autentica em seguida", async () => {
  fetchMock
    .mockResolvedValueOnce(Response.json(account, { status: 201 }))
    .mockResolvedValueOnce(loginResponse());
  await expect(register({}, credentials())).rejects.toThrow("/mapa");
  expect(fetchMock).toHaveBeenNthCalledWith(
    1,
    expect.stringMatching(/\/contas$/),
    expect.objectContaining({
      body: JSON.stringify({
        nome: account.nome,
        email: account.email,
        senha: "Teste123",
      }),
    }),
  );
  expect(fetchMock).toHaveBeenNthCalledWith(
    2,
    expect.stringMatching(/\/login$/),
    expect.anything(),
  );
});

it("mostra o erro do backend sem criar sessão", async () => {
  fetchMock.mockResolvedValueOnce(
    Response.json({ erro: "Credenciais inválidas." }, { status: 401 }),
  );
  await expect(login({}, credentials())).resolves.toEqual({
    error: "Credenciais inválidas.",
  });
  expect(setCookie).not.toHaveBeenCalled();
});

it("restaura a sessão pelo Flask e trata um cookie expirado", async () => {
  getCookie.mockReturnValue({ value: "assinada" });
  fetchMock
    .mockResolvedValueOnce(Response.json(account))
    .mockResolvedValueOnce(new Response(null, { status: 401 }));
  await expect(readSession()).resolves.toEqual(account);
  expect(fetchMock).toHaveBeenCalledWith(expect.stringMatching(/\/conta$/), {
    headers: { Cookie: "session=assinada" },
    cache: "no-store",
  });
  await expect(readSession()).resolves.toBeNull();
});

it("não consulta a conta quando não há cookie", async () => {
  await expect(readSession()).resolves.toBeNull();
  expect(fetchMock).not.toHaveBeenCalled();
});

it("distingue falha interna do Flask de credenciais inválidas", async () => {
  fetchMock.mockResolvedValueOnce(
    new Response("<h1>Internal Server Error</h1>", {
      status: 500,
    }),
  );
  await expect(login({}, credentials())).resolves.toEqual({
    error: "O servidor de autenticação encontrou um erro. Tente novamente.",
  });
  expect(setCookie).not.toHaveBeenCalled();
});

it("apresenta falha quando o login não retorna cookie", async () => {
  fetchMock.mockResolvedValueOnce(Response.json(account));
  await expect(login({}, credentials())).resolves.toEqual({
    error: "O servidor não retornou uma sessão válida.",
  });
});

it("trata uma falha de conexão para cadastro, login e restauração", async () => {
  fetchMock.mockRejectedValue(new Error("conexão indisponível"));
  getCookie.mockReturnValue({ value: "assinada" });
  await expect(register({}, credentials())).resolves.toHaveProperty("error");
  await expect(login({}, credentials())).resolves.toHaveProperty("error");
  await expect(readSession()).resolves.toBeNull();
});

it("apresenta um conflito de cadastro sem enviar o login", async () => {
  fetchMock.mockResolvedValueOnce(
    Response.json({ erro: "E-mail já cadastrado." }, { status: 409 }),
  );
  await expect(register({}, credentials())).resolves.toEqual({
    error: "E-mail já cadastrado.",
  });
  expect(fetchMock).toHaveBeenCalledOnce();
});

it("edita a conta autenticada sem trocar a senha quando o campo fica vazio", async () => {
  getCookie.mockReturnValue({ value: "assinada" });
  fetchMock.mockResolvedValueOnce(Response.json(account));
  const form = credentials();
  form.set("senha", "");
  await expect(updateAccount(form)).resolves.toEqual({});
  expect(fetchMock).toHaveBeenCalledWith(
    expect.stringMatching(/\/conta$/),
    expect.objectContaining({
      method: "PUT",
      headers: { "Content-Type": "application/json", Cookie: "session=assinada" },
      body: JSON.stringify({
        nome: account.nome,
        email: account.email,
        confirmar: true,
      }),
    }),
  );
});

it("encerra a sessão somente após o backend confirmar a exclusão", async () => {
  getCookie.mockReturnValue({ value: "assinada" });
  fetchMock
    .mockResolvedValueOnce(new Response(null, { status: 401 }))
    .mockResolvedValueOnce(new Response(null, { status: 204 }));
  expect((await deleteAccount()).error).toMatch(/sessão expirou/);
  expect(deleteCookie).not.toHaveBeenCalled();
  await expect(deleteAccount()).rejects.toThrow("/login");
  expect(deleteCookie).toHaveBeenCalledWith("session");
  expect(fetchMock).toHaveBeenLastCalledWith(
    expect.stringMatching(/\/conta$/),
    expect.objectContaining({
      method: "DELETE",
      body: JSON.stringify({ confirmar: true }),
    }),
  );
});
