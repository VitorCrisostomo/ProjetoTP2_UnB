import { occurrenceVotes } from "@/features/ocorrencias/vote-actions";

export function markerVotes(id: number) {
  const section = document.createElement("div");
  section.className = "marker-votes";
  const status = document.createElement("p");
  status.setAttribute("role", "status");
  const positive = document.createElement("button");
  const negative = document.createElement("button");
  positive.type = negative.type = "button";
  positive.textContent = "Upvote";
  negative.textContent = "Downvote";
  section.append(positive, negative, status);
  let selected: 1 | -1 | null = null;
  let enabled = false;

  async function update(vote?: 1 | -1) {
    positive.disabled = negative.disabled = true;
    status.textContent = "Carregando votos…";
    try {
      const result = await occurrenceVotes(id, vote === selected ? null : vote);
      if (!result) throw new Error("Votos indisponíveis");
      selected = result.meu_voto;
      enabled = result.pode_votar;
      positive.textContent = `↑ Upvote (${result.upvotes})`;
      negative.textContent = `↓ Downvote (${result.downvotes})`;
      positive.setAttribute("aria-pressed", String(selected === 1));
      negative.setAttribute("aria-pressed", String(selected === -1));
      status.textContent = enabled ? "" : "Votação indisponível para esta sessão.";
    } catch {
      status.textContent = "Não foi possível consultar ou registrar o voto.";
    } finally {
      positive.disabled = negative.disabled = !enabled;
    }
  }

  positive.addEventListener("click", () => void update(1));
  negative.addEventListener("click", () => void update(-1));
  void update();
  return section;
}
