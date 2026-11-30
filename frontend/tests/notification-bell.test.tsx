import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { it, expect, vi } from "vitest";
import { NotificationBell } from "@/features/conta/components/notification-bell";
import { clearInbox, loadInbox } from "@/features/conta/load-inbox";
vi.mock("@/features/conta/load-inbox", () => ({
  loadInbox: vi.fn(),
  clearInbox: vi.fn(),
}));
it("destaca avisos novos e mantém os avisos vistos no balão", async () => {
  vi.mocked(loadInbox).mockResolvedValue([{ id: 7, mensagem: "Nova ocorrência" }]);
  const view = render(<NotificationBell accountId={4} />);
  fireEvent.click(await screen.findByRole("button", { name: /novas notificações/i }));
  expect(await screen.findByText("Nova ocorrência")).toBeVisible();
  fireEvent.keyDown(document, { key: "Escape" });
  expect(screen.queryByText("Nova ocorrência")).toBeNull();
  view.unmount();
  render(<NotificationBell accountId={4} />);
  await waitFor(() => expect(loadInbox).toHaveBeenCalledTimes(3));
  expect(screen.getByRole("button", { name: "Notificações" })).toBeVisible();
});

it("mantém a limpeza fora da lista rolável e remove os avisos exibidos", async () => {
  vi.mocked(loadInbox).mockResolvedValue([{ id: 12, mensagem: "Alagamento" }]);
  vi.mocked(clearInbox).mockResolvedValue(true);
  render(<NotificationBell accountId={8} />);
  fireEvent.click(await screen.findByRole("button", { name: /novas notificações/i }));
  const list = screen.getByRole("list", { name: "Ocorrências de interesse" });
  expect(list).toHaveAttribute("tabindex", "0");
  const clear = screen.getByRole("button", { name: "Limpar notificações" });
  expect(list).not.toContainElement(clear);
  fireEvent.click(clear);
  expect(await screen.findByText("Nenhuma notificação.")).toBeVisible();
  expect(clearInbox).toHaveBeenCalledWith(8, 12);
});
