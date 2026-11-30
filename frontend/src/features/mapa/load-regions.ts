import { backendUrl } from "@/lib/api/backend";

export type Region = {
  id: number;
  nome: string;
  lat_min: number;
  lat_max: number;
  lon_min: number;
  lon_max: number;
};

export async function loadRegions(): Promise<Region[] | null> {
  try {
    const response = await fetch(backendUrl("/regioes"), { cache: "no-store" });
    if (response.ok) {
      const data: unknown = await response.json();
      if (Array.isArray(data))
        return (data as Region[]).filter((region) =>
          [region.lat_min, region.lat_max, region.lon_min, region.lon_max].every(
            Number.isFinite,
          ),
        );
    }
  } catch {
    // Keep occurrence markers available if regions cannot be loaded.
  }
  return null;
}
