import { OccurrenceList } from "@/features/ocorrencias/components/occurrence-list";
import { loadOccurrences } from "@/features/ocorrencias/load-occurrences";

export default async function OccurrencesPage() {
  return <OccurrenceList occurrences={await loadOccurrences()} />;
}
