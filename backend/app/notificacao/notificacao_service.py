"""Regras de negócio das notificações."""

import sqlite3
from datetime import UTC, datetime

from app.acompanhamento.acompanhamento_repository import listar_acompanhantes
from app.conta.conta_model import Conta
from app.notificacao.notificacao_model import (
    ACOMPANHAMENTO,
    INTERESSE,
    Notificacao,
)
from app.notificacao.notificacao_repository import (
    inserir_notificacao,
    listar_notificacoes,
)
from app.ocorrencia.ocorrencia_model import Ocorrencia
from app.preferencia.preferencia_repository import listar_interessados


def notificar_alteracao(
    conexao: sqlite3.Connection,
    ocorrencia: Ocorrencia,
    acao: str,
) -> None:
    """Avisa quem acompanha a ocorrência de que ela foi alterada ou excluída."""

    criada_em = datetime.now(UTC).isoformat(timespec="seconds")

    for conta_id in listar_acompanhantes(conexao, ocorrencia.id):
        inserir_notificacao(
            conexao,
            conta_id,
            ACOMPANHAMENTO,
            ocorrencia.id,
            f"A ocorrência {ocorrencia.id} que você acompanha foi {acao}.",
            criada_em,
        )


def obter_notificacoes(
    conexao: sqlite3.Connection,
    conta: Conta,
) -> list[Notificacao]:
    """Devolve as notificações da conta."""

    return listar_notificacoes(conexao, conta.id)


def notificar_nova_ocorrencia(
    conexao: sqlite3.Connection,
    ocorrencia: Ocorrencia,
) -> None:
    """Avisa as contas cuja preferência combina com a ocorrência nova."""

    criada_em = datetime.now(UTC).isoformat(timespec="seconds")

    for conta_id in listar_interessados(
        conexao,
        ocorrencia.tipo_id,
        ocorrencia.latitude,
        ocorrencia.longitude,
        ocorrencia.autor_id,
    ):
        inserir_notificacao(
            conexao,
            conta_id,
            INTERESSE,
            ocorrencia.id,
            f"Nova ocorrência de {ocorrencia.tipo} na sua região de interesse.",
            criada_em,
        )
