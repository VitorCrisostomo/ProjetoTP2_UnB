"""Modelo de dados da entidade Preferencia."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Preferencia:
    """Tipos de ocorrência e região de interesse de uma conta (HU10)."""

    conta_id: int
    tipos_ids: tuple[int, ...]
    regiao_id: int
