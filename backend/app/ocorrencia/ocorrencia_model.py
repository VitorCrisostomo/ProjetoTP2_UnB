"""Modelo de dados da entidade Ocorrencia."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Ocorrencia:
    """Representa uma ocorrência registrada por um usuário."""

    id: int
    autor_id: int
    tipo_id: int
    tipo: str
    descricao: str
    latitude: float
    longitude: float
    criada_em: str
