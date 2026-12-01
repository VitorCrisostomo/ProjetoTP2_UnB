"use client";

import { useEffect } from "react";
import type { Position } from "@/lib/types";

/** Tipagem mínima do SDK do Google Maps usada pelo projeto. */
export type Listener = { remove(): void };
export type MapPointerEvent = { latLng: { toJSON(): Position } | null };

export type ClickableMap = {
  addListener(event: "click", handler: (event: MapPointerEvent) => void): Listener;
};
export type GoogleMap = ClickableMap & {
  addListener(event: "mousemove", handler: (event: MapPointerEvent) => void): Listener;
  fitBounds(bounds: Bounds, padding: number): void;
};
export type Bounds = { north: number; south: number; east: number; west: number };
export type Marker = {
  map: GoogleMap | null;
  addEventListener(event: "gmp-click", listener: () => void): void;
};
export type Overlay = { setMap(map: GoogleMap | null): void };
export type ShapeOptions = {
  map: GoogleMap;
  clickable: boolean;
  strokeOpacity: number;
};
export type InfoWindow = {
  setContent(content: HTMLElement): void;
  open(options: { map: GoogleMap; anchor: Marker }): void;
  close(): void;
};
export type MapsLibraries = {
  Map: new (
    element: HTMLElement,
    options: { center: Position; zoom: number; mapId: string; colorScheme: "DARK" },
  ) => GoogleMap;
  Polygon: new (
    options: ShapeOptions & {
      paths: Position[];
      fillColor: string;
      fillOpacity: number;
    },
  ) => Overlay;
  Polyline: new (
    options: ShapeOptions & { path: Position[]; icons: object[] },
  ) => Overlay;
  InfoWindow: new () => InfoWindow;
  AdvancedMarkerElement: new (options: {
    map: GoogleMap;
    position: Position;
    title: string;
    gmpClickable: boolean;
    content?: HTMLElement;
    anchorTop?: string;
    zIndex?: number;
  }) => Marker;
  ColorScheme: { DARK: "DARK" };
};
export type MapsWindow = Window & {
  google?: { maps: { importLibrary(name: string): Promise<object> } };
  gm_authFailure?: () => void;
};

export const mapsWindow = () => window as MapsWindow;

/** Carrega as bibliotecas `maps`, `marker` e `core` do SDK já incluído na página. */
export async function importMaps(): Promise<MapsLibraries> {
  const sdk = mapsWindow().google?.maps;
  if (!sdk) throw new Error("SDK do Google Maps indisponível");
  const libraries = await Promise.all(
    ["maps", "marker", "core"].map((name) => sdk.importLibrary(name)),
  );
  return Object.assign({}, ...libraries) as MapsLibraries;
}

/** Menor retângulo que contém todos os pontos. */
export function boundsOf(points: Position[]): Bounds {
  return {
    north: Math.max(...points.map(({ lat }) => lat)),
    south: Math.min(...points.map(({ lat }) => lat)),
    east: Math.max(...points.map(({ lng }) => lng)),
    west: Math.min(...points.map(({ lng }) => lng)),
  };
}

/** Repassa os cliques no mapa para `onClick` enquanto ele não for null. */
export function useMapClick(
  map: ClickableMap | null,
  onClick: ((point: Position) => void) | null,
) {
  useEffect(() => {
    if (!map || !onClick) return;
    const listener = map.addListener("click", ({ latLng }) => {
      if (latLng) onClick(latLng.toJSON());
    });
    return () => listener.remove();
  }, [map, onClick]);
}
