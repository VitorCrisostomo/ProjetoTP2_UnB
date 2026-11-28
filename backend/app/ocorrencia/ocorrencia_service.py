"""Regras de negócio das ocorrências."""

import sqlite3
from datetime import UTC, datetime

from app.conta.conta_model import (
    ADMINISTRADOR,
    Conta,
    DadosInvalidosError,
)
from app.ocorrencia.ocorrencia_model import (
    LocalizacaoNaoPermitidaError,
    Ocorrencia,
    OcorrenciaNaoEncontradaError,
    SemPermissaoOcorrenciaError,
)
from app.ocorrencia.ocorrencia_repository import (
    alterar_ocorrencia,
    buscar_ocorrencia_por_id,
    inserir_ocorrencia,
    remover_ocorrencia,
)
from app.regiao.regiao_service import listar_regioes
from app.tipo.tipo_repository import buscar_tipo_por_id


def _validar_tipo_ativo(
    conexao: sqlite3.Connection,
    tipo_id: object,
) -> int:
    """Exige que o tipo informado exista e esteja ativo."""

    if isinstance(tipo_id, bool) or not isinstance(tipo_id, int):
        raise DadosInvalidosError("Tipo inválido.")

    tipo = buscar_tipo_por_id(conexao, tipo_id)

    if tipo is None or not tipo.ativo:
        raise DadosInvalidosError("Tipo inválido.")

    return tipo.id


def _validar_descricao(descricao: object) -> str:
    """Exige uma descrição preenchida."""

    if not isinstance(descricao, str) or not descricao.strip():
        raise DadosInvalidosError("Descrição inválida.")

    return descricao.strip()


def _coordenada(valor: object) -> float:
    """Converte uma coordenada numérica em float."""

    if isinstance(valor, bool) or not isinstance(valor, int | float):
        raise DadosInvalidosError("Localização não obtida.")

    return float(valor)


def registrar_ocorrencia(
    conexao: sqlite3.Connection,
    conta: Conta,
    dados: object,
) -> Ocorrencia:
    """Valida e registra uma ocorrência da conta informada."""

    campos: dict[str, object] = dados if isinstance(dados, dict) else {}

    tipo_id = _validar_tipo_ativo(
        conexao,
        campos.get("tipo_id"),
    )

    descricao = _validar_descricao(campos.get("descricao"))

    latitude = _coordenada(campos.get("latitude"))
    longitude = _coordenada(campos.get("longitude"))

    regioes = listar_regioes(conexao)

    if not regioes:
        raise LocalizacaoNaoPermitidaError("Nenhuma região permitida cadastrada.")

    if not any(
        regiao.lat_min <= latitude <= regiao.lat_max
        and regiao.lon_min <= longitude <= regiao.lon_max
        for regiao in regioes
    ):
        raise LocalizacaoNaoPermitidaError("Localização não permitida.")

    criada_em = datetime.now(UTC).isoformat(timespec="seconds")

    return inserir_ocorrencia(
        conexao,
        conta.id,
        tipo_id,
        descricao,
        latitude,
        longitude,
        criada_em,
    )


def obter_ocorrencia(
    conexao: sqlite3.Connection,
    ocorrencia_id: int,
) -> Ocorrencia:
    """Devolve uma ocorrência pelo identificador."""

    ocorrencia = buscar_ocorrencia_por_id(
        conexao,
        ocorrencia_id,
    )

    if ocorrencia is None:
        raise OcorrenciaNaoEncontradaError("Ocorrência inexistente.")

    return ocorrencia


def editar_ocorrencia(
    conexao: sqlite3.Connection,
    conta: Conta,
    ocorrencia_id: int,
    dados: object,
) -> Ocorrencia:
    """Valida e atualiza uma ocorrência do próprio autor."""

    ocorrencia = obter_ocorrencia(
        conexao,
        ocorrencia_id,
    )

    if ocorrencia.autor_id != conta.id:
        raise SemPermissaoOcorrenciaError("Sem permissão.")

    campos: dict[str, object] = dados if isinstance(dados, dict) else {}

    tipo_id = _validar_tipo_ativo(
        conexao,
        campos.get("tipo_id"),
    )

    descricao = _validar_descricao(
        campos.get("descricao"),
    )

    return alterar_ocorrencia(
        conexao,
        ocorrencia_id,
        tipo_id,
        descricao,
    )


def excluir_ocorrencia(
    conexao: sqlite3.Connection,
    conta: Conta,
    ocorrencia_id: int,
    dados: object,
) -> None:
    """Exclui uma ocorrência mediante autorização e confirmação."""

    ocorrencia = obter_ocorrencia(
        conexao,
        ocorrencia_id,
    )

    if ocorrencia.autor_id != conta.id and conta.papel != ADMINISTRADOR:
        raise SemPermissaoOcorrenciaError("Sem permissão.")

    campos: dict[str, object] = dados if isinstance(dados, dict) else {}

    if campos.get("confirmar") is not True:
        raise DadosInvalidosError("Confirmação obrigatória.")

    remover_ocorrencia(
        conexao,
        ocorrencia_id,
    )
