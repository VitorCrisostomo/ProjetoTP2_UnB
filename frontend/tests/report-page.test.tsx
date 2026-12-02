import { render, screen, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import ReportPage from "@/app/administracao/relatorio/page";
import { readSession } from "@/features/conta/data";

vi.mock("@/features/conta/data", () => ({ readSession: vi.fn() }));
vi.mock("next/headers", () => ({
  cookies: () => Promise.resolve({ get: () => ({ value: "teste" }) }),
}));
vi.mock("next/navigation", () => ({
  redirect: (path: string) => {
    throw new Error(path);
  },
}));

const admin = {
  id: 1,
  nome: "Ana",
  email: "ana@example.org",
  papel: "administrador" as const,
  restrita: false,
};

const period = (params: Record<string, string>) => ({
  searchParams: Promise.resolve(params),
});

/** Valor exibido ao lado do rótulo de um total do relatório. */
const total = (label: string) => screen.getByText(label).nextElementSibling;

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetAllMocks();
});

it("T21-c1: redireciona para o login sem sessão", async () => {
  vi.mocked(readSession).mockResolvedValue(null);
  await expect(ReportPage(period({}))).rejects.toThrow("/login");
});

it("T21-c2: informa a falta de permissão ao usuário comum", async () => {
  vi.mocked(readSession).mockResolvedValue({ ...admin, papel: "usuario" });
  const api = vi.fn();
  vi.stubGlobal("fetch", api);
  render(await ReportPage(period({ inicio: "2026-11-01", fim: "2026-11-30" })));
  expect(screen.getByRole("alert")).toHaveTextContent(
    "Você não tem permissão para gerar o relatório.",
  );
  expect(screen.queryByRole("button", { name: "Gerar relatório" })).toBeNull();
  expect(api).not.toHaveBeenCalled();
});

it("exibe o formulário do período sem consultar o relatório", async () => {
  vi.mocked(readSession).mockResolvedValue(admin);
  const api = vi.fn();
  vi.stubGlobal("fetch", api);
  render(await ReportPage(period({})));
  expect(screen.getByLabelText("Início")).toHaveAttribute("type", "date");
  expect(screen.getByLabelText("Fim")).toHaveAttribute("type", "date");
  expect(screen.getByRole("button", { name: "Gerar relatório" })).toBeVisible();
  expect(api).not.toHaveBeenCalled();
});

it.each([
  [
    { inicio: "2026-11-30", fim: "2026-11-01" },
    "A data final deve ser igual ou posterior à data inicial.",
  ],
  [{ inicio: "2026-11-01", fim: "" }, "Informe o início e o fim do período."],
])("T21-c3: rejeita o período inválido %o sem consultar", async (params, text) => {
  vi.mocked(readSession).mockResolvedValue(admin);
  const api = vi.fn();
  vi.stubGlobal("fetch", api);
  render(await ReportPage(period(params)));
  expect(screen.getByRole("alert")).toHaveTextContent(text);
  expect(screen.queryByText("Usuários ativos")).toBeNull();
  expect(api).not.toHaveBeenCalled();
});

it("T21-c3: exibe o erro de período devolvido pelo backend", async () => {
  vi.mocked(readSession).mockResolvedValue(admin);
  vi.stubGlobal(
    "fetch",
    vi
      .fn()
      .mockResolvedValue(Response.json({ erro: "Período inválido." }, { status: 400 })),
  );
  render(await ReportPage(period({ inicio: "2026-11-01", fim: "2026-11-30" })));
  expect(screen.getByRole("alert")).toHaveTextContent("Período inválido.");
  expect(screen.queryByText("Usuários ativos")).toBeNull();
});

it("T21-c4: informa o relatório zerado junto com os totais", async () => {
  vi.mocked(readSession).mockResolvedValue(admin);
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(
      Response.json({
        inicio: "2000-01-01",
        fim: "2000-12-31",
        total_ocorrencias: 0,
        total_usuarios: 0,
        total_pesquisas: 0,
        por_tipo: [],
        por_regiao: [],
      }),
    ),
  );
  render(await ReportPage(period({ inicio: "2000-01-01", fim: "2000-12-31" })));
  expect(screen.getByText("Nenhum registro no período selecionado.")).toBeVisible();
  expect(total("Usuários ativos")).toHaveTextContent("0");
  expect(total("Pesquisas realizadas")).toHaveTextContent("0");
  expect(total("Ocorrências registradas")).toHaveTextContent("0");
  expect(total("Ocorrências por usuário ativo")).toHaveTextContent("0");
  expect(screen.queryByRole("table")).toBeNull();
});

it("T21-c5: exibe os totais, a estatística de uso e as distribuições", async () => {
  vi.mocked(readSession).mockResolvedValue(admin);
  const api = vi.fn<typeof fetch>().mockResolvedValue(
    Response.json({
      inicio: "2026-11-01",
      fim: "2026-11-30",
      total_ocorrencias: 3,
      total_usuarios: 2,
      total_pesquisas: 5,
      por_tipo: [
        { tipo_id: 1, tipo: "Buraco", total: 2 },
        { tipo_id: 2, tipo: "Alagamento", total: 1 },
      ],
      por_regiao: [
        { regiao_id: 1, regiao: "Plano Piloto", total: 2 },
        { regiao_id: 2, regiao: "Outra região", total: 1 },
      ],
    }),
  );
  vi.stubGlobal("fetch", api);
  render(await ReportPage(period({ inicio: "2026-11-01", fim: "2026-11-30" })));

  expect(api).toHaveBeenCalledWith(
    "http://127.0.0.1:5000/ocorrencias/relatorio?inicio=2026-11-01&fim=2026-11-30",
    { headers: { Cookie: "session=teste" }, cache: "no-store" },
  );
  expect(screen.getByLabelText("Início")).toHaveValue("2026-11-01");
  expect(screen.getByLabelText("Fim")).toHaveValue("2026-11-30");
  expect(total("Usuários ativos")).toHaveTextContent("2");
  expect(total("Pesquisas realizadas")).toHaveTextContent("5");
  expect(total("Ocorrências registradas")).toHaveTextContent("3");
  expect(total("Ocorrências por usuário ativo")).toHaveTextContent("1,5");
  expect(screen.queryByText("Nenhum registro no período selecionado.")).toBeNull();

  for (const [name, first, second] of [
    ["Ocorrências por tipo", "Buraco", "Alagamento"],
    ["Ocorrências por região", "Plano Piloto", "Outra região"],
  ]) {
    const [, top, other] = within(screen.getByRole("table", { name })).getAllByRole(
      "row",
    );
    expect(top).toHaveTextContent(`${first}2`);
    expect(top).toHaveClass("highlight");
    expect(other).toHaveTextContent(`${second}1`);
    expect(other).not.toHaveClass("highlight");
  }
});
