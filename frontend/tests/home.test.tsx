import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import Home from "@/app/ocorrencias/page";

import { readSession } from "@/features/conta/data";

vi.mock("@/features/conta/data", () => ({ readSession: vi.fn() }));

afterEach(() => {
  vi.unstubAllGlobals();
  vi.mocked(readSession).mockReset();
});

describe("listagem de ocorrências", () => {
  it("exibe tipo, localização e data de cada ocorrência", async () => {
    const fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: () =>
        Promise.resolve([
          {
            id: 7,
            tipo: "Buraco na calçada",
            autor_nome: "Ana Silva",
            latitude: -15.7942,
            longitude: -47.8822,
            criada_em: "2026-11-29T15:30:00+00:00",
          },
          {
            id: 8,
            tipo: "Iluminação",
            latitude: -15.8,
            longitude: -47.9,
            criada_em: "2026-11-28T15:30:00+00:00",
          },
        ]),
    });
    vi.stubGlobal("fetch", fetch);

    render(await Home());

    expect(
      screen.getByRole("heading", { level: 1, name: "Ocorrências" }),
    ).toBeVisible();
    expect(screen.getAllByRole("listitem")).toHaveLength(2);
    expect(screen.queryByRole("button", { name: "Excluir" })).toBeNull();
    expect(screen.getByRole("heading", { name: "Buraco na calçada" })).toBeVisible();
    expect(screen.getByText("Autor: Ana Silva")).toBeVisible();
    expect(screen.getByRole("heading", { name: "Iluminação" })).toBeVisible();
    expect(screen.getByText(/-15,7942.*-47,8822/)).toBeVisible();
    expect(screen.getByText(/29\/11\/2026/)).toBeVisible();
    expect(fetch).toHaveBeenCalledWith(
      "http://127.0.0.1:5000/ocorrencias",
      expect.objectContaining({ cache: "no-store" }),
    );
  });

  it("informa quando não há registros", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({ ok: true, json: () => Promise.resolve([]) }),
    );
    render(await Home());
    expect(screen.getByText("Nenhuma ocorrência registrada até agora.")).toBeVisible();
  });

  it("informa falha HTTP", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({ ok: false }));
    render(await Home());
    expect(screen.getByRole("alert")).toHaveTextContent(
      "Não foi possível carregar as ocorrências.",
    );
  });

  it("informa falha de conexão", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("offline")));
    render(await Home());
    expect(screen.getByRole("alert")).toHaveTextContent(
      "Não foi possível carregar as ocorrências.",
    );
  });

  it("informa resposta inesperada da API", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: () => Promise.resolve({ erro: "inválido" }),
      }),
    );
    render(await Home());
    expect(screen.getByRole("alert")).toHaveTextContent(
      "Não foi possível carregar as ocorrências.",
    );
  });
});

it.each(["usuario", "administrador"] as const)(
  "restringe o botão de exclusão para o perfil %s",
  async (papel) => {
    vi.mocked(readSession).mockResolvedValue({
      id: 1,
      nome: "Ana",
      email: "ana@example.org",
      papel,
      restrita: false,
    });
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        Response.json([
          {
            id: 7,
            autor_id: 42,
            tipo: "Buraco",
            latitude: -15.8,
            longitude: -47.9,
            criada_em: "2026-11-29T12:00:00Z",
          },
        ]),
      ),
    );
    render(await Home());
    const button = screen.queryByRole("button", { name: "Excluir" });
    if (papel === "administrador") expect(button).toBeVisible();
    else expect(button).toBeNull();
  },
);
