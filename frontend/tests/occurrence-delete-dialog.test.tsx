import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { OccurrenceDeleteDialog } from "@/features/ocorrencias/components/occurrence-delete-dialog";
import { manageOccurrence } from "@/features/ocorrencias/create-occurrence";

vi.mock("@/features/ocorrencias/create-occurrence", () => ({
  manageOccurrence: vi.fn(),
}));

it("mostra a ocorrência e só envia a exclusão após confirmação", async () => {
  const occurrence = {
    id: 8,
    tipo: "Iluminação pública",
    descricao: "Poste apagado",
    latitude: -15.8,
    longitude: -47.9,
    criada_em: "2026-11-30T12:00:00Z",
  };
  const onClose = vi.fn();
  vi.mocked(manageOccurrence).mockResolvedValue({});
  const prototype = HTMLDialogElement.prototype;
  const previous = Object.getOwnPropertyDescriptor(prototype, "showModal");
  Object.defineProperty(prototype, "showModal", {
    configurable: true,
    value(this: HTMLDialogElement) {
      this.open = true;
    },
  });
  try {
    const { unmount } = render(
      <OccurrenceDeleteDialog occurrence={occurrence} onClose={onClose} />,
    );
    expect(screen.getByRole("dialog", { name: "Excluir ocorrência" })).toBeVisible();
    expect(screen.getByText("Poste apagado")).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "Cancelar" }));
    expect(manageOccurrence).not.toHaveBeenCalled();
    unmount();
    render(<OccurrenceDeleteDialog occurrence={occurrence} onClose={onClose} />);
    fireEvent.click(screen.getByRole("button", { name: "Confirmar exclusão" }));
    expect(manageOccurrence).toHaveBeenCalledWith(8, null);
    await waitFor(() => expect(onClose).toHaveBeenCalledTimes(2));
  } finally {
    if (previous) Object.defineProperty(prototype, "showModal", previous);
    else Reflect.deleteProperty(prototype, "showModal");
  }
});
