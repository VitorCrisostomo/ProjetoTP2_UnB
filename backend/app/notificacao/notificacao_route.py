"""Endpoints da caixa de notificações."""

from flask import Blueprint, Response

from app.auth import nao_autenticado

notificacao_bp = Blueprint("notificacao", __name__)


@notificacao_bp.get("/notificacoes")
def consultar_notificacoes() -> tuple[Response, int]:
    """Lista as notificações da conta autenticada."""

    return nao_autenticado()
