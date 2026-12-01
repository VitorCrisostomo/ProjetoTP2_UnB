"""Modelo de dados da entidade Ocorrencia."""

from dataclasses import dataclass

from app.erros import NaoEncontradoError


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
    total_votos: int = 0
    autor_nome: str | None = None


class LocalizacaoNaoPermitidaError(Exception):
    """Indica que a localização não está em uma região permitida."""


class OcorrenciaNaoEncontradaError(NaoEncontradoError):
    """Indica que a ocorrência informada não existe."""


class SemPermissaoOcorrenciaError(Exception):
    """Indica que a conta não pode gerenciar a ocorrência."""
