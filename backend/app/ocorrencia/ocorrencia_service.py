"""Regras de negócio das ocorrências."""

import sqlite3
from datetime import UTC, datetime

from app.conta.conta_model import ADMINISTRADOR, Conta
from app.erros import DadosInvalidosError
from app.notificacao.notificacao_service import (
    notificar_acompanhantes,
    notificar_interessados,
)
from app.ocorrencia.ocorrencia_model import (
    LocalizacaoNaoPermitidaError,
    Ocorrencia,
    OcorrenciaNaoEncontradaError,
    SemPermissaoOcorrenciaError,
    VotoDuplicadoError,
    VotoNaoEncontradoError,
)
from app.ocorrencia.ocorrencia_repository import (
    alterar_ocorrencia,
    buscar_ocorrencia_por_id,
    inserir_ocorrencia,
    inserir_voto,
    listar_ocorrencias,
    remover_ocorrencia,
    remover_voto,
)
from app.regiao.regiao_repository import listar_regioes
from app.tipo.tipo_repository import buscar_tipo


def validar_tipo_ativo(
    conexao: sqlite3.Connection,
    tipo_id: object,
) -> int:
    """Exige um tipo de ocorrência existente e ativo."""

    if isinstance(tipo_id, bool) or not isinstance(tipo_id, int):
        raise DadosInvalidosError("Tipo inválido.")

    tipo = buscar_tipo(conexao, tipo_id)

    if tipo is None or not tipo.ativo:
        raise DadosInvalidosError("Tipo inválido.")

    return tipo.id


def validar_descricao(descricao: object) -> str:
    """Exige uma descrição preenchida."""

    if not isinstance(descricao, str) or not descricao.strip():
        raise DadosInvalidosError("Descrição inválida.")

    return descricao.strip()


def registrar_ocorrencia(
    conexao: sqlite3.Connection,
    conta: Conta,
    dados: object,
) -> Ocorrencia:
    """Valida e registra uma nova ocorrência."""

    campos: dict[str, object] = dados if isinstance(dados, dict) else {}

    tipo_id = validar_tipo_ativo(
        conexao,
        campos.get("tipo_id"),
    )

    descricao = validar_descricao(campos.get("descricao"))

    latitude = campos.get("latitude")
    longitude = campos.get("longitude")

    if (
        isinstance(latitude, bool)
        or isinstance(longitude, bool)
        or not isinstance(latitude, int | float)
        or not isinstance(longitude, int | float)
    ):
        raise DadosInvalidosError("Localização não obtida.")

    regioes = listar_regioes(conexao)

    if not regioes:
        raise LocalizacaoNaoPermitidaError("Nenhuma região permitida cadastrada.")

    if not any(regiao.contem(latitude, longitude) for regiao in regioes):
        raise LocalizacaoNaoPermitidaError("Localização não permitida.")

    criada_em = datetime.now(UTC).isoformat(timespec="seconds")

    registrada = inserir_ocorrencia(
        conexao,
        conta.id,
        tipo_id,
        descricao,
        float(latitude),
        float(longitude),
        criada_em,
        autor_nome=conta.nome,
    )

    notificar_interessados(conexao, registrada)

    return registrada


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

    tipo_id = validar_tipo_ativo(
        conexao,
        campos.get("tipo_id"),
    )

    descricao = validar_descricao(
        campos.get("descricao"),
    )

    alterada = alterar_ocorrencia(
        conexao,
        ocorrencia_id,
        tipo_id,
        descricao,
    )

    notificar_acompanhantes(conexao, alterada, "alterada")

    return alterada


def excluir_ocorrencia(
    conexao: sqlite3.Connection,
    conta: Conta,
    ocorrencia_id: int,
    dados: object,
) -> None:
    """Valida a permissão e exclui uma ocorrência."""

    ocorrencia = obter_ocorrencia(
        conexao,
        ocorrencia_id,
    )

    if ocorrencia.autor_id != conta.id and conta.papel != ADMINISTRADOR:
        raise SemPermissaoOcorrenciaError("Sem permissão.")

    campos: dict[str, object] = dados if isinstance(dados, dict) else {}

    if campos.get("confirmar") is not True:
        raise DadosInvalidosError("Confirmação obrigatória.")

    notificar_acompanhantes(conexao, ocorrencia, "excluída")

    remover_ocorrencia(
        conexao,
        ocorrencia_id,
    )


def obter_ocorrencias(
    conexao: sqlite3.Connection,
    tipos_ids: list[int] | None = None,
) -> list[Ocorrencia]:
    """Devolve ocorrências, opcionalmente filtradas por um ou mais tipos."""

    return listar_ocorrencias(conexao, tipos_ids)


def registrar_voto(
    conexao: sqlite3.Connection,
    conta: Conta,
    ocorrencia_id: int,
    valor: int = 1,
) -> None:
    """Valida e registra um voto em uma ocorrência."""
    ocorrencia = obter_ocorrencia(conexao, ocorrencia_id)

    if ocorrencia.autor_id == conta.id:
        raise SemPermissaoOcorrenciaError(
            "Não é permitido votar na própria ocorrência."
        )

    inserido = inserir_voto(conexao, ocorrencia_id, conta.id, valor)

    if not inserido:
        raise VotoDuplicadoError("Voto já registrado.")


def retirar_voto(
    conexao: sqlite3.Connection,
    conta: Conta,
    ocorrencia_id: int,
) -> None:
    """Retira um voto anteriormente registrado pela conta."""
    obter_ocorrencia(conexao, ocorrencia_id)

    removido = remover_voto(conexao, ocorrencia_id, conta.id)

    if not removido:
        raise VotoNaoEncontradoError("Voto não encontrado.")
