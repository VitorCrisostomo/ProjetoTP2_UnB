import { afterEach, expect, it, vi } from "vitest";
import { clearNotifications, loadNotifications } from "@/features/conta/actions";

const session = vi.hoisted(() => vi.fn());
vi.mock("next/headers", () => ({ cookies: () => Promise.resolve({ get: session }) }));

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetAllMocks();
});

it("consulta e limpa a caixa somente com sessão", async () => {
  const api = vi.fn();
  vi.stubGlobal("fetch", api);
  expect(await loadNotifications()).toBeNull();
  expect((await clearNotifications(3)).error).toMatch(/sessão expirou/);
  expect(api).not.toHaveBeenCalled();

  session.mockReturnValue({ value: "teste" });
  const avisos = [{ id: 2, mensagem: "Alterada" }];
  api
    .mockResolvedValueOnce(Response.json(avisos))
    .mockResolvedValueOnce(new Response(null, { status: 503 }))
    .mockResolvedValueOnce(new Response(null, { status: 204 }));
  expect(await loadNotifications()).toEqual(avisos);
  expect(api).toHaveBeenLastCalledWith(expect.stringMatching(/\/notificacoes$/), {
    headers: { Cookie: "session=teste" },
    cache: "no-store",
  });
  expect(await loadNotifications()).toBeNull();
  expect(await clearNotifications(3)).toEqual({});
  expect(api).toHaveBeenLastCalledWith(
    expect.stringMatching(/\/notificacoes\/ate\/3$/),
    expect.objectContaining({ method: "DELETE" }),
  );
});
