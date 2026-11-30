import { render, screen, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import StatisticsPage from "@/app/estatisticas/page";

vi.mock("@/features/conta/session", () => ({
  readSession: () => Promise.resolve(null),
}));

afterEach(() => vi.unstubAllGlobals());

it("exibe os totais, tipos e meses e preserva os cartões quando uma região falha", async () => {
  const regions = ["Plano Piloto", "Outra região", "Região indisponível"].map(
    (nome, id) => ({
      id: id + 1,
      nome,
      lat_min: -16,
      lat_max: -15,
      lon_min: -48,
      lon_max: -47,
    }),
  );
  vi.stubGlobal(
    "fetch",
    vi
      .fn()
      .mockResolvedValueOnce(Response.json(regions))
      .mockResolvedValueOnce(
        Response.json({
          total: 2,
          por_tipo: [{ tipo_id: 1, tipo: "Buraco na via", total: 2 }],
          evolucao: [{ mes: "2026-11", total: 2 }],
        }),
      )
      .mockResolvedValueOnce(Response.json({ total: 0, por_tipo: [], evolucao: [] }))
      .mockResolvedValueOnce(new Response(null, { status: 404 })),
  );
  render(await StatisticsPage());
  expect(screen.getByRole("link", { name: "Estatísticas" })).toHaveAttribute(
    "aria-current",
    "page",
  );
  const list = screen.getByRole("list", { name: "Estatísticas por região" });
  expect(within(list).getByRole("heading", { name: "Plano Piloto" })).toBeVisible();
  expect(within(list).getByText("Buraco na via · 2")).toBeInTheDocument();
  expect(within(list).getByText("novembro de 2026")).toBeInTheDocument();
  expect(
    within(list).getByText("Nenhuma ocorrência registrada nesta região."),
  ).toBeVisible();
  expect(within(list).getByRole("alert")).toHaveTextContent(
    "estatísticas desta região",
  );
});

it("distingue catálogo vazio de falha ao carregar as regiões", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValueOnce(Response.json([])).mockRejectedValueOnce(new Error()),
  );
  const { unmount } = render(await StatisticsPage());
  expect(screen.getByText("Nenhuma região cadastrada.")).toBeVisible();
  unmount();
  render(await StatisticsPage());
  expect(screen.getByRole("alert")).toHaveTextContent(
    "Não foi possível carregar as regiões.",
  );
});
