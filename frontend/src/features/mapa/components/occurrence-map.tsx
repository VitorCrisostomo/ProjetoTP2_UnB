"use client";

import { OccurrenceDeleteDialog } from "@/features/ocorrencias/components/occurrence-delete-dialog";
import { RegionEditor } from "@/features/administracao/region-editor";
import Script from "next/script";
import { markerVotes } from "./marker-votes";
import {
  OccurrenceCreator,
  type SelectableMap,
} from "@/features/ocorrencias/components/occurrence-creator";
import type { OccurrenceType } from "@/features/ocorrencias/create-occurrence";
import { useEffect, useRef, useState } from "react";
import type { Occurrence } from "@/features/ocorrencias/components/occurrence-list";

import type { Region } from "../load-regions";

const regionColors = ["#c4b5fd", "#67e8f9", "#6ee7b7", "#fda4af", "#fcd34d", "#93c5fd"];

type Position = { lat: number; lng: number };
type MapInstance = SelectableMap & {
  addListener(
    event: "mousemove",
    handler: (event: { latLng: { toJSON(): Position } | null }) => void,
  ): { remove(): void };
  fitBounds(bounds: object, padding: number): void;
};
type MarkerInstance = {
  map: MapInstance | null;
  addEventListener(event: "gmp-click", listener: () => void): void;
};
type Overlay = { setMap(map: MapInstance | null): void };
type ShapeOptions = { map: MapInstance; clickable: boolean; strokeOpacity: number };
type MapsSdk = {
  importLibrary(name: "core"): Promise<{ ColorScheme: { DARK: "DARK" } }>;
  importLibrary(name: "maps"): Promise<{
    Map: new (
      element: HTMLElement,
      options: { center: Position; zoom: number; mapId: string; colorScheme: "DARK" },
    ) => MapInstance;
    Polygon: new (
      options: ShapeOptions & {
        paths: Position[];
        fillColor: string;
        fillOpacity: number;
      },
    ) => Overlay;
    Polyline: new (
      options: ShapeOptions & {
        path: Position[];
        icons: {
          icon: {
            path: string;
            scale: number;
            strokeColor: string;
            strokeOpacity: number;
            strokeWeight: number;
          };
          offset: string;
          repeat: string;
        }[];
      },
    ) => Overlay;
    InfoWindow: new () => {
      setContent(content: HTMLElement): void;
      open(options: { map: MapInstance; anchor: MarkerInstance }): void;
      close(): void;
    };
  }>;
  importLibrary(name: "marker"): Promise<{
    AdvancedMarkerElement: new (options: {
      map: MapInstance;
      position: Position;
      title: string;
      gmpClickable: boolean;
      content?: HTMLElement;
      anchorTop?: string;
      zIndex?: number;
    }) => MarkerInstance;
  }>;
};
const mapsWindow = () =>
  window as Window & {
    google?: { maps: MapsSdk };
    gm_authFailure?: () => void;
  };

const dateFormatter = new Intl.DateTimeFormat("pt-BR", {
  dateStyle: "short",
  timeZone: "America/Sao_Paulo",
});

