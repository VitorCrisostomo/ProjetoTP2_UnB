import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { it, expect, vi } from "vitest";
import { NotificationBell } from "@/features/conta/components/notification-bell";
import { loadInbox } from "@/features/conta/load-inbox";
vi.mock("@/features/conta/load-inbox", () => ({ loadInbox: vi.fn() }));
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
