import { getList } from "@/lib/api";
import type { Region } from "@/lib/types";

/** Regiões permitidas para registro (HU18). */
export const loadRegions = () => getList<Region>("/regioes");
