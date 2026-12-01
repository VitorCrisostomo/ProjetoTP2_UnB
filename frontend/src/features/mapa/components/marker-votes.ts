import { occurrenceVotes } from "@/features/ocorrencias/actions";
import type { Vote } from "@/lib/types";

/** Botões de voto (HU12) montados no balão do marcador, fora da árvore React. */
export function markerVotes(id: number) {
  const section = document.createElement("div");
  section.className = "marker-votes";
  const status = document.createElement("p");
  status.setAttribute("role", "status");
  const up = document.createElement("button");
  const down = document.createElement("button");
  up.type = down.type = "button";
  up.textContent = "Upvote";
  down.textContent = "Downvote";
  section.append(up, down, status);
  let selected: Vote = null;
  let enabled = false;

  async function update(vote?: 1 | -1) {
    up.disabled = down.disabled = true;
    status.textContent = "Carregando votos…";
    const result = await occurrenceVotes(id, vote === selected ? null : vote).catch(
      () => null,
    );
    if (result) {
      selected = result.meu_voto;
      enabled = result.pode_votar;
      up.textContent = `↑ Upvote (${result.upvotes})`;
      down.textContent = `↓ Downvote (${result.downvotes})`;
      up.setAttribute("aria-pressed", String(selected === 1));
      down.setAttribute("aria-pressed", String(selected === -1));
    }
    status.textContent = !result
      ? "Não foi possível consultar ou registrar o voto."
      : enabled
        ? ""
        : "Votação indisponível para esta sessão.";
    up.disabled = down.disabled = !enabled;
  }

  up.addEventListener("click", () => void update(1));
  down.addEventListener("click", () => void update(-1));
  void update();
  return section;
}
