import { followOccurrence } from "@/features/ocorrencias/actions";

const labels = (following: boolean) =>
  following ? "Deixar de acompanhar" : "Acompanhar";

/**
 * Botão de acompanhar (HU16) montado no balão do marcador, fora da árvore
 * React. `onChange` recebe o estado confirmado pelo backend, para o mapa
 * lembrar dele ao reabrir o balão.
 */
export function markerFollow(
  id: number,
  following: boolean,
  onChange: (following: boolean) => void,
) {
  const section = document.createElement("div");
  section.className = "marker-follow";
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = labels(following);
  const status = document.createElement("p");
  status.setAttribute("role", "status");
  section.append(button, status);

  async function toggle() {
    button.disabled = true;
    status.textContent = "";
    const result = await followOccurrence(id, following ? "deixar" : "acompanhar", {
      revalidate: false,
    }).catch(() => ({
      error: "Não foi possível alterar o acompanhamento.",
      following: undefined,
      message: undefined,
    }));
    if (result.following !== undefined) {
      following = result.following;
      button.textContent = labels(following);
      onChange(following);
    }
    status.textContent = result.error ?? result.message ?? "";
    button.disabled = false;
  }

  button.addEventListener("click", () => void toggle());
  return section;
}
