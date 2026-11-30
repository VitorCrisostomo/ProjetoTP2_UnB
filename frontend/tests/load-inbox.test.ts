import { afterEach, expect, it, vi } from "vitest";
import { loadInbox } from "@/features/conta/load-inbox";
const session = vi.hoisted(() => vi.fn());
vi.mock("next/headers", () => ({ cookies: () => Promise.resolve({ get: session }) }));
afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetAllMocks();
});
it("consulta apenas a caixa da sessão correspondente", async () => {
  const api = vi.fn();
  vi.stubGlobal("fetch", api);
  expect(await loadInbox(3)).toBeNull();
  expect(api).not.toHaveBeenCalled();
  session.mockReturnValue({ value: "teste" });
  api.mockResolvedValueOnce(Response.json({ id: 4 }));
  expect(await loadInbox(3)).toBeNull();
  const lista = [{ id: 1, mensagem: "Aviso" }];
  api.mockResolvedValueOnce(Response.json({ id: 3 })).mockResolvedValueOnce(
    Response.json([
      { ...lista[0], tipo: "interesse" },
      { id: 2, tipo: "acompanhamento", mensagem: "Alterada" },
    ]),
  );
  expect(await loadInbox(3)).toEqual([{ ...lista[0], tipo: "interesse" }]);
  expect(api).toHaveBeenLastCalledWith(
    expect.stringContaining("/notificacoes"),
    expect.objectContaining({
      headers: { Cookie: "session=teste" },
      cache: "no-store",
    }),
  );
  api
    .mockResolvedValueOnce(Response.json({ id: 3 }))
    .mockResolvedValueOnce(new Response(null, { status: 503 }));
  expect(await loadInbox(3)).toBeNull();
});
