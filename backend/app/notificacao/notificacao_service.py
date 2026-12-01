"""Geração de avisos para quem acompanha (HU16) ou tem interesse (HU10)."""

import sqlite3

from app.acompanhamento.acompanhamento_repository import listar_acompanhantes
from app.db import agora
from app.notificacao.notificacao_model import ACOMPANHAMENTO, INTERESSE
from app.notificacao.notificacao_repository import inserir_notificacoes
from app.ocorrencia.ocorrencia_model import Ocorrencia
from app.preferencia.preferencia_repository import listar_interessados


def notificar_acompanhantes(
    conexao: sqlite3.Connection, ocorrencia: Ocorrencia, acao: str
) -> None:
    """Avisa quem acompanha que a ocorrência foi alterada ou excluída."""

    inserir_notificacoes(
        conexao,
        listar_acompanhantes(conexao, ocorrencia.id),
        ACOMPANHAMENTO,
        ocorrencia.id,
        f"A ocorrência {ocorrencia.id} que você acompanha foi {acao}.",
        agora(),
    )


def notificar_interessados(conexao: sqlite3.Connection, ocorrencia: Ocorrencia) -> None:
    """Avisa quem marcou interesse no tipo e na região da nova ocorrência."""

    inserir_notificacoes(
        conexao,
        listar_interessados(conexao, ocorrencia),
        INTERESSE,
        ocorrencia.id,
        f"Nova ocorrência de {ocorrencia.tipo} na sua região de interesse.",
        agora(),
    )
