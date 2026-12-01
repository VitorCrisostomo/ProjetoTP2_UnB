import { act, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import {
  OccurrenceCreator,
  type SelectableMap,
} from "@/features/ocorrencias/components/occurrence-creator";
import { createOccurrence } from "@/features/ocorrencias/create-occurrence";
import { loadTypes } from "@/features/ocorrencias/data";

const { cookie, invalidate } = vi.hoisted(() => ({
  cookie: vi.fn(),
  invalidate: vi.fn(),
}));
vi.mock("next/headers", () => ({ cookies: () => Promise.resolve({ get: cookie }) }));
vi.mock("next/cache", () => ({ revalidatePath: invalidate }));

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetAllMocks();
});

const draft = {
  tipo_id: 2,
  descricao: "Poste apagado",
  latitude: -15.8,
  longitude: -47.9,
};
function start() {
  HTMLDialogElement.prototype.showModal = function () {
    this.open = true;
  };
  HTMLDialogElement.prototype.close = function () {
    this.open = false;
  };
  const remove = vi.fn();
  const addListener = vi.fn<SelectableMap["addListener"]>().mockReturnValue({ remove });
  render(
    <OccurrenceCreator map={{ addListener }} types={[{ id: 2, nome: "Iluminação" }]} />,
  );
  const add = () =>
    fireEvent.click(screen.getByRole("button", { name: "Adicionar ocorrência" }));
  const pick = () =>
    act(() =>
      addListener.mock.lastCall![1]({
        latLng: { toJSON: () => ({ lat: -15.8, lng: -47.9 }) },
      }),
    );
  add();
  return { add, pick, remove };
}

it("permite cancelar a seleção e o formulário sem gravar", () => {
  const fetch = vi.fn();
  vi.stubGlobal("fetch", fetch);
  const { add, pick, remove } = start();
  expect(screen.getByRole("status")).toHaveTextContent(/selecione.*mapa/i);
  fireEvent.click(screen.getByText("Cancelar"));
  expect(remove).toHaveBeenCalledOnce();
  add();
  pick();
  expect(screen.getByRole("dialog")).toBeVisible();
  fireEvent.click(screen.getByText("Cancelar"));
  expect(screen.queryByRole("dialog")).toBeNull();
  expect(fetch).not.toHaveBeenCalled();
});

it("mantém os dados em caso de erro e atualiza mapa e lista após a confirmação", async () => {
  cookie.mockReturnValue({ value: "sessao-teste" });
  const fetch = vi
    .fn<typeof globalThis.fetch>()
    .mockResolvedValueOnce(
      Response.json({ erro: "Localização não permitida." }, { status: 422 }),
    )
    .mockResolvedValueOnce(Response.json({ id: 1 }, { status: 201 }));
  vi.stubGlobal("fetch", fetch);
  const { pick } = start();
  pick();
  fireEvent.change(screen.getByLabelText("Tipo de ocorrência"), {
    target: { value: "2" },
  });
  fireEvent.change(screen.getByLabelText("Detalhes"), {
    target: { value: draft.descricao },
  });
  const confirm = screen.getByRole("button", { name: "Confirmar" });
  fireEvent.click(confirm);
  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Localização não permitida.",
  );
  expect(screen.getByLabelText("Detalhes")).toHaveValue(draft.descricao);
  fireEvent.click(screen.getByRole("button", { name: "Alterar localização" }));
  pick();
  fireEvent.click(screen.getByRole("button", { name: "Confirmar" }));
  expect(await screen.findByText("Ocorrência registrada.")).toBeVisible();
  const [url, options] = fetch.mock.calls[1];
  expect(url).toMatch(/\/ocorrencias$/);
  expect(options).toMatchObject({
    method: "POST",
    headers: { Cookie: "session=sessao-teste" },
  });
  expect(options?.body).toBe(JSON.stringify(draft));
  expect(invalidate.mock.calls).toEqual([["/mapa"], ["/ocorrencias"]]);
});

it("solicita novo login quando a sessão expirou", async () => {
  const fetch = vi.fn();
  vi.stubGlobal("fetch", fetch);
  expect((await createOccurrence(draft)).error).toMatch(/entre novamente/i);
  expect(fetch).not.toHaveBeenCalled();
  cookie.mockReturnValue({ value: "expirada" });
  fetch.mockResolvedValue(new Response(null, { status: 401 }));
  expect((await createOccurrence(draft)).error).toMatch(/entre novamente/i);
});

it("consulta o catálogo de tipos ativos e identifica falha na consulta", async () => {
  const types = [{ id: 2, nome: "Iluminação", ativo: true }];
  const fetch = vi
    .fn()
    .mockResolvedValueOnce(Response.json(types))
    .mockRejectedValueOnce(new Error());
  vi.stubGlobal("fetch", fetch);
  expect(await loadTypes()).toEqual(types);
  expect(fetch).toHaveBeenCalledWith(expect.stringMatching(/\/tipos$/), {
    cache: "no-store",
  });
  expect(await loadTypes()).toBeNull();
});

it("edita sem enviar coordenadas e exige confirmação para excluir", async () => {
  cookie.mockReturnValue({ value: "teste" });
  const fetch = vi
    .fn<typeof globalThis.fetch>()
    .mockResolvedValue(new Response(null, { status: 204 }));
  vi.stubGlobal("fetch", fetch);
  HTMLDialogElement.prototype.showModal = function () {
    this.open = true;
  };
  HTMLDialogElement.prototype.close = function () {
    this.open = false;
  };
  render(
    <OccurrenceCreator
      occurrence={{
        id: 7,
        tipo: "Via",
        tipo_id: 2,
        descricao: "Piso",
        latitude: 1,
        longitude: 2,
        criada_em: "2026-01-01",
      }}
      types={[{ id: 2, nome: "Via" }]}
    />,
  );
  fireEvent.click(screen.getByText("Editar"));
  expect(screen.queryByText("Alterar localização")).toBeNull();
  fireEvent.change(screen.getByLabelText("Detalhes"), {
    target: { value: "Piso quebrado" },
  });
  fireEvent.click(screen.getByText("Confirmar"));
  await screen.findByText("Alteração salva.");
  expect(fetch.mock.calls[0][1]).toMatchObject({
    method: "PUT",
    body: JSON.stringify({ tipo_id: 2, descricao: "Piso quebrado" }),
  });
  fireEvent.click(screen.getByText("Excluir"));
  fireEvent.click(screen.getByText("Cancelar"));
  expect(fetch).toHaveBeenCalledTimes(1);
  fireEvent.click(screen.getByText("Excluir"));
  fireEvent.click(screen.getByText("Confirmar"));
  await screen.findByText("Alteração salva.");
  expect(fetch.mock.calls[1][1]).toMatchObject({
    method: "DELETE",
    body: JSON.stringify({ confirmar: true }),
  });
});
