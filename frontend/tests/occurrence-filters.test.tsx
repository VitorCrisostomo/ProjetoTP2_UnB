import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { OccurrenceList } from "@/features/ocorrencias/components/occurrence-list";

const occurrences = [
  { id: 1, tipo: "Iluminação", criada_em: "2026-11-29T02:59:59Z" },
  { id: 2, tipo: "Calçada", criada_em: "2026-11-29T03:00:00Z" },
  { id: 3, tipo: "Resíduos", criada_em: "2026-11-30T03:00:00Z" },
].map((occurrence) => ({ ...occurrence, latitude: -15.8, longitude: -47.9 }));

describe("filtros de ocorrências", () => {
  it("combina tipos selecionados e restaura a lista ao limpar", () => {
    render(<OccurrenceList occurrences={occurrences} />);
    fireEvent.click(screen.getByRole("checkbox", { name: "Iluminação" }));
    fireEvent.click(screen.getByRole("checkbox", { name: "Resíduos" }));
    expect(screen.getAllByRole("listitem")).toHaveLength(2);
    expect(screen.queryByRole("heading", { name: "Calçada" })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Limpar filtros" }));
    expect(screen.getAllByRole("listitem")).toHaveLength(3);
    expect(screen.getByRole("checkbox", { name: "Iluminação" })).not.toBeChecked();
  });

  it("combina o período inclusivo de Brasília com o tipo", () => {
    render(<OccurrenceList occurrences={occurrences} />);
    for (const label of ["Data inicial", "Data final"]) {
      fireEvent.change(screen.getByLabelText(label), {
        target: { value: "2026-11-29" },
      });
    }
    expect(screen.getAllByRole("listitem")).toHaveLength(1);
    expect(screen.getByRole("heading", { name: "Calçada" })).toBeVisible();
    fireEvent.click(screen.getByRole("checkbox", { name: "Iluminação" }));
    expect(
      screen.getByText("Nenhuma ocorrência corresponde aos filtros."),
    ).toBeVisible();
  });

  it("orienta a correção de um período invertido", () => {
    render(<OccurrenceList occurrences={occurrences} />);
    fireEvent.change(screen.getByLabelText("Data inicial"), {
      target: { value: "2026-11-30" },
    });
    fireEvent.change(screen.getByLabelText("Data final"), {
      target: { value: "2026-11-29" },
    });
    expect(screen.getByRole("alert")).toHaveTextContent(
      "A data final deve ser igual ou posterior à data inicial.",
    );
    expect(screen.queryByRole("list")).not.toBeInTheDocument();
  });
});
