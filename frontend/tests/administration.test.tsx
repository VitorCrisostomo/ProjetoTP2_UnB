import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import UsersPage from "@/app/administracao/usuarios/page";
import RegionsPage from "@/app/administracao/regioes/page";
import { TypeList } from "@/features/administracao/components/type-list";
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
        admin,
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
    .mockResolvedValueOnce(Response.json([admin, other]))
    .mockResolvedValueOnce(Response.json({ id: 2, restrita: true }))
    .mockResolvedValueOnce(new Response(null, { status: 204 }));
  vi.stubGlobal("fetch", fetchMock);
  render(await UsersPage());
  const [own, target] = screen.getAllByRole("listitem");
  expect(own).toHaveClass("highlight");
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
});

it.each([
  ["Adicionar tipo de ocorrência", "POST", "/tipos", "Salvar"],
  ["Editar", "PUT", "/tipos/5", "Salvar"],
  ["Excluir", "POST", "/tipos/5/desativar", "Confirmar exclusão"],
])("permite %s um tipo de ocorrência", async (label, method, path, confirm) => {
  const api = vi.fn().mockResolvedValue(Response.json({ id: 5, nome: "Alagamento" }));
  vi.stubGlobal("fetch", api);
  render(<TypeList types={[{ id: 5, nome: "Buraco" }]} />);
  const list = screen.getByRole("region", { name: "Lista de tipos de ocorrência" });
  const add = screen.getByRole("button", { name: "Adicionar tipo de ocorrência" });
  expect(list).not.toContainElement(add);
  fireEvent.click(screen.getByRole("button", { name: label }));
  const dialog = within(screen.getByRole("dialog"));
  if (label !== "Excluir") {
    const input = dialog.getByLabelText("Nome do tipo");
    expect(input).toHaveValue(label === "Editar" ? "Buraco" : "");
    fireEvent.change(input, { target: { value: " " } });
    fireEvent.click(dialog.getByRole("button", { name: confirm }));
    expect(await dialog.findByRole("alert")).toHaveTextContent("Informe o nome");
    fireEvent.change(input, { target: { value: "Alagamento" } });
  }
  fireEvent.click(dialog.getByRole("button", { name: confirm }));
  await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
  expect(api).toHaveBeenCalledOnce();
  const [url, options] = api.mock.calls[0] as [string, RequestInit];
  expect(url).toMatch(new RegExp(`${path}$`));
  expect(options).toMatchObject({ method });
  expect(options.body).toBe(
    label === "Excluir" ? undefined : JSON.stringify({ nome: "Alagamento" }),
  );
});

it("informa falha ao carregar os tipos", () => {
  render(<TypeList types={null} />);
  expect(screen.getByRole("alert")).toHaveTextContent("Não foi possível carregar");
});
