import { fireEvent, render, screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import Home from "@/app/page";
import LoginPage from "@/app/login/page";
import RegistrationPage from "@/app/cadastro/page";
import { readSession } from "@/features/conta/data";
import { login } from "@/features/conta/actions";

vi.mock("@/features/conta/data", () => ({ readSession: vi.fn() }));
vi.mock("@/features/conta/actions", () => ({ login: vi.fn(), register: vi.fn() }));
vi.mock("next/navigation", () => ({
  redirect: (path: string) => {
    throw new Error(path);
  },
}));

it("disponibiliza o cadastro no login e mostra a mensagem de erro", async () => {
  vi.mocked(readSession).mockResolvedValueOnce(null);
  vi.mocked(login).mockResolvedValueOnce({ error: "Credenciais inválidas." });
  render(await LoginPage());
  expect(screen.getByRole("link", { name: "Criar conta" })).toHaveAttribute(
    "href",
    "/cadastro",
  );
  fireEvent.change(screen.getByLabelText("E-mail"), {
    target: { value: "ana@example.invalid" },
  });
  fireEvent.change(screen.getByLabelText("Senha"), { target: { value: "Teste123" } });
  fireEvent.submit(screen.getByRole("button", { name: "Entrar" }).closest("form")!);
  expect(await screen.findByRole("alert")).toHaveTextContent("Credenciais inválidas.");
  expect(vi.mocked(login).mock.calls[0][1].get("email")).toBe("ana@example.invalid");
});

it("pede nome e uma senha nova no formulário de cadastro", async () => {
  vi.mocked(readSession).mockResolvedValueOnce(null);
  render(await RegistrationPage());
  expect(screen.getByLabelText("Nome")).toBeRequired();
  expect(screen.getByLabelText("Senha")).toHaveAttribute(
    "autocomplete",
    "new-password",
  );
});

it("leva à página de mapa pela raiz ou quando a sessão já existe", async () => {
  const account = {
    id: 1,
    nome: "Ana",
    email: "ana@example.invalid",
    papel: "usuario" as const,
    restrita: false,
  };
  vi.mocked(readSession).mockResolvedValueOnce(account).mockResolvedValueOnce(account);
  expect(Home).toThrow("/mapa");
  await expect(LoginPage()).rejects.toThrow("/mapa");
  await expect(RegistrationPage()).rejects.toThrow("/mapa");
});
