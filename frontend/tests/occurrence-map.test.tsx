import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import MapPage from "@/app/mapa/page";

vi.mock("next/script", () => ({
  default: ({
    src,
    onReady,
    onError,
  }: {
    src: string;
    onReady: () => Promise<void>;
    onError: () => void;
  }) => (
    <>
      <button type="button" data-src={src} onClick={() => void onReady()}>
        Simular SDK
      </button>
      <button type="button" onClick={onError}>
        Simular falha
      </button>
    </>
  ),
}));

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

it("orienta a configuração quando a chave está ausente", async () => {
  vi.stubEnv("NEXT_PUBLIC_GOOGLE_MAPS_API_KEY", "");
  render(await MapPage());
  expect(screen.getByRole("heading", { name: "Mapa de ocorrências" })).toBeVisible();
  expect(screen.getByRole("link", { name: "Lista" })).toHaveAttribute("href", "/");
  expect(screen.getByRole("alert")).toHaveTextContent(
    "Configure a chave do Google Maps",
  );
  expect(screen.queryByRole("button", { name: "Simular SDK" })).not.toBeInTheDocument();
});

it("carrega o SDK e posiciona um marcador com os dados do backend", async () => {
  vi.stubEnv("NEXT_PUBLIC_GOOGLE_MAPS_API_KEY", "chave-de-teste");
  const fetch = vi.fn().mockResolvedValue({
    ok: true,
    json: () =>
      Promise.resolve([
        {
          id: 1,
          tipo: "Calçada",
          descricao: "Piso danificado",
          latitude: -15.8,
          longitude: -47.9,
          criada_em: "2026-11-29T12:00:00Z",
        },
      ]),
  });
  vi.stubGlobal("fetch", fetch);
  const Map = vi.fn(function () {});
  const open = vi.fn();
  const setContent = vi.fn();
  const addEventListener = vi.fn<(event: string, listener: () => void) => void>();
  const AdvancedMarkerElement = vi.fn(function () {
    return { addEventListener };
  });
  vi.stubGlobal("google", {
    maps: {
      importLibrary: (name: string) =>
        Promise.resolve(
          name === "maps"
            ? {
                Map,
                InfoWindow: function () {
                  return { open, setContent };
                },
              }
            : { AdvancedMarkerElement },
        ),
    },
  });

  render(await MapPage());
  const sdk = screen.getByRole("button", { name: "Simular SDK" });
  expect(sdk.getAttribute("data-src")).toContain("key=chave-de-teste");
  fireEvent.click(sdk);

  await waitFor(() =>
    expect(Map).toHaveBeenCalledWith(
      expect.any(HTMLElement),
      expect.objectContaining({ mapId: "DEMO_MAP_ID" }),
    ),
  );
  expect(fetch).toHaveBeenCalledWith(expect.stringMatching(/\/ocorrencias$/), {
    cache: "no-store",
  });
  expect(AdvancedMarkerElement).toHaveBeenCalledWith(
    expect.objectContaining({
      position: { lat: -15.8, lng: -47.9 },
      title: "Calçada",
      gmpClickable: true,
    }),
  );
  addEventListener.mock.calls[0][1]();
  expect(setContent.mock.calls[0][0]).toHaveTextContent("Piso danificado");
  expect(open).toHaveBeenCalledOnce();
  expect(screen.queryByRole("status")).not.toBeInTheDocument();
});

it("informa falha no carregamento do SDK", async () => {
  vi.stubEnv("NEXT_PUBLIC_GOOGLE_MAPS_API_KEY", "chave-de-teste");
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue({ ok: true, json: () => Promise.resolve([]) }),
  );
  render(await MapPage());
  fireEvent.click(screen.getByRole("button", { name: "Simular falha" }));
  expect(screen.getByRole("alert")).toHaveTextContent(
    "Não foi possível carregar o Google Maps.",
  );
});
