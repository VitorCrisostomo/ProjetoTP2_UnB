"""Endpoints da caixa de notificações."""

from flask import Blueprint, Response, jsonify

from app.auth import conta_autenticada, nao_autenticado
from app.db import get_db
from app.notificacao.notificacao_model import Notificacao
from app.notificacao.notificacao_service import obter_notificacoes

notificacao_bp = Blueprint("notificacao", __name__)


def _dados_notificacao(notificacao: Notificacao) -> dict[str, object]:
    """Dados de uma notificação como devolvidos pela API."""

    return {
        "id": notificacao.id,
        "tipo": notificacao.tipo,
        "ocorrencia_id": notificacao.ocorrencia_id,
        "mensagem": notificacao.mensagem,
        "criada_em": notificacao.criada_em,
    }


@notificacao_bp.get("/notificacoes")
def consultar_notificacoes() -> tuple[Response, int]:
    """Lista as notificações da conta autenticada."""

    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    notificacoes = obter_notificacoes(get_db(), conta)

    return jsonify([_dados_notificacao(item) for item in notificacoes]), 200
