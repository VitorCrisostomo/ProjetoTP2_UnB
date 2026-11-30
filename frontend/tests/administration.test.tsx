import { render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import UsersPage from "@/app/administracao/usuarios/page";
import RegionsPage from "@/app/administracao/regioes/page";
import { readSession } from "@/features/conta/session";

vi.mock("@/features/conta/session", () => ({ readSession: vi.fn() }));
vi.mock("next/headers", () => ({
  cookies: () => Promise.resolve({ get: () => ({ value: "teste" }) }),
}));
vi.mock("next/navigation", () => ({
  redirect: (path: string) => {
    throw new Error(path);
  },
}));
vi.mock("@/features/mapa/components/occurrence-map", () => ({
  OccurrenceMap: ({ regions }: { regions: { nome: string }[] }) => (
    <div>{regions.map((region) => region.nome).join(", ")}</div>
  ),
}));

const admin = { id: 1, nome: "Ana", email: "ana@example.org", papel: "administrador" };
afterEach(() => {
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
  vi.resetAllMocks();
});

it("bloqueia as rotas administrativas para visitantes e usuários comuns", async () => {
  vi.mocked(readSession)
    .mockResolvedValueOnce(null)
    .mockResolvedValueOnce({ ...admin, papel: "usuario" });
  await expect(UsersPage()).rejects.toThrow("/login");
  await expect(RegionsPage()).rejects.toThrow("/mapa");
});

it("lista dados e status das contas para o administrador", async () => {
  vi.mocked(readSession).mockResolvedValue(admin);
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(
      Response.json([
        { ...admin, restrita: false },
        {
          id: 2,
          nome: "Bruno",
          email: "bruno@example.org",
          papel: "usuario",
          restrita: true,
        },
      ]),
    ),
  );
  render(await UsersPage());
  expect(screen.getByText("bruno@example.org")).toBeVisible();
  expect(screen.getByText(/Conta restrita/)).toBeVisible();
  expect(screen.getByText(/Conta ativa/)).toBeVisible();
  expect(
    screen.getByRole("link", { name: "Gerenciamento de Usuários" }),
  ).toHaveAttribute("aria-current", "page");
});

it.each([false, true])(
  "avisa quando a consulta de contas falha ou está vazia (%s)",
  async (empty) => {
    vi.mocked(readSession).mockResolvedValue(admin);
    vi.stubGlobal(
      "fetch",
      vi
        .fn()
        .mockResolvedValue(
          empty ? Response.json([]) : new Response(null, { status: 500 }),
        ),
    );
    render(await UsersPage());
    expect(
      screen.getByText(
        empty ? "Nenhum usuário cadastrado." : "Não foi possível carregar os usuários.",
      ),
    ).toBeVisible();
  },
);

it("carrega as regiões no mapa administrativo", async () => {
  vi.mocked(readSession).mockResolvedValue(admin);
  vi.stubEnv("NEXT_PUBLIC_GOOGLE_MAPS_API_KEY", "mapa-teste");
  vi.stubGlobal(
    "fetch",
    vi
      .fn()
      .mockResolvedValue(
        Response.json([
          {
            id: 1,
            nome: "Plano Piloto",
            lat_min: -16,
            lat_max: -15,
            lon_min: -48,
            lon_max: -47,
          },
        ]),
      ),
  );
  render(await RegionsPage());
  expect(screen.getByText("Plano Piloto")).toBeVisible();
  expect(screen.getByRole("link", { name: "Regiões Habilitadas" })).toHaveAttribute(
    "aria-current",
    "page",
  );
});

it("avisa quando falta a chave do mapa", async () => {
  vi.mocked(readSession).mockResolvedValue(admin);
  vi.stubEnv("NEXT_PUBLIC_GOOGLE_MAPS_API_KEY", "");
  render(await RegionsPage());
  expect(screen.getByRole("alert")).toHaveTextContent("Configure a chave");
});
