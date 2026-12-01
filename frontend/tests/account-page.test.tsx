import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, it, expect, vi } from "vitest";
import { revalidatePath } from "next/cache";
import AccountPage from "@/app/conta/page";
vi.mock("next/headers", () => ({
  cookies: () => Promise.resolve({ get: () => ({ value: "sessao-da-ana" }) }),
}));
vi.mock("next/cache", () => ({ revalidatePath: vi.fn() }));
afterEach(() => {
  vi.unstubAllGlobals();
  vi.clearAllMocks();
});
vi.mock("@/features/conta/data", async (original) => ({
  ...(await original<typeof import("@/features/conta/data")>()),
  readSession: () =>
    Promise.resolve({ id: 1, nome: "Ana", email: "ana@example.org", papel: "usuario" }),
}));
vi.mock("@/features/ocorrencias/create-occurrence", () => ({
  loadTypes: () => Promise.resolve([]),
}));
vi.mock("@/features/ocorrencias/load-occurrences", () => ({
  loadOccurrences: () =>
    Promise.resolve(
      [1, 2].map((id) => ({
        id,
        autor_id: id,
        autor_nome: id === 1 ? "Ana" : "Bruno",
        tipo: "Tipo " + id,
        latitude: 0,
        longitude: 0,
        criada_em: "2026-01-01",
      })),
    ),
}));
it("mostra os dados da conta e apenas os registros do autor", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json([])));
  render(await AccountPage());
  expect(screen.getByText("ana@example.org")).toBeVisible();
  expect(screen.getByRole("heading", { name: "Tipo 1" })).toBeVisible();
  expect(screen.getByText("Autor: Ana")).toBeVisible();
  expect(screen.queryByText("Tipo 2")).toBeNull();
});

const grupos = [
  {
    id: 2,
    nome: "Asa Norte",
    tipos: [{ id: 4, nome: "Alagamento", habilitado: true }],
  },
  { id: 3, nome: "Asa Sul", tipos: [{ id: 4, nome: "Alagamento", habilitado: false }] },
  { id: 5, nome: "Gama", tipos: [] },
];
const base = "/notificacoes/preferencias/regioes";
const sessao = { Cookie: "session=sessao-da-ana" };

function controle(regiao: string) {
  return within(screen.getByRole("group", { name: regiao })).getByRole("switch", {
    name: "Alagamento",
  });
}

it.each([
  ["Asa Sul", 3, "PUT", false],
  ["Asa Norte", 2, "DELETE", true],
] as const)(
  "salva o switch de %s e recupera a escolha ao reabrir a conta",
  async (nome, id, metodo, inicial) => {
    const salvo = grupos.map((grupo) =>
      grupo.id === id
        ? { ...grupo, tipos: [{ id: 4, nome: "Alagamento", habilitado: !inicial }] }
        : grupo,
    );
    const api = vi
      .fn()
      .mockResolvedValueOnce(Response.json(grupos))
      .mockResolvedValueOnce(new Response(null, { status: 204 }))
      .mockResolvedValueOnce(Response.json(salvo));
    vi.stubGlobal("fetch", api);
    const view = render(await AccountPage());
    expect(
      screen.getByRole("heading", { name: "Gerenciamento de Notificações" }),
    ).toBeVisible();
    expect(screen.getByRole("group", { name: "Gama" })).toHaveTextContent(
      /nenhum tipo/i,
    );
    expect(controle("Asa Norte")).toBeChecked();
    expect(controle("Asa Sul")).not.toBeChecked();
    expect(api).toHaveBeenCalledWith(
      expect.stringContaining(base),
      expect.objectContaining({ cache: "no-store", headers: sessao }),
    );
    fireEvent.click(controle(nome));
    await waitFor(() => expect(revalidatePath).toHaveBeenCalledWith("/", "layout"));
    expect(api).toHaveBeenCalledWith(
      expect.stringContaining(`${base}/${id}/tipos/4`),
      expect.objectContaining({ method: metodo, headers: sessao }),
    );
    view.unmount();
    render(await AccountPage());
    expect(controle(nome)).toHaveProperty("checked", !inicial);
    expect(controle(id === 2 ? "Asa Sul" : "Asa Norte")).toHaveProperty(
      "checked",
      id === 3,
    );
  },
);

it("mantém a escolha anterior e permite tentar novamente se a gravação falhar", async () => {
  const api = vi
    .fn()
    .mockResolvedValueOnce(Response.json(grupos))
    .mockRejectedValueOnce(new Error("offline"));
  vi.stubGlobal("fetch", api);
  render(await AccountPage());
  fireEvent.click(controle("Asa Sul"));
  expect(await screen.findByRole("alert")).toHaveTextContent(/salvar/i);
  expect(controle("Asa Sul")).not.toBeChecked();
  expect(controle("Asa Sul")).toBeEnabled();
  expect(controle("Asa Norte")).toBeChecked();
});

it.each([
  [Response.json([]), /nenhuma região/i],
  [new Response(null, { status: 503 }), /não foi possível carregar/i],
] as const)(
  "distingue catálogo vazio de falha de carregamento",
  async (resposta, mensagem) => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(resposta));
    render(await AccountPage());
    const painel = screen.getByRole("region", {
      name: "Gerenciamento de Notificações",
    });
    expect(painel).toHaveTextContent(mensagem);
    expect(within(painel).queryByRole("switch")).toBeNull();
  },
);
