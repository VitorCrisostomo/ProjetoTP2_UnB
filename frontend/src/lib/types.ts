/** Formatos devolvidos pela API Flask. */

export type Account = {
  id: number;
  nome: string;
  email: string;
  papel: "usuario" | "administrador";
  restrita: boolean;
};

export type OccurrenceType = { id: number; nome: string };

export type Occurrence = {
  id: number;
  tipo: string;
  tipo_id: number;
  autor_id: number;
  autor_nome: string | null;
  descricao: string;
  latitude: number;
  longitude: number;
  criada_em: string;
};

export type Region = {
  id: number;
  nome: string;
  lat_min: number;
  lat_max: number;
  lon_min: number;
  lon_max: number;
};

export type RegionStatistics = {
  total: number;
  upvotes: number;
  downvotes: number;
  por_tipo: { tipo_id: number; tipo: string; total: number }[];
  evolucao: { mes: string; total: number }[];
};

/** Relatório administrativo de um período (HU17). */
export type Report = {
  inicio: string;
  fim: string;
  total_ocorrencias: number;
  total_usuarios: number;
  total_pesquisas: number;
  por_tipo: { tipo_id: number; tipo: string; total: number }[];
  por_regiao: { regiao_id: number; regiao: string; total: number }[];
};

export type PreferenceRegion = {
  id: number;
  nome: string;
  tipos: { id: number; nome: string; habilitado: boolean }[];
};

export type Notice = { id: number; mensagem: string };

export type Vote = 1 | -1 | null;

export type VoteSummary = {
  upvotes: number;
  downvotes: number;
  meu_voto: Vote;
  pode_votar: boolean;
};

/** Ponto no mapa, no formato do Google Maps. */
export type Position = { lat: number; lng: number };
