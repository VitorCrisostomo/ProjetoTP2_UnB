import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import OccurrencesPage from "@/app/ocorrencias/page";
import { readSession } from "@/features/conta/data";
import { OccurrenceList } from "@/features/ocorrencias/components/occurrence-list";
import { occurrence } from "./helpers";

const { invalidate } = vi.hoisted(() => ({ invalidate: vi.fn() }));
vi.mock("@/features/conta/data", () => ({ readSession: vi.fn() }));
vi.mock("next/cache", () => ({ revalidatePath: invalidate }));
vi.mock("next/headers", () => ({
  cookies: () => Promise.resolve({ get: () => ({ value: "teste" }) }),
}));

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetAllMocks();
});

const list = [
  occurrence({
    id: 7,
    tipo: "Buraco na calçada",
    descricao: "Calçada afundada",
    autor_nome: "Ana Silva",
    latitude: -15.7942,
    longitude: -47.8822,
    criada_em: "2026-11-29T15:30:00+00:00",
  }),
  occurrence({ id: 8, tipo: "Iluminação", autor_id: 42 }),
];

it("exibe tipo, descrição, autor, localização e data de cada ocorrência", async () => {
  const fetch = vi.fn().mockResolvedValue(Response.json(list));
  vi.stubGlobal("fetch", fetch);
  render(await OccurrencesPage());
  expect(screen.getByRole("heading", { level: 1, name: "Ocorrências" })).toBeVisible();
  expect(screen.getAllByRole("listitem")).toHaveLength(2);
  expect(screen.getByText("Calçada afundada")).toBeVisible();
  expect(screen.getByText("Autor: Ana Silva")).toBeVisible();
  expect(screen.getByText(/-15,7942.*-47,8822/)).toBeVisible();
  expect(screen.getAllByText(/29\/11\/2026/)).toHaveLength(2);
  expect(screen.queryByRole("button", { name: "Excluir" })).toBeNull();
  expect(fetch).toHaveBeenCalledWith("http://127.0.0.1:5000/ocorrencias", {
    cache: "no-store",
  });
});

it.each([
  [Response.json([]), "Nenhuma ocorrência registrada até agora."],
  [new Response(null, { status: 500 }), "Não foi possível carregar as ocorrências."],
  [Response.json({ erro: "inválido" }), "Não foi possível carregar as ocorrências."],
])("informa lista vazia, falha HTTP ou resposta inesperada", async (response, text) => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(response));
  render(await OccurrencesPage());
  expect(screen.getByText(text)).toBeVisible();
});

it("mostra a exclusão somente para administradores", async () => {
  vi.mocked(readSession).mockResolvedValue({
    id: 1,
    nome: "Ana",
    email: "ana@example.org",
    papel: "administrador",
    restrita: false,
  });
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json(list)));
  render(await OccurrencesPage());
  expect(screen.getAllByRole("button", { name: "Excluir" })).toHaveLength(2);
  expect(screen.queryByRole("button", { name: "Editar" })).toBeNull();
});

it("edita tipo e descrição das próprias ocorrências e confirma a exclusão", async () => {
  const fetch = vi
    .fn<typeof globalThis.fetch>()
    .mockResolvedValue(new Response(null, { status: 204 }));
  vi.stubGlobal("fetch", fetch);
  render(
    <OccurrenceList
      mine
      occurrences={[list[0]]}
      types={[
        { id: 1, nome: "Buraco" },
        { id: 2, nome: "Via" },
      ]}
    />,
  );
  fireEvent.click(screen.getByText("Editar"));
  expect(screen.queryByText("Alterar localização")).toBeNull();
  fireEvent.change(screen.getByLabelText("Tipo de ocorrência"), {
    target: { value: "2" },
  });
  fireEvent.change(screen.getByLabelText("Detalhes"), {
    target: { value: " Piso quebrado " },
  });
  fireEvent.click(screen.getByText("Confirmar"));
  expect(await screen.findByText("Alteração salva.")).toBeVisible();
  expect(fetch.mock.calls[0][0]).toMatch(/\/ocorrencias\/7$/);
  expect(fetch.mock.calls[0][1]).toMatchObject({
    method: "PUT",
    body: JSON.stringify({ tipo_id: 2, descricao: "Piso quebrado" }),
  });
  expect(invalidate).toHaveBeenCalledWith("/", "layout");
  fireEvent.click(screen.getByText("Excluir"));
  fireEvent.click(screen.getByText("Cancelar"));
  expect(fetch).toHaveBeenCalledTimes(1);
  fireEvent.click(screen.getByText("Excluir"));
  expect(screen.getByRole("dialog", { name: "Excluir ocorrência" })).toHaveTextContent(
    "Calçada afundada",
  );
  fireEvent.click(screen.getByText("Confirmar exclusão"));
  await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
  expect(fetch.mock.calls[1][1]).toMatchObject({
    method: "DELETE",
    body: JSON.stringify({ confirmar: true }),
  });
});
