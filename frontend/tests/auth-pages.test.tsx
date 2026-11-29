import { fireEvent, render, screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import Home from "@/app/page";
import LoginPage from "@/app/login/page";
import RegistrationPage from "@/app/cadastro/page";
import { readSession } from "@/features/conta/session";
import { login } from "@/features/conta/auth-actions";

vi.mock("@/features/conta/session", () => ({ readSession: vi.fn() }));
vi.mock("@/features/conta/auth-actions", () => ({ login: vi.fn(), register: vi.fn() }));
vi.mock("next/navigation", () => ({
  redirect: (path: string) => {
    throw new Error(path);
  },
}));

it("disponibiliza cadastro e o link discreto de moderação no login", async () => {
  vi.mocked(readSession).mockResolvedValueOnce(null);
  render(await LoginPage({ searchParams: Promise.resolve({}) }));
  expect(screen.getByRole("link", { name: "Criar conta" })).toHaveAttribute(
    "href",
    "/cadastro",
  );
  expect(screen.getByRole("link", { name: "Entrar como moderador" })).toHaveAttribute(
    "href",
    "/login?moderacao=1",
  );
});

it("envia o acesso de moderação e mostra a mensagem de erro do login", async () => {
  vi.mocked(readSession).mockResolvedValueOnce(null);
  vi.mocked(login).mockResolvedValueOnce({ error: "Sem acesso" });
  render(await LoginPage({ searchParams: Promise.resolve({ moderacao: "1" }) }));
  fireEvent.change(screen.getByLabelText("E-mail"), {
    target: { value: "ana@example.invalid" },
  });
  fireEvent.change(screen.getByLabelText("Senha"), { target: { value: "Teste123" } });
  fireEvent.submit(screen.getByRole("button", { name: "Entrar" }).closest("form")!);
  expect(await screen.findByRole("alert")).toHaveTextContent("Sem acesso");
  expect(vi.mocked(login).mock.calls[0][1].get("moderacao")).toBe("true");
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
    papel: "usuario",
  };
  vi.mocked(readSession).mockResolvedValueOnce(account).mockResolvedValueOnce(account);
  expect(Home).toThrow("/mapa");
  await expect(LoginPage({ searchParams: Promise.resolve({}) })).rejects.toThrow(
    "/mapa",
  );
  await expect(RegistrationPage()).rejects.toThrow("/mapa");
});
