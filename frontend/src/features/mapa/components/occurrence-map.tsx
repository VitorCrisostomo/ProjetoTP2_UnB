"use client";

import Script from "next/script";
import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { RegionEditor } from "@/features/administracao/components/region-editor";
import { OccurrenceDeleteDialog } from "@/features/ocorrencias/components/occurrence-delete-dialog";
import {
  filterOccurrences,
  noFilters,
  OccurrenceFilters,
} from "@/features/ocorrencias/components/occurrence-filters";
import { formatDate } from "@/lib/format";
import type { Occurrence, OccurrenceType, Region } from "@/lib/types";
import {
  boundsOf,
  importMaps,
  mapsWindow,
  type GoogleMap,
  type InfoWindow,
  type MapsLibraries,
  type Marker,
  type Overlay,
} from "../google-maps";
import { markerFollow } from "./marker-follow";
import { markerVotes } from "./marker-votes";
import { OccurrenceCreator } from "./occurrence-creator";

const regionColors = ["#ffffff", "#d4d4d4", "#a3a3a3", "#e5e5e5", "#bdbdbd", "#8f8f8f"];
const brasilia = { lat: -15.7942, lng: -47.8822 };

type Loaded = { map: GoogleMap; maps: MapsLibraries; details: InfoWindow };

function element<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  props: Partial<HTMLElementTagNameMap[K]> = {},
) {
  return Object.assign(document.createElement(tag), props);
}

/**
 * Balão de detalhes do marcador (HU08), com votos (HU12), acompanhamento
 * (HU16, se `follow` for informado) e exclusão (HU13).
 */
function markerDetails(
  occurrence: Occurrence,
  onDelete?: () => void,
  follow?: HTMLElement,
) {
  const content = element("article", { className: "marker-details" });
  content.append(element("h2", { textContent: occurrence.tipo }));
  if (occurrence.descricao)
    content.append(element("p", { textContent: occurrence.descricao }));
  content.append(
    element("p", {
      textContent: `Autor: ${occurrence.autor_nome ?? "Nome não disponível"}`,
    }),
    element("time", {
      dateTime: occurrence.criada_em,
      textContent: formatDate(occurrence.criada_em),
    }),
    markerVotes(occurrence.id),
  );
  if (follow) content.append(follow);
  if (onDelete) {
    const remove = element("button", {
      type: "button",
      className: "danger",
      textContent: "Excluir",
    });
    remove.addEventListener("click", onDelete);
    content.append(remove);
  }
  return content;
}

/**
 * Mapa do Google com as regiões permitidas e os marcadores das ocorrências
 * (HU08). Com `followed` (ids acompanhados pela conta `accountId`), o balão
 * das ocorrências de outros autores permite acompanhar (HU16). Com `types`,
 * permite registrar ocorrências (HU05); com
 * `manageRegions`, vira o editor de regiões da administração (HU18). Os
 * `children` aparecem no painel sobreposto, junto dos filtros.
 */
