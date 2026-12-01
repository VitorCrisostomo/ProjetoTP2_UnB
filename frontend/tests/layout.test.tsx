import { renderToStaticMarkup } from "react-dom/server";
import { expect, it, vi } from "vitest";
import RootLayout from "@/app/layout";
import { readSession } from "@/features/conta/data";

vi.mock("@/features/conta/data", () => ({ readSession: vi.fn() }));

it("define o idioma e apresenta acesso para visitantes", async () => {
  vi.mocked(readSession).mockResolvedValueOnce(null);
  const html = renderToStaticMarkup(
    await RootLayout({ children: <p>Conteúdo de teste</p> }),
  );
  const document = new DOMParser().parseFromString(html, "text/html");
  expect(document.documentElement.lang).toBe("pt-BR");
  expect(document.body.textContent).toContain("Conteúdo de teste");
  expect(document.querySelector('a[href="/login"]')?.textContent).toBe("Entrar");
  expect(document.querySelector("button")).toBeNull();
});

it("mostra o nome da conta restaurada", async () => {
  vi.mocked(readSession).mockResolvedValueOnce({
    id: 1,
    nome: "Ana",
    email: "ana@example.invalid",
    papel: "usuario",
    restrita: false,
  });
  const html = renderToStaticMarkup(await RootLayout({ children: null }));
  expect(html).toContain("Ana");
  expect(html).toContain('aria-label="Notificações"');
  expect(html).not.toContain('href="/login"');
  const document = new DOMParser().parseFromString(html, "text/html");
  expect(document.querySelector("form button")?.textContent).toBe("Sair");
});
