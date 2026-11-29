import { fireEvent, render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { OccurrenceList } from "@/features/ocorrencias/components/occurrence-list";

const occurrences = [
  { id: 1, tipo: "Iluminação", criada_em: "2026-11-29T02:59:59Z" },
  { id: 2, tipo: "Calçada", criada_em: "2026-11-29T03:00:00Z" },
  { id: 3, tipo: "Resíduos", criada_em: "2026-11-30T03:00:00Z" },
].map((occurrence) => ({ ...occurrence, latitude: -15.8, longitude: -47.9 }));

describe("filtros de ocorrências", () => {
  it("limita a lista ao painel e busca por tipo ou descrição sem exigir acentos", () => {
    render(
      <OccurrenceList
        occurrences={[
          { ...occurrences[0], descricao: "Lâmpada apagada" },
          ...occurrences.slice(1),
        ]}
      />,
    );
    const panel = screen.getByRole("region", { name: "Resultados de ocorrências" });
    const search = screen.getByRole("searchbox", { name: "Buscar ocorrências" });
    expect(panel).toHaveAttribute("tabindex", "0");
    expect(panel).not.toContainElement(search);
    fireEvent.change(search, { target: { value: "lampada" } });
    expect(within(panel).getAllByRole("listitem")).toHaveLength(1);
    expect(within(panel).getByRole("heading", { name: "Iluminação" })).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "Limpar filtros" }));
    expect(search).toHaveValue("");
    expect(within(panel).getAllByRole("listitem")).toHaveLength(3);
  });

  it("navega pelos meses e restaura a visualização de todo o período", () => {
    render(
      <OccurrenceList
        occurrences={[
          ...occurrences,
          { ...occurrences[0], id: 4, criada_em: "2026-10-31T02:00:00Z" },
        ]}
      />,
    );
    fireEvent.click(screen.getByRole("button", { name: "Por mês" }));
    expect(screen.getByText("novembro de 2026")).toBeVisible();
    expect(screen.getAllByRole("listitem")).toHaveLength(3);
    fireEvent.click(screen.getByRole("button", { name: "Mês anterior" }));
    expect(screen.getByText("outubro de 2026")).toBeVisible();
    expect(screen.getAllByRole("listitem")).toHaveLength(1);
    fireEvent.click(screen.getByRole("button", { name: "Próximo mês" }));
    expect(screen.getAllByRole("listitem")).toHaveLength(3);
    fireEvent.click(screen.getByRole("button", { name: "Todo o período" }));
    expect(screen.getAllByRole("listitem")).toHaveLength(4);
  });

  it("combina tipos selecionados e restaura a lista ao limpar", () => {
    render(<OccurrenceList occurrences={occurrences} />);
    fireEvent.click(screen.getByText("Todos os tipos"));
    fireEvent.click(screen.getByRole("checkbox", { name: "Iluminação" }));
    fireEvent.click(screen.getByRole("checkbox", { name: "Resíduos" }));
    expect(screen.getAllByRole("listitem")).toHaveLength(2);
    expect(screen.queryByRole("heading", { name: "Calçada" })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Limpar filtros" }));
    expect(screen.getAllByRole("listitem")).toHaveLength(3);
    expect(screen.getByLabelText("Iluminação")).not.toBeChecked();
  });

  it("combina o período inclusivo de Brasília com o tipo", () => {
    render(<OccurrenceList occurrences={occurrences} />);
    fireEvent.click(screen.getByText("Datas"));
    for (const label of ["Data inicial", "Data final"]) {
      fireEvent.change(screen.getByLabelText(label), {
        target: { value: "2026-11-29" },
      });
    }
    expect(screen.getAllByRole("listitem")).toHaveLength(1);
    expect(screen.getByRole("heading", { name: "Calçada" })).toBeVisible();
    fireEvent.click(screen.getByText("Todos os tipos"));
    fireEvent.click(screen.getByRole("checkbox", { name: "Iluminação" }));
    expect(
      screen.getByText("Nenhuma ocorrência corresponde aos filtros."),
    ).toBeVisible();
  });

  it("orienta a correção de um período invertido", () => {
    render(<OccurrenceList occurrences={occurrences} />);
    fireEvent.click(screen.getByText("Datas"));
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
