"""Regras de negócio das ocorrências (HU05–HU09 e HU13)."""

import sqlite3

from app.conta.conta_model import ADMINISTRADOR, Conta
from app.db import agora
from app.erros import (
    DadosInvalidosError,
    LocalizacaoNaoPermitidaError,
    NaoEncontradoError,
    SemPermissaoError,
)
from app.notificacao.notificacao_service import (
    notificar_acompanhantes,
    notificar_interessados,
)
from app.ocorrencia.ocorrencia_model import Ocorrencia
from app.ocorrencia.ocorrencia_repository import (
    alterar_ocorrencia,
    buscar_ocorrencia,
    inserir_ocorrencia,
    remover_ocorrencia,
)
from app.regiao.regiao_repository import listar_regioes
from app.tipo.tipo_service import obter_tipo_ativo


def _descricao(descricao: object) -> str:
    if not isinstance(descricao, str) or not descricao.strip():
        raise DadosInvalidosError("Descrição inválida.")
    return descricao.strip()


def _coordenada(valor: object) -> float:
    if isinstance(valor, bool) or not isinstance(valor, int | float):
        raise DadosInvalidosError("Localização não obtida.")
    return float(valor)


def obter_ocorrencia(conexao: sqlite3.Connection, ocorrencia_id: int) -> Ocorrencia:
    """Devolve a ocorrência ou responde 404."""

    ocorrencia = buscar_ocorrencia(conexao, ocorrencia_id)
    if ocorrencia is None:
        raise NaoEncontradoError("Ocorrência inexistente.")
    return ocorrencia


def obter_ocorrencia_de_outro(
    conexao: sqlite3.Connection, conta: Conta, ocorrencia_id: int, acao: str
) -> Ocorrencia:
    """Ocorrência de outro autor, usada para votar e acompanhar."""

    ocorrencia = obter_ocorrencia(conexao, ocorrencia_id)
    if ocorrencia.autor_id == conta.id:
        raise SemPermissaoError(f"Não é permitido {acao} própria ocorrência.")
    return ocorrencia


def obter_ocorrencia_gerenciavel(
    conexao: sqlite3.Connection, conta: Conta, ocorrencia_id: int, *, moderar: bool
) -> Ocorrencia:
    """Ocorrência do próprio autor ou, se ``moderar``, de qualquer autor (HU13)."""

    ocorrencia = obter_ocorrencia(conexao, ocorrencia_id)
    pode_moderar = moderar and conta.papel == ADMINISTRADOR
    if ocorrencia.autor_id != conta.id and not pode_moderar:
        raise SemPermissaoError("Sem permissão.")
    return ocorrencia


def registrar_ocorrencia(
    conexao: sqlite3.Connection, conta: Conta, dados: dict[str, object]
) -> Ocorrencia:
    """Valida e registra a ocorrência com data e hora atuais (HU05)."""

    tipo = obter_tipo_ativo(conexao, dados.get("tipo_id"))
    descricao = _descricao(dados.get("descricao"))
    latitude = _coordenada(dados.get("latitude"))
    longitude = _coordenada(dados.get("longitude"))

    regioes = listar_regioes(conexao)
    if not regioes:
        raise LocalizacaoNaoPermitidaError("Nenhuma região permitida cadastrada.")
    if not any(regiao.contem(latitude, longitude) for regiao in regioes):
        raise LocalizacaoNaoPermitidaError("Localização não permitida.")

    ocorrencia = obter_ocorrencia(
        conexao,
        inserir_ocorrencia(
            conexao,
            conta.id,
            conta.nome,
            tipo.id,
            descricao,
            latitude,
            longitude,
            agora(),
        ),
    )
    notificar_interessados(conexao, ocorrencia)
    return ocorrencia


def editar_ocorrencia(
    conexao: sqlite3.Connection,
    conta: Conta,
    ocorrencia_id: int,
    dados: dict[str, object],
) -> Ocorrencia:
    """Altera tipo e descrição de uma ocorrência do próprio autor (HU06)."""

    obter_ocorrencia_gerenciavel(conexao, conta, ocorrencia_id, moderar=False)
    tipo = obter_tipo_ativo(conexao, dados.get("tipo_id"))
    alterar_ocorrencia(
        conexao, ocorrencia_id, tipo.id, _descricao(dados.get("descricao"))
    )
    alterada = obter_ocorrencia(conexao, ocorrencia_id)
    notificar_acompanhantes(conexao, alterada, "alterada")
    return alterada


def excluir_ocorrencia(conexao: sqlite3.Connection, ocorrencia: Ocorrencia) -> None:
    """Exclui a ocorrência e avisa quem a acompanhava (HU06, HU13 e HU16)."""

    notificar_acompanhantes(conexao, ocorrencia, "excluída")
    remover_ocorrencia(conexao, ocorrencia.id)
