"""Modelo de dados da entidade Regiao."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Regiao:
    """Região retangular (limites de latitude e longitude) permitida."""

    id: int
    nome: str
    lat_min: float
    lat_max: float
    lon_min: float
    lon_max: float


class RegiaoNaoEncontradaError(Exception):
    """Indica que a região informada não existe."""
