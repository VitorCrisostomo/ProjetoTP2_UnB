import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import FollowedPage from "@/app/acompanhamentos/page";
import { readSession } from "@/features/conta/data";
import { markerFollow } from "@/features/mapa/components/marker-follow";
import { followOccurrence } from "@/features/ocorrencias/actions";
import { OccurrenceList } from "@/features/ocorrencias/components/occurrence-list";
import { occurrence } from "./helpers";

const { invalidate } = vi.hoisted(() => ({ invalidate: vi.fn() }));
vi.mock("@/features/conta/data", () => ({ readSession: vi.fn() }));
vi.mock("next/cache", () => ({ revalidatePath: invalidate }));
vi.mock("next/headers", () => ({
  cookies: () => Promise.resolve({ get: () => ({ value: "teste" }) }),
}));
vi.mock("next/navigation", () => ({
  redirect: (path: string) => {
    throw new Error(path);
  },
}));

const account = {
  id: 1,
  nome: "Ana",
  email: "ana@example.org",
  papel: "usuario" as const,
  restrita: false,
};
const own = occurrence({ id: 7, tipo: "Buraco", autor_id: 1 });
const other = occurrence({ id: 8, tipo: "Iluminação", autor_id: 42 });

/** Lista de ocorrências com o botão de acompanhar habilitado. */
function renderList(followed: number[]) {
  render(
    <OccurrenceList occurrences={[own, other]} accountId={1} followed={followed} />,
  );
}

/** Simula a resposta do backend para a próxima chamada. */
function backend(response: Response) {
  const api = vi.fn<typeof fetch>().mockResolvedValue(response);
  vi.stubGlobal("fetch", api);
  return api;
}

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetAllMocks();
});

it("T15-c1: redireciona para o login sem sessão", async () => {
  vi.mocked(readSession).mockResolvedValue(null);
  await expect(FollowedPage()).rejects.toThrow("/login");
});

it.each([
  [8, "ambas"],
  [0, "acompanhar"],
  [Number.NaN, "deixar"],
])(
  "T15-c2: rejeita a operação inválida (%s, %s) sem chamar o backend",
  async (id, op) => {
    const api = backend(new Response(null, { status: 201 }));
    const result = await followOccurrence(id, op as "acompanhar");
    expect(result.error).toBe("Operação inválida.");
    expect(api).not.toHaveBeenCalled();
  },
);

it("T15-c3: exibe a lista de ocorrências acompanhadas", async () => {
  vi.mocked(readSession).mockResolvedValue(account);
  const api = backend(
    Response.json([other, occurrence({ id: 9, tipo: "Alagamento", autor_id: 43 })]),
  );
  render(await FollowedPage());
  expect(api).toHaveBeenCalledWith("http://127.0.0.1:5000/acompanhamentos", {
    headers: { Cookie: "session=teste" },
    cache: "no-store",
  });
  expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(
    "Ocorrências acompanhadas",
  );
  const items = screen.getAllByRole("listitem");
  expect(items).toHaveLength(2);
  expect(items[0]).toHaveTextContent("Iluminação");
  expect(items[1]).toHaveTextContent("Alagamento");
  expect(screen.getAllByRole("button", { name: "Deixar de acompanhar" })).toHaveLength(
    2,
  );
});

it("T15-c3: informa quando nenhuma ocorrência é acompanhada", async () => {
  vi.mocked(readSession).mockResolvedValue(account);
  backend(Response.json([]));
  render(await FollowedPage());
  expect(
    screen.getByText("Você ainda não acompanha nenhuma ocorrência."),
  ).toBeVisible();
});

it("T15-c4: esconde o botão na própria ocorrência e exibe o erro do backend", async () => {
  const api = backend(
    Response.json(
      { erro: "Não é permitido acompanhar a própria ocorrência." },
      { status: 403 },
    ),
  );
  renderList([]);
  const [mine, theirs] = screen.getAllByRole("listitem");
  expect(within(mine).queryByRole("button", { name: /acompanhar/i })).toBeNull();
  fireEvent.click(within(theirs).getByRole("button", { name: "Acompanhar" }));
  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Não é permitido acompanhar a própria ocorrência.",
  );
  expect(within(theirs).getByRole("button", { name: "Acompanhar" })).toBeVisible();
  expect(api).toHaveBeenCalledOnce();
});

