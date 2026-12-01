import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import UsersPage from "@/app/administracao/usuarios/page";
import RegionsPage from "@/app/administracao/regioes/page";
import { readSession } from "@/features/conta/data";

vi.mock("@/features/conta/data", () => ({ readSession: vi.fn() }));
vi.mock("next/cache", () => ({ revalidatePath: vi.fn() }));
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

const admin = {
  id: 1,
  nome: "Ana",
  email: "ana@example.org",
  papel: "administrador" as const,
  restrita: false,
};
afterEach(() => {
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
  vi.resetAllMocks();
});

it("bloqueia as rotas administrativas para visitantes e usuários comuns", async () => {
  vi.mocked(readSession)
    .mockResolvedValueOnce(null)
    .mockResolvedValueOnce({ ...admin, papel: "usuario" as const });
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
    vi.fn().mockResolvedValue(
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
  vi.stubGlobal("fetch", () => Promise.resolve(Response.json([])));
  render(await RegionsPage());
  expect(screen.getByRole("alert")).toHaveTextContent("Configure a chave");
});

it("destaca a própria conta e confirma ações somente para outra conta", async () => {
  vi.mocked(readSession).mockResolvedValue(admin);
  const other = {
    id: 2,
    nome: "Bruno",
    email: "bruno@example.org",
    papel: "usuario",
    restrita: false,
  };
  const fetchMock = vi
    .fn<typeof fetch>()
    .mockResolvedValueOnce(Response.json([{ ...admin, restrita: false }, other]))
    .mockResolvedValueOnce(Response.json({ id: 2, restrita: true }))
    .mockResolvedValueOnce(new Response(null, { status: 204 }));
  vi.stubGlobal("fetch", fetchMock);
  const show = Object.getOwnPropertyDescriptor(
    HTMLDialogElement.prototype,
    "showModal",
  );
  const close = Object.getOwnPropertyDescriptor(HTMLDialogElement.prototype, "close");
  Object.defineProperties(HTMLDialogElement.prototype, {
    showModal: {
      configurable: true,
      value(this: HTMLDialogElement) {
        this.open = true;
      },
    },
    close: {
      configurable: true,
      value(this: HTMLDialogElement) {
        this.open = false;
      },
    },
  });
  try {
    render(await UsersPage());
    const [own, target] = screen.getAllByRole("listitem");
    expect(own).toHaveClass("own-account");
    expect(
      within(own).getByRole("link", { name: "Gerenciar minha conta" }),
    ).toHaveAttribute("href", "/conta");
    expect(within(own).queryByRole("button")).toBeNull();
    fireEvent.click(within(target).getByRole("button", { name: "Restringir conta" }));
    fireEvent.click(screen.getByRole("button", { name: "Cancelar" }));
    expect(fetchMock).toHaveBeenCalledTimes(1);
    fireEvent.click(within(target).getByRole("button", { name: "Restringir conta" }));
    fireEvent.click(screen.getByRole("button", { name: "Confirmar" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(fetchMock.mock.calls[1][1]).toMatchObject({
      method: "PUT",
      body: '{"restrita":true}',
    });
    fireEvent.click(within(target).getByRole("button", { name: "Excluir conta" }));
    expect(screen.getByRole("dialog", { name: "Excluir conta" })).toHaveTextContent(
      other.email,
    );
    fireEvent.click(screen.getByRole("button", { name: "Confirmar" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(fetchMock.mock.calls[2][1]).toMatchObject({
      method: "DELETE",
      body: '{"confirmar":true}',
    });
  } finally {
    for (const [key, descriptor] of [
      ["showModal", show],
      ["close", close],
    ] as const) {
      if (descriptor)
        Object.defineProperty(HTMLDialogElement.prototype, key, descriptor);
      else Reflect.deleteProperty(HTMLDialogElement.prototype, key);
    }
  }
});
