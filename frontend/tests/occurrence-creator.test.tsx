import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { OccurrenceCreator } from "@/features/mapa/components/occurrence-creator";
import type { ClickableMap } from "@/features/mapa/google-maps";
import type { Position } from "@/lib/types";
import { createOccurrence } from "@/features/ocorrencias/actions";

vi.mock("@/features/ocorrencias/actions", () => ({ createOccurrence: vi.fn() }));

afterEach(() => vi.resetAllMocks());

const types = [
  { id: 1, nome: "Buraco" },
  { id: 2, nome: "Iluminação" },
];

/** Mapa falso que guarda o ouvinte de clique ativo. */
function fakeMap() {
  type Handler = Parameters<ClickableMap["addListener"]>[1];
  let handler: Handler | null = null;
  const map: ClickableMap = {
    addListener: (_event, listener) => {
      handler = listener;
      return { remove: () => (handler = null) };
    },
  };
  const click = (lat: number, lng: number) =>
    act(() => handler?.({ latLng: { toJSON: (): Position => ({ lat, lng }) } }));
  return { map, click, listening: () => handler !== null };
}

it("permite cancelar a seleção do local", () => {
  const { map, listening } = fakeMap();
  render(<OccurrenceCreator map={map} types={types} />);
  fireEvent.click(screen.getByRole("button", { name: "Adicionar ocorrência" }));
  expect(screen.getByRole("status")).toHaveTextContent("Selecione no mapa");
  expect(listening()).toBe(true);
  fireEvent.click(screen.getByRole("button", { name: "Cancelar" }));
  expect(listening()).toBe(false);
  expect(screen.getByRole("button", { name: "Adicionar ocorrência" })).toBeEnabled();
});

it("registra a ocorrência no ponto escolhido", async () => {
  vi.mocked(createOccurrence).mockResolvedValue({});
  const { map, click } = fakeMap();
  render(<OccurrenceCreator map={map} types={types} />);
  fireEvent.click(screen.getByRole("button", { name: "Adicionar ocorrência" }));
  click(-15.8, -47.9);

  expect(screen.getByRole("dialog", { name: "Nova ocorrência" })).toBeVisible();
  fireEvent.change(screen.getByLabelText("Tipo de ocorrência"), {
    target: { value: "2" },
  });
  fireEvent.change(screen.getByLabelText("Detalhes"), { target: { value: "   " } });
  fireEvent.click(screen.getByRole("button", { name: "Confirmar" }));
  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Escolha o tipo e descreva a ocorrência.",
  );

  fireEvent.change(screen.getByLabelText("Detalhes"), {
    target: { value: "  Poste apagado  " },
  });
  fireEvent.click(screen.getByRole("button", { name: "Confirmar" }));

  expect(await screen.findByText("Ocorrência registrada.")).toBeVisible();
  expect(createOccurrence).toHaveBeenCalledWith({
    tipo_id: 2,
    descricao: "Poste apagado",
    latitude: -15.8,
    longitude: -47.9,
  });
  expect(screen.queryByRole("dialog")).toBeNull();
});

it("mantém o rascunho ao trocar o local recusado pelo backend", async () => {
  vi.mocked(createOccurrence)
    .mockResolvedValueOnce({ error: "Localização fora das regiões permitidas." })
    .mockResolvedValueOnce({});
  const { map, click } = fakeMap();
  render(<OccurrenceCreator map={map} types={types} />);
  fireEvent.click(screen.getByRole("button", { name: "Adicionar ocorrência" }));
  click(0, 0);
  fireEvent.change(screen.getByLabelText("Tipo de ocorrência"), {
    target: { value: "1" },
  });
  fireEvent.change(screen.getByLabelText("Detalhes"), { target: { value: "Cratera" } });
  fireEvent.click(screen.getByRole("button", { name: "Confirmar" }));
  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Localização fora das regiões permitidas.",
  );

  fireEvent.click(screen.getByRole("button", { name: "Alterar localização" }));
  expect(screen.queryByRole("dialog")).toBeNull();
  click(-15.8, -47.9);
  expect(screen.getByLabelText("Tipo de ocorrência")).toHaveValue("1");
  expect(screen.getByLabelText("Detalhes")).toHaveValue("Cratera");
  fireEvent.click(screen.getByRole("button", { name: "Confirmar" }));
  await waitFor(() =>
    expect(createOccurrence).toHaveBeenLastCalledWith(
      expect.objectContaining({ latitude: -15.8, longitude: -47.9 }),
    ),
  );
});

it("informa quando os tipos não estão disponíveis", () => {
  const { map } = fakeMap();
  const { rerender } = render(<OccurrenceCreator map={map} types={null} />);
  expect(screen.getByRole("alert")).toHaveTextContent(
    "Não foi possível carregar os tipos de ocorrência.",
  );
  expect(screen.getByRole("button", { name: "Adicionar ocorrência" })).toBeDisabled();
  rerender(<OccurrenceCreator map={map} types={[]} />);
  expect(screen.getByText("Nenhum tipo de ocorrência ativo.")).toBeVisible();
});