export function OccurrenceMap({
  apiKey,
  occurrences,
  regions,
  canDelete = false,
  fitRegions = false,
  manageRegions = false,
  types,
}: {
  apiKey: string;
  occurrences: Occurrence[];
  regions: Region[];
  canDelete?: boolean;
  fitRegions?: boolean;
  manageRegions?: boolean;
  types?: OccurrenceType[] | null;
}) {
  const container = useRef<HTMLDivElement>(null);
  const [mapInstance, setMapInstance] = useState<MapInstance | null>(null);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [deleting, setDeleting] = useState<Occurrence | null>(null);
  const [deletingRegion, setDeletingRegion] = useState<Region | null>(null);
  const [sdkReady, setSdkReady] = useState(false);

  useEffect(() => {
    const host = mapsWindow();
    const previous = host.gm_authFailure;
    const reportFailure = () => {
      setStatus("error");
      previous?.();
    };
    host.gm_authFailure = reportFailure;
    return () => {
      if (host.gm_authFailure === reportFailure) host.gm_authFailure = previous;
    };
  }, []);

  useEffect(() => {
    const element = container.current;
    if (!sdkReady || !element) return;

    let active = true;
    let dispose = () => {};
    async function initialize(node: HTMLDivElement) {
      const sdk = mapsWindow().google?.maps;
      if (!sdk) throw new Error("SDK indisponível");
      const [
        { Map, InfoWindow, Polygon, Polyline },
        { AdvancedMarkerElement },
        { ColorScheme },
      ] = await Promise.all([
        sdk.importLibrary("maps"),
        sdk.importLibrary("marker"),
        sdk.importLibrary("core"),
      ]);
      if (!active) return;

      const positions = occurrences.map(({ latitude, longitude }) => ({
        lat: latitude,
        lng: longitude,
      }));
      const map = new Map(node, {
        center: positions[0] ?? { lat: -15.7942, lng: -47.8822 },
        zoom: 12,
        mapId: "DEMO_MAP_ID",
        colorScheme: ColorScheme.DARK,
      });
      const details = new InfoWindow();
      setMapInstance(map);
      const markers: MarkerInstance[] = [];
      const overlays: Overlay[] = [];
      const controls: { region: Region; button: HTMLButtonElement }[] = [];
      const hover = manageRegions
        ? map.addListener("mousemove", ({ latLng }) => {
            const point = latLng?.toJSON();
            for (const { region, button } of controls) {
              button.classList.toggle(
                "region-hover",
                Boolean(
                  point &&
                  point.lat >= region.lat_min &&
                  point.lat <= region.lat_max &&
                  point.lng >= region.lon_min &&
                  point.lng <= region.lon_max,
                ),
              );
            }
          })
        : null;
      dispose = () => {
        hover?.remove();
        for (const overlay of overlays) overlay.setMap(null);
        details.close();
        for (const marker of markers) marker.map = null;
        node.replaceChildren();
      };

      for (const [index, region] of regions.entries()) {
        const color = regionColors[(index * 5 + regions[0].id) % regionColors.length];
        const label = document.createElement("span");
        label.className = "region-label";
        label.style.borderColor = color;
        label.textContent = region.nome;
        markers.push(
          new AdvancedMarkerElement({
            map,
            position: {
              lat: (region.lat_min + region.lat_max) / 2,
              lng: (region.lon_min + region.lon_max) / 2,
            },
            content: label,
            anchorTop: "-50%",
            title: region.nome,
            gmpClickable: false,
            zIndex: -1,
          }),
        );
        if (manageRegions) {
          const button = document.createElement("button");
          button.type = "button";
          button.textContent = "×";
          button.className = "region-remove";
          button.setAttribute("aria-label", `Excluir região ${region.nome}`);
          button.addEventListener("click", (event) => {
            event.stopPropagation();
            setDeletingRegion(region);
          });
          controls.push({ region, button });
          markers.push(
            new AdvancedMarkerElement({
              map,
              position: { lat: region.lat_max, lng: region.lon_max },
              content: button,
              anchorTop: "-50%",
              title: `Excluir ${region.nome}`,
              gmpClickable: false,
              zIndex: 2,
            }),
          );
        }
        const southwest = { lat: region.lat_min, lng: region.lon_min };
        const path = [
          southwest,
          { lat: region.lat_min, lng: region.lon_max },
          { lat: region.lat_max, lng: region.lon_max },
          { lat: region.lat_max, lng: region.lon_min },
        ];
        const options = { map, clickable: false, strokeOpacity: 0 };
        overlays.push(
          new Polygon({ ...options, paths: path, fillColor: color, fillOpacity: 0.13 }),
        );
        overlays.push(
          new Polyline({
            ...options,
            path: [...path, southwest],
            icons: [
              {
                icon: {
                  path: "M 0,-0.5 0,0.5",
                  scale: 2,
                  strokeColor: color,
                  strokeOpacity: 0.95,
                  strokeWeight: 3,
                },
                offset: "0",
                repeat: "8px",
              },
            ],
          }),
        );
      }

      for (const [index, occurrence] of occurrences.entries()) {
        const marker = new AdvancedMarkerElement({
          map,
          position: positions[index],
          title: occurrence.tipo,
          gmpClickable: true,
        });
        markers.push(marker);
        marker.addEventListener("gmp-click", () => {
          const content = document.createElement("article");
          content.className = "marker-details";
          const title = document.createElement("h2");
          title.textContent = occurrence.tipo;
          const description = document.createElement("p");
          description.textContent = occurrence.descricao ?? "";
          const date = document.createElement("time");
          date.dateTime = occurrence.criada_em;
          date.textContent = dateFormatter.format(new Date(occurrence.criada_em));
          content.append(title);
          if (description.textContent) content.append(description);
          const author = document.createElement("p");
          author.textContent = `Autor: ${occurrence.autor_nome ?? "Nome não disponível"}`;
          content.append(author, date, markerVotes(occurrence.id));
          if (canDelete) {
            const remove = document.createElement("button");
            remove.type = "button";
            remove.className = "occurrence-delete";
            remove.textContent = "Excluir";
            remove.addEventListener("click", () => setDeleting(occurrence));
            content.append(remove);
          }
          details.setContent(content);
          details.open({ map, anchor: marker });
        });
      }
      if (fitRegions && regions.length > 0) {
        map.fitBounds(
          {
            north: Math.max(...regions.map((region) => region.lat_max)),
            south: Math.min(...regions.map((region) => region.lat_min)),
            east: Math.max(...regions.map((region) => region.lon_max)),
            west: Math.min(...regions.map((region) => region.lon_min)),
          },
          48,
        );
      } else if (positions.length > 1) {
        map.fitBounds(
          positions.reduce(
            (bounds, { lat, lng }) => ({
              north: Math.max(bounds.north, lat),
              south: Math.min(bounds.south, lat),
              east: Math.max(bounds.east, lng),
              west: Math.min(bounds.west, lng),
            }),
            { north: -90, south: 90, east: -180, west: 180 },
          ),
          48,
        );
      }
      setStatus((current) => (current === "error" ? current : "ready"));
    }

    void initialize(element).catch(() => {
      if (active) setStatus("error");
    });
    return () => {
      active = false;
      dispose();
    };
  }, [sdkReady, occurrences, regions, canDelete, fitRegions, manageRegions]);

  return (
    <>
      {manageRegions && status === "ready" && mapInstance && (
        <RegionEditor
          map={mapInstance}
          deleting={deletingRegion}
          clearDeletion={() => setDeletingRegion(null)}
        />
      )}
      {canDelete && deleting && (
        <OccurrenceDeleteDialog
          occurrence={deleting}
          onClose={() => setDeleting(null)}
        />
      )}
      <Script
        src={`https://maps.googleapis.com/maps/api/js?key=${encodeURIComponent(apiKey)}&v=weekly&language=pt-BR`}
        onReady={() => setSdkReady(true)}
        onError={() => setStatus("error")}
      />
      {status === "loading" && <p role="status">Carregando mapa…</p>}
      {status === "ready" && mapInstance && types !== undefined && (
        <OccurrenceCreator map={mapInstance} types={types} />
      )}
      {status === "error" && (
        <p className="state-message" role="alert">
          Não foi possível carregar o Google Maps.
        </p>
      )}
      <div
        ref={container}
        className="occurrence-map"
        role="region"
        aria-label="Google Maps"
        hidden={status === "error"}
      />
    </>
  );
}