it("T15-c5: adiciona a ocorrência à lista de acompanhadas", async () => {
  const api = backend(
    Response.json({ mensagem: "Ocorrência acompanhada com sucesso." }, { status: 201 }),
  );
  renderList([]);
  fireEvent.click(screen.getByRole("button", { name: "Acompanhar" }));
  expect(
    await screen.findByRole("button", { name: "Deixar de acompanhar" }),
  ).toBeVisible();
  expect(screen.getByRole("status")).toHaveTextContent(
    "Ocorrência acompanhada com sucesso.",
  );
  const [url, options] = api.mock.calls[0];
  expect(url).toMatch(/\/ocorrencias\/8\/acompanhamento$/);
  expect(options).toMatchObject({
    method: "POST",
    headers: { Cookie: "session=teste" },
  });
  expect(invalidate).toHaveBeenCalledWith("/", "layout");
});

it("T15-c6: informa que a ocorrência já é acompanhada", async () => {
  backend(Response.json({ erro: "Ocorrência já acompanhada." }, { status: 409 }));
  renderList([]);
  fireEvent.click(screen.getByRole("button", { name: "Acompanhar" }));
  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Ocorrência já acompanhada.",
  );
  expect(screen.getByRole("button", { name: "Deixar de acompanhar" })).toBeVisible();
});

it("T15-c7: informa que a ocorrência não está sendo acompanhada", async () => {
  const api = backend(
    Response.json({ erro: "Acompanhamento não encontrado." }, { status: 404 }),
  );
  renderList([8]);
  fireEvent.click(screen.getByRole("button", { name: "Deixar de acompanhar" }));
  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Acompanhamento não encontrado.",
  );
  expect(screen.getByRole("button", { name: "Acompanhar" })).toBeVisible();
  expect(api.mock.calls[0][1]).toMatchObject({ method: "DELETE" });
});

it("T15-c8: remove a ocorrência da lista e o botão volta a Acompanhar", async () => {
  const api = backend(
    Response.json({ mensagem: "Acompanhamento removido com sucesso." }),
  );
  renderList([8]);
  fireEvent.click(screen.getByRole("button", { name: "Deixar de acompanhar" }));
  expect(await screen.findByRole("button", { name: "Acompanhar" })).toBeVisible();
  expect(screen.getByRole("status")).toHaveTextContent(
    "Acompanhamento removido com sucesso.",
  );
  expect(api.mock.calls[0][0]).toMatch(/\/ocorrencias\/8\/acompanhamento$/);
  expect(api.mock.calls[0][1]).toMatchObject({ method: "DELETE" });
});

it("T15-c8: a ocorrência sai da página de acompanhadas", async () => {
  vi.mocked(readSession).mockResolvedValue(account);
  vi.stubGlobal(
    "fetch",
    vi
      .fn<typeof fetch>()
      .mockResolvedValueOnce(Response.json([other]))
      .mockResolvedValueOnce(
        Response.json({ mensagem: "Acompanhamento removido com sucesso." }),
      ),
  );
  render(await FollowedPage());
  fireEvent.click(screen.getByRole("button", { name: "Deixar de acompanhar" }));
  await waitFor(() => expect(screen.queryAllByRole("listitem")).toHaveLength(0));
  expect(screen.getByRole("status")).toHaveTextContent(
    "Acompanhamento removido com sucesso.",
  );
});

it("T15-c5/c8: o balão do marcador alterna o acompanhamento", async () => {
  const onChange = vi.fn();
  const api = vi
    .fn<typeof fetch>()
    .mockResolvedValueOnce(new Response(null, { status: 201 }))
    .mockResolvedValueOnce(new Response(null, { status: 200 }));
  vi.stubGlobal("fetch", api);
  const balloon = markerFollow(8, false, onChange);
  document.body.append(balloon);
  const panel = within(balloon);
  fireEvent.click(panel.getByRole("button", { name: "Acompanhar" }));
  expect(
    await panel.findByRole("button", { name: "Deixar de acompanhar" }),
  ).toBeVisible();
  expect(panel.getByRole("status")).toHaveTextContent(
    "Ocorrência acompanhada com sucesso.",
  );
  expect(onChange).toHaveBeenLastCalledWith(true);
  fireEvent.click(panel.getByRole("button", { name: "Deixar de acompanhar" }));
  expect(await panel.findByRole("button", { name: "Acompanhar" })).toBeVisible();
  expect(onChange).toHaveBeenLastCalledWith(false);
  expect(api.mock.calls.map(([, options]) => options?.method)).toEqual([
    "POST",
    "DELETE",
  ]);
  expect(invalidate).not.toHaveBeenCalled();
  balloon.remove();
});
