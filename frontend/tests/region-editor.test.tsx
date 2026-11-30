import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { RegionEditor } from "@/features/administracao/region-editor";
import { manageRegion } from "@/features/administracao/manage-region";
import type { SelectableMap } from "@/features/ocorrencias/components/occurrence-creator";
import type { Region } from "@/features/mapa/load-regions";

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
const region = {
  id: 5,
  nome: "Centro",
  lat_min: -16,
  lat_max: -15,
  lon_min: -48,
  lon_max: -47,
};

function setup(deleting: Region | null = null) {
  HTMLDialogElement.prototype.showModal = function () {
    this.open = true;
  };
  HTMLDialogElement.prototype.close = function () {
    this.open = false;
  };
  cookie.mockReturnValue({ value: "teste" });
  const listener = vi
    .fn<SelectableMap["addListener"]>()
    .mockReturnValue({ remove: vi.fn() });
  const close = vi.fn();
  render(
    <RegionEditor
      map={{ addListener: listener }}
      deleting={deleting}
      clearDeletion={close}
    />,
  );
  const pick = (lat: number, lng: number) =>
    act(() => listener.mock.lastCall![1]({ latLng: { toJSON: () => ({ lat, lng }) } }));
  return { pick, close };
}

it("seleciona cantos opostos e salva a região somente após receber um nome", async () => {
  const fetch = vi
    .fn<typeof globalThis.fetch>()
    .mockResolvedValue(new Response(null, { status: 201 }));
  vi.stubGlobal("fetch", fetch);
  const { pick, close } = setup();
  fireEvent.click(screen.getByText("Adicionar região"));
  pick(-15, -48);
  pick(-15, -47);
  expect(screen.getByRole("alert")).toHaveTextContent("canto oposto");
  pick(-16, -47);
  const name = screen.getByLabelText("Nome da região");
  fireEvent.change(name, { target: { value: " " } });
  fireEvent.click(screen.getByText("Salvar região"));
  expect(fetch).not.toHaveBeenCalled();
  fireEvent.change(name, { target: { value: " Centro " } });
  fireEvent.click(screen.getByText("Salvar região"));
  await waitFor(() => expect(close).toHaveBeenCalled());
  const [url, options] = fetch.mock.calls[0];
  expect(url).toMatch(/\/regioes$/);
  expect(JSON.parse(String(options?.body as string))).toEqual({
    nome: "Centro",
    lat_min: -16,
    lat_max: -15,
    lon_min: -48,
    lon_max: -47,
  });
  expect(invalidate).toHaveBeenCalledWith("/mapa");
});

it("permite cancelar o nome sem criar a região", () => {
  const fetch = vi.fn();
  vi.stubGlobal("fetch", fetch);
  const { pick } = setup();
  fireEvent.click(screen.getByText("Adicionar região"));
  pick(0, 0);
  pick(1, 1);
  fireEvent.click(screen.getByText("Cancelar"));
  expect(screen.queryByRole("dialog")).toBeNull();
  expect(fetch).not.toHaveBeenCalled();
});

it("confirma a região antes de excluir e preserva o diálogo em caso de erro", async () => {
  const fetch = vi
    .fn<typeof globalThis.fetch>()
    .mockResolvedValueOnce(Response.json({ erro: "Sem permissão." }, { status: 403 }))
    .mockResolvedValueOnce(new Response(null, { status: 204 }));
  vi.stubGlobal("fetch", fetch);
  const { close } = setup(region);
  expect(screen.getByRole("dialog")).toHaveTextContent("Centro");
  expect(fetch).not.toHaveBeenCalled();
  fireEvent.click(screen.getByText("Confirmar exclusão"));
  expect(await screen.findByRole("alert")).toHaveTextContent("Sem permissão.");
  fireEvent.click(screen.getByText("Confirmar exclusão"));
  await waitFor(() => expect(close).toHaveBeenCalled());
  expect(fetch).toHaveBeenCalledWith(
    expect.stringMatching(/\/regioes\/5$/),
    expect.objectContaining({ method: "DELETE", body: '{"confirmar":true}' }),
  );
});

it("rejeita identificadores inválidos e sessões expiradas", async () => {
  expect((await manageRegion(-1)).error).toMatch(/inválida/);
  expect((await manageRegion(5)).error).toMatch(/sessão expirou/);
});
