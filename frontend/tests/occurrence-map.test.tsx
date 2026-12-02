import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import MapPage from "@/app/mapa/page";

vi.mock("@/features/conta/data", () => ({
  readSession: () => Promise.resolve(null),
}));

vi.mock("next/script", () => ({
  default: ({
    src,
    onReady,
    onError,
  }: {
    src: string;
    onReady: () => void;
    onError: () => void;
  }) => (
    <>
      <button type="button" data-src={src} onClick={onReady}>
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
  expect(screen.getByRole("alert")).toHaveTextContent(
    "Configure a chave do Google Maps",
  );
  expect(screen.queryByRole("button", { name: "Simular SDK" })).not.toBeInTheDocument();
});

it("carrega o SDK, enquadra as ocorrências e abre os detalhes do marcador", async () => {
  vi.stubEnv("NEXT_PUBLIC_GOOGLE_MAPS_API_KEY", "chave-de-teste");
  const fetch = vi.fn<typeof globalThis.fetch>().mockResolvedValue(
    Response.json([
      {
        id: 1,
        tipo: "Calçada",
        descricao: "Piso danificado",
        autor_nome: "Ana Silva",
        latitude: -15.8,
        longitude: -47.9,
        criada_em: "2026-11-29T12:00:00Z",
      },
      {
        id: 2,
        tipo: "Iluminação",
        latitude: -15.9,
        longitude: -47.8,
        criada_em: "2026-11-28T12:00:00Z",
      },
    ]),
  );
  vi.stubGlobal("fetch", (url: string, options: RequestInit) =>
    url.endsWith("/regioes")
      ? Promise.resolve(
          Response.json([
            {
              id: 1,
              nome: "Plano Piloto",
              lat_min: -16,
              lat_max: -15,
              lon_min: -48,
              lon_max: -47,
            },
          ]),
        )
      : fetch(url, options),
  );
  const setMap = vi.fn();
  const Polygon = vi.fn(function () {
    return { setMap };
  });
  const Polyline = vi.fn(function () {
    return { setMap };
  });
  const fitBounds = vi.fn();
  const Map = vi.fn(function () {
    return { fitBounds };
  });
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
                Polygon,
                Polyline,
                InfoWindow: function () {
                  return { open, setContent, close: vi.fn() };
                },
              }
            : name === "core"
              ? { ColorScheme: { DARK: "DARK" } }
              : { AdvancedMarkerElement },
        ),
    },
  });

  const { unmount } = render(await MapPage());
  const sdk = screen.getByRole("button", { name: "Simular SDK" });
  expect(sdk.getAttribute("data-src")).toContain("key=chave-de-teste");
  fireEvent.click(sdk);

  await waitFor(() =>
    expect(Map).toHaveBeenCalledWith(
      expect.any(HTMLElement),
      expect.objectContaining({ mapId: "DEMO_MAP_ID", colorScheme: "DARK" }),
    ),
  );
  // Os marcadores só são criados no efeito que roda após o mapa ser montado.
  await waitFor(() => expect(AdvancedMarkerElement).toHaveBeenCalledTimes(3));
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
  expect(AdvancedMarkerElement).toHaveBeenCalledTimes(3);
  expect(AdvancedMarkerElement).toHaveBeenCalledWith(
    expect.objectContaining({
      title: "Plano Piloto",
      position: { lat: -15.5, lng: -47.5 },
      gmpClickable: false,
    }),
  );
  expect(Polygon).toHaveBeenCalledWith(
    expect.objectContaining({ fillOpacity: 0.13, clickable: false }),
  );
  expect(Polyline).toHaveBeenCalledWith(
    expect.objectContaining({
      clickable: false,
      path: [
        { lat: -16, lng: -48 },
        { lat: -16, lng: -47 },
        { lat: -15, lng: -47 },
        { lat: -15, lng: -48 },
        { lat: -16, lng: -48 },
      ],
    }),
  );
  expect(fitBounds).toHaveBeenCalledWith(
    { north: -15.8, south: -15.9, east: -47.8, west: -47.9 },
    48,
  );
  addEventListener.mock.calls[0][1]();
  expect(setContent.mock.calls[0][0]).toHaveTextContent("Piso danificado");
  expect(setContent.mock.calls[0][0]).toHaveTextContent("Autor: Ana Silva");
  expect(open).toHaveBeenCalledOnce();
  expect(screen.queryByRole("status")).not.toBeInTheDocument();
  unmount();
  expect(setMap.mock.calls).toEqual([[null], [null]]);
  expect(screen.queryByRole("button", { name: "Adicionar ocorrência" })).toBeNull();
});

it("informa falha no carregamento do SDK", async () => {
  vi.stubEnv("NEXT_PUBLIC_GOOGLE_MAPS_API_KEY", "chave-de-teste");
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue({ ok: true, json: () => Promise.resolve([]) }),
  );
  render(await MapPage());
  expect(screen.getByText("Nenhuma ocorrência registrada até agora.")).toBeVisible();
  fireEvent.click(screen.getByRole("button", { name: "Simular falha" }));
  expect(screen.getByRole("alert")).toHaveTextContent(
    "Não foi possível carregar o Google Maps.",
  );
});

it("informa falhas de autenticação do Google e de consulta ao backend", async () => {
  vi.stubEnv("NEXT_PUBLIC_GOOGLE_MAPS_API_KEY", "chave-de-teste");
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue({ ok: false }));
  const previous = vi.fn();
  vi.stubGlobal("gm_authFailure", previous);
  const host = window as Window & { gm_authFailure?: () => void };
  const { unmount } = render(await MapPage());
  expect(screen.getByRole("alert")).toHaveTextContent(
    "Não foi possível carregar as ocorrências do mapa.",
  );
  act(() => host.gm_authFailure?.());
  expect(previous).toHaveBeenCalledOnce();
  expect(screen.getByText("Não foi possível carregar o Google Maps.")).toBeVisible();
  unmount();
  expect(host.gm_authFailure).toBe(previous);
});
