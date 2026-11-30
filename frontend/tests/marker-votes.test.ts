import { fireEvent, waitFor, within } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { markerVotes } from "@/features/mapa/components/marker-votes";

vi.mock("next/headers", () => ({
  cookies: () => Promise.resolve({ get: () => ({ value: "teste" }) }),
}));

it("exibe o voto salvo, permite trocar e clicar novamente para retirar", async () => {
  const summary = (value: 1 | -1 | null) =>
    Response.json({
      upvotes: Number(value === 1),
      downvotes: Number(value === -1),
      meu_voto: value,
      pode_votar: true,
    });
  const fetchMock = vi
    .fn<typeof fetch>()
    .mockResolvedValueOnce(summary(1))
    .mockResolvedValueOnce(new Response(null, { status: 201 }))
    .mockResolvedValueOnce(summary(-1))
    .mockResolvedValueOnce(new Response(null, { status: 200 }))
    .mockResolvedValueOnce(summary(null));
  vi.stubGlobal("fetch", fetchMock);
  try {
    const panel = within(markerVotes(1));
    await waitFor(() =>
      expect(panel.getByRole("button", { name: /upvote/i })).toHaveAttribute(
        "aria-pressed",
        "true",
      ),
    );
    fireEvent.click(panel.getByRole("button", { name: /downvote/i }));
    await waitFor(() =>
      expect(panel.getByRole("button", { name: /downvote/i })).toHaveAttribute(
        "aria-pressed",
        "true",
      ),
    );
    fireEvent.click(panel.getByRole("button", { name: /downvote/i }));
    await waitFor(() =>
      expect(panel.getByRole("button", { name: /downvote/i })).toHaveAttribute(
        "aria-pressed",
        "false",
      ),
    );
    expect(fetchMock.mock.calls[1][1]).toMatchObject({
      method: "POST",
      body: '{"valor":-1}',
    });
    expect(fetchMock.mock.calls[3][1]).toMatchObject({ method: "DELETE" });
  } finally {
    vi.unstubAllGlobals();
  }
});
