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

    def contem(self, latitude: float, longitude: float) -> bool:
        """Informa se o ponto está na região (limites inclusivos)."""

        return (
            self.lat_min <= latitude <= self.lat_max
            and self.lon_min <= longitude <= self.lon_max
        )


class RegiaoNaoEncontradaError(Exception):
    """Indica que a região informada não existe."""
