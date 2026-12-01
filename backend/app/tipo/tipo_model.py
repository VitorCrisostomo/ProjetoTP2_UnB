"""Entidade TipoOcorrencia."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TipoOcorrencia:
    """Tipo de ocorrência. Tipos inativos não aceitam novos registros."""

    id: int
    nome: str
    ativo: bool
