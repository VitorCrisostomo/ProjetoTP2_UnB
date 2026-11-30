import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { TypeList } from "@/features/administracao/type-list";
import RegionsPage from "@/app/administracao/regioes/page";

vi.mock("@/features/administracao/admin-session", () => ({ requireAdmin: vi.fn() }));
vi.mock("next/cache", () => ({ revalidatePath: vi.fn() }));
vi.mock("next/headers", () => ({
  cookies: () => Promise.resolve({ get: () => ({ value: "teste" }) }),
}));
afterEach(() => {
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
});

it.each([
  ["Adicionar tipo de ocorrência", "POST", "/tipos"],
  ["Editar", "PUT", "/tipos/5"],
  ["Excluir", "POST", "/tipos/5/desativar"],
])("lista tipos e permite %s sem depender do mapa", async (label, method, path) => {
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
  vi.stubEnv("NEXT_PUBLIC_GOOGLE_MAPS_API_KEY", "");
  const api = vi
    .fn()
    .mockImplementation(() =>
      Promise.resolve(Response.json([{ id: 5, nome: "Buraco" }])),
    );
  vi.stubGlobal("fetch", api);
  render(await RegionsPage());
  expect(screen.getByText("Buraco")).toBeVisible();
  fireEvent.click(screen.getByRole("button", { name: label }));
  const dialog = within(screen.getByRole("dialog"));
  if (label !== "Excluir") {
    const input = dialog.getByLabelText("Nome do tipo");
    expect(input).toHaveValue(label === "Editar" ? "Buraco" : "");
    fireEvent.change(input, { target: { value: "Alagamento" } });
  }
  fireEvent.click(
    dialog.getByRole("button", {
      name: label === "Excluir" ? "Confirmar exclusão" : "Salvar",
    }),
  );
  await waitFor(() =>
    expect(api).toHaveBeenCalledWith(
      expect.stringMatching(new RegExp(path + "$")),
      expect.objectContaining({
        method,
        headers: { Cookie: "session=teste", "Content-Type": "application/json" },
        ...(label === "Excluir"
          ? {}
          : { body: JSON.stringify({ nome: "Alagamento" }) }),
      }),
    ),
  );
  await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
});

it("usa a área rolável da lista de ocorrências e mantém o botão de cadastro fora dela", () => {
  render(<TypeList types={[{ id: 1, nome: "Alagamento" }]} />);
  const list = screen.getByRole("region", { name: "Lista de tipos de ocorrência" });
  expect(list).toHaveClass("occurrence-results");
  expect(list).toHaveAttribute("tabindex", "0");
  expect(within(list).getByText("Alagamento")).toBeVisible();
  const add = screen.getByRole("button", { name: "Adicionar tipo de ocorrência" });
  expect(list).not.toContainElement(add);
  expect(add.closest(".map-creation")).not.toBeNull();
  expect(add).toHaveClass("map-primary");
});
