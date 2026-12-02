import { render, screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { PageTabs } from "@/components/page-tabs";

vi.mock("next/navigation", () => ({ usePathname: () => "/administracao/regioes" }));

it("marca a página atual e mostra a administração só para administradores", () => {
  const { rerender } = render(<PageTabs admin={false} />);
  expect(screen.getByRole("link", { name: "Lista de Ocorrências" })).toHaveAttribute(
    "href",
    "/ocorrencias",
  );
  expect(screen.getByRole("link", { name: "Acompanhadas" })).toHaveAttribute(
    "href",
    "/acompanhamentos",
  );
  expect(screen.queryByRole("navigation", { name: "Administração" })).toBeNull();
  rerender(<PageTabs admin />);
  expect(screen.getByRole("link", { name: "Regiões Habilitadas" })).toHaveAttribute(
    "aria-current",
    "page",
  );
  expect(screen.getByRole("link", { name: "Relatório" })).toHaveAttribute(
    "href",
    "/administracao/relatorio",
  );
  expect(screen.getByRole("link", { name: "Mapa" })).not.toHaveAttribute(
    "aria-current",
  );
});
