import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { clearNotifications, loadNotifications } from "@/features/conta/actions";
import { NotificationBell } from "@/features/conta/components/notification-bell";

vi.mock("@/features/conta/actions", () => ({
  loadNotifications: vi.fn(),
  clearNotifications: vi.fn(),
}));

it("destaca avisos novos e lembra os avisos vistos ao reabrir", async () => {
  vi.mocked(loadNotifications).mockResolvedValue([
    { id: 7, mensagem: "Nova ocorrência" },
  ]);
  const view = render(<NotificationBell accountId={4} />);
  fireEvent.click(await screen.findByRole("button", { name: /novas notificações/i }));
  expect(await screen.findByText("Nova ocorrência")).toBeVisible();
  fireEvent.keyDown(document, { key: "Escape" });
  expect(screen.queryByText("Nova ocorrência")).toBeNull();
  view.unmount();
  render(<NotificationBell accountId={4} />);
  await waitFor(() => expect(loadNotifications).toHaveBeenCalledTimes(3));
  expect(screen.getByRole("button", { name: "Notificações" })).toBeVisible();
});

it("limpa os avisos exibidos fora da lista rolável e informa falhas", async () => {
  vi.mocked(loadNotifications).mockResolvedValue([{ id: 12, mensagem: "Alagamento" }]);
  vi.mocked(clearNotifications)
    .mockResolvedValueOnce({ error: "Sua sessão expirou." })
    .mockResolvedValueOnce({});
  render(<NotificationBell accountId={8} />);
  fireEvent.click(await screen.findByRole("button", { name: /novas notificações/i }));
  const list = await screen.findByRole("list", { name: "Avisos" });
  const clear = screen.getByRole("button", { name: "Limpar notificações" });
  expect(list).not.toContainElement(clear);
  fireEvent.click(clear);
  expect(await screen.findByRole("alert")).toHaveTextContent("limpar");
  fireEvent.click(clear);
  expect(await screen.findByText("Nenhuma notificação.")).toBeVisible();
  expect(clearNotifications).toHaveBeenCalledWith(12);
  fireEvent.pointerDown(document.body);
  expect(screen.queryByText("Nenhuma notificação.")).toBeNull();
});
