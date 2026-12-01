import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { deleteOccurrence } from "@/features/ocorrencias/actions";
import { OccurrenceDeleteDialog } from "@/features/ocorrencias/components/occurrence-delete-dialog";
import { occurrence } from "./helpers";

vi.mock("@/features/ocorrencias/actions", () => ({ deleteOccurrence: vi.fn() }));

it("mostra o erro do backend e só fecha após a exclusão ser aceita", async () => {
  const onClose = vi.fn();
  vi.mocked(deleteOccurrence)
    .mockResolvedValueOnce({ error: "Sem permissão." })
    .mockRejectedValueOnce(new Error("offline"))
    .mockResolvedValueOnce({});
  render(
    <OccurrenceDeleteDialog
      occurrence={occurrence({ id: 8, tipo: "Iluminação", descricao: "Poste apagado" })}
      onClose={onClose}
    />,
  );
  expect(screen.getByRole("dialog", { name: "Excluir ocorrência" })).toHaveTextContent(
    "Poste apagado",
  );
  const confirm = screen.getByRole("button", { name: "Confirmar exclusão" });
  fireEvent.click(confirm);
  expect(await screen.findByRole("alert")).toHaveTextContent("Sem permissão.");
  fireEvent.click(confirm);
  expect(await screen.findByText(/Não foi possível concluir/)).toBeVisible();
  expect(onClose).not.toHaveBeenCalled();
  fireEvent.click(confirm);
  await waitFor(() => expect(onClose).toHaveBeenCalledOnce());
  expect(deleteOccurrence).toHaveBeenCalledWith(8);
});