export function OccurrenceMap({
  apiKey,
  occurrences,
  regions,
  types,
  canModerate = false,
  manageRegions = false,
  accountId,
  followed,
  children,
}: {
  apiKey: string;
  occurrences: Occurrence[];
  regions: Region[];
  types?: OccurrenceType[] | null;
  canModerate?: boolean;
  manageRegions?: boolean;
  accountId?: number;
  followed?: number[];
  children?: ReactNode;
}) {
  const container = useRef<HTMLDivElement>(null);
  const [sdkReady, setSdkReady] = useState(false);
  const [loaded, setLoaded] = useState<Loaded | null>(null);
  const [failed, setFailed] = useState(false);
  const [filters, setFilters] = useState(noFilters);
  const [deleting, setDeleting] = useState<Occurrence | null>(null);
  const [deletingRegion, setDeletingRegion] = useState<Region | null>(null);
  // Acompanhadas: atualizado pelo balão sem recarregar a página.
  const following = useRef(new Set(followed));
  const canFollow = followed !== undefined && accountId !== undefined;
  const visible = useMemo(
    () => filterOccurrences(occurrences, filters),
    [occurrences, filters],
  );

  // Falha de autenticação da chave, avisada pelo SDK em window.gm_authFailure.
  useEffect(() => {
    const host = mapsWindow();
    const previous = host.gm_authFailure;
    const report = () => {
      setFailed(true);
      previous?.();
    };
    host.gm_authFailure = report;
    return () => {
      if (host.gm_authFailure === report) host.gm_authFailure = previous;
    };
  }, []);

  // Cria o mapa quando o script do SDK termina de carregar.
  useEffect(() => {
    const node = container.current;
    if (!sdkReady || !node) return;
    let active = true;
    importMaps()
      .then((maps) => {
        if (!active) return;
        const map = new maps.Map(node, {
          center: brasilia,
          zoom: 12,
          mapId: "DEMO_MAP_ID",
          colorScheme: maps.ColorScheme.DARK,
        });
        setLoaded({ map, maps, details: new maps.InfoWindow() });
      })
      .catch(() => active && setFailed(true));
    return () => {
      active = false;
      node.replaceChildren();
    };
  }, [sdkReady]);

  // Regiões: área colorida, borda tracejada, nome e, na administração, botão de excluir.
  useEffect(() => {
    if (!loaded) return;
    const { map, maps } = loaded;
    const overlays: Overlay[] = [];
    const markers: Marker[] = [];
    const removers: { region: Region; button: HTMLButtonElement }[] = [];
    for (const [index, region] of regions.entries()) {
      const color = regionColors[(index * 5 + regions[0].id) % regionColors.length];
      const corners = [
        { lat: region.lat_min, lng: region.lon_min },
        { lat: region.lat_min, lng: region.lon_max },
        { lat: region.lat_max, lng: region.lon_max },
        { lat: region.lat_max, lng: region.lon_min },
      ];
      const shape = { map, clickable: false, strokeOpacity: 0 };
      overlays.push(
        new maps.Polygon({
          ...shape,
          paths: corners,
          fillColor: color,
          fillOpacity: 0.13,
        }),
        new maps.Polyline({
          ...shape,
          path: [...corners, corners[0]],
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
      const label = element("span", {
        className: "region-label",
        textContent: region.nome,
      });
      label.style.borderColor = color;
      markers.push(
        new maps.AdvancedMarkerElement({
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
        const button = element("button", {
          type: "button",
          className: "region-remove",
          textContent: "×",
        });
        button.setAttribute("aria-label", `Excluir região ${region.nome}`);
        button.addEventListener("click", (event) => {
          event.stopPropagation();
          setDeletingRegion(region);
        });
        removers.push({ region, button });
        markers.push(
          new maps.AdvancedMarkerElement({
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
    }
    // O botão de excluir aparece ao passar o mouse sobre a região.
    const hover = manageRegions
      ? map.addListener("mousemove", ({ latLng }) => {
          const point = latLng?.toJSON();
          for (const { region, button } of removers) {
            const inside =
              !!point &&
              point.lat >= region.lat_min &&
              point.lat <= region.lat_max &&
              point.lng >= region.lon_min &&
              point.lng <= region.lon_max;
            button.classList.toggle("region-hover", inside);
          }
        })
      : null;
    if (manageRegions && regions.length > 0)
      map.fitBounds(
        boundsOf(
          regions.flatMap((r) => [
            { lat: r.lat_min, lng: r.lon_min },
            { lat: r.lat_max, lng: r.lon_max },
          ]),
        ),
        48,
      );
    return () => {
      hover?.remove();
      for (const overlay of overlays) overlay.setMap(null);
      for (const marker of markers) marker.map = null;
    };
  }, [loaded, regions, manageRegions]);

  // Marcadores das ocorrências visíveis com os filtros atuais.
  useEffect(() => {
    if (!loaded) return;
    const { map, maps, details } = loaded;
    const positions = visible.map(({ latitude, longitude }) => ({
      lat: latitude,
      lng: longitude,
    }));
    const markers = visible.map((occurrence, index) => {
      const marker = new maps.AdvancedMarkerElement({
        map,
        position: positions[index],
        title: occurrence.tipo,
        gmpClickable: true,
      });
      marker.addEventListener("gmp-click", () => {
        const onDelete = canModerate ? () => setDeleting(occurrence) : undefined;
        const { id } = occurrence;
        const follow =
          canFollow && occurrence.autor_id !== accountId
            ? markerFollow(id, following.current.has(id), (state) => {
                if (state) following.current.add(id);
                else following.current.delete(id);
              })
            : undefined;
        details.setContent(markerDetails(occurrence, onDelete, follow));
        details.open({ map, anchor: marker });
      });
      return marker;
    });
    if (!manageRegions && positions.length > 1) map.fitBounds(boundsOf(positions), 48);
    return () => {
      details.close();
      for (const marker of markers) marker.map = null;
    };
  }, [loaded, visible, canModerate, manageRegions, canFollow, accountId]);

  return (
    <div className="map-view">
      <Script
        src={`https://maps.googleapis.com/maps/api/js?key=${encodeURIComponent(apiKey)}&v=weekly&language=pt-BR`}
        onReady={() => setSdkReady(true)}
        onError={() => setFailed(true)}
      />
      <div className="map-panel">
        {children}
        {occurrences.length > 0 && (
          <OccurrenceFilters
            occurrences={occurrences}
            value={filters}
            onChange={setFilters}
          />
        )}
        {failed ? (
          <p className="state-message" role="alert">
            Não foi possível carregar o Google Maps.
          </p>
        ) : !loaded ? (
          <p role="status">Carregando mapa…</p>
        ) : manageRegions ? (
          <RegionEditor
            map={loaded.map}
            deleting={deletingRegion}
            clearDeletion={() => setDeletingRegion(null)}
          />
        ) : (
          types !== undefined && <OccurrenceCreator map={loaded.map} types={types} />
        )}
      </div>
      {deleting && (
        <OccurrenceDeleteDialog
          occurrence={deleting}
          onClose={() => setDeleting(null)}
        />
      )}
      <div
        ref={container}
        className="map"
        role="region"
        aria-label="Google Maps"
        hidden={failed}
      />
    </div>
  );
}
