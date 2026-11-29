"""Endpoints da caixa de notificações."""

from flask import Blueprint, Response, jsonify

from app.auth import conta_autenticada, nao_autenticado

notificacao_bp = Blueprint("notificacao", __name__)


@notificacao_bp.get("/notificacoes")
def consultar_notificacoes() -> tuple[Response, int]:
    """Lista as notificações da conta autenticada."""

    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    return jsonify([]), 200
