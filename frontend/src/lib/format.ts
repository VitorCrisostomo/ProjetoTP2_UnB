const zone = "America/Sao_Paulo";
const date = new Intl.DateTimeFormat("pt-BR", { dateStyle: "short", timeZone: zone });
const day = new Intl.DateTimeFormat("sv-SE", { dateStyle: "short", timeZone: zone });
const month = new Intl.DateTimeFormat("pt-BR", {
  month: "long",
  year: "numeric",
  timeZone: "UTC",
});
const coordinate = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 4 });

/** Data curta no horário de Brasília (`29/11/2026`). */
export const formatDate = (iso: string) => date.format(new Date(iso));

/** Dia no horário de Brasília no formato `AAAA-MM-DD`. */
export const localDay = (iso: string) => day.format(new Date(iso));

/** Nome do mês de um valor `AAAA-MM` (`novembro de 2026`). */
export const formatMonth = (value: string) =>
  month.format(new Date(`${value}-01T00:00:00Z`));

/** Latitude e longitude com até 4 casas (`-15,7942 · -47,8822`). */
export const formatPosition = (latitude: number, longitude: number) =>
  `${coordinate.format(latitude)} · ${coordinate.format(longitude)}`;
