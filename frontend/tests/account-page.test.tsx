import { render, screen } from "@testing-library/react";
import { it, expect, vi } from "vitest";
import AccountPage from "@/app/conta/page";
vi.mock("@/features/conta/session", () => ({
  readSession: () =>
    Promise.resolve({ id: 1, nome: "Ana", email: "ana@example.org", papel: "usuario" }),
}));
vi.mock("@/features/ocorrencias/create-occurrence", () => ({
  loadTypes: () => Promise.resolve([]),
}));
vi.mock("@/features/ocorrencias/load-occurrences", () => ({
  loadOccurrences: () =>
    Promise.resolve(
      [1, 2].map((id) => ({
        id,
        autor_id: id,
        autor_nome: id === 1 ? "Ana" : "Bruno",
        tipo: "Tipo " + id,
        latitude: 0,
        longitude: 0,
        criada_em: "2026-01-01",
      })),
    ),
}));
it("mostra os dados da conta e apenas os registros do autor", async () => {
  render(await AccountPage());
  expect(screen.getByText("ana@example.org")).toBeVisible();
  expect(screen.getByRole("heading", { name: "Tipo 1" })).toBeVisible();
  expect(screen.getByText("Autor: Ana")).toBeVisible();
  expect(screen.queryByText("Tipo 2")).toBeNull();
});
