"""Entidade Ocorrencia."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Ocorrencia:
    """Ocorrência registrada, com o nome do tipo e o total de votos."""

    id: int
    autor_id: int
    autor_nome: str | None
    tipo_id: int
    tipo: str
    descricao: str
    latitude: float
    longitude: float
    criada_em: str
    total_votos: int = 0
