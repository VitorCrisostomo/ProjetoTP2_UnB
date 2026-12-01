"""Endpoints da caixa de notificações."""

from dataclasses import asdict

from flask import Blueprint, Response, jsonify

from app.db import get_db
from app.notificacao.notificacao_repository import (
    listar_notificacoes,
    remover_notificacoes,
)
from app.requisicao import exigir_conta

notificacao_bp = Blueprint("notificacao", __name__, url_prefix="/notificacoes")


@notificacao_bp.get("")
def listar() -> Response:
    """Avisos da conta autenticada."""

    avisos = listar_notificacoes(get_db(), exigir_conta().id)
    return jsonify([asdict(aviso) for aviso in avisos])


@notificacao_bp.delete("/ate/<int:ultimo_id>")
def limpar(ultimo_id: int) -> tuple[str, int]:
    """Limpa os avisos exibidos, preservando os que chegaram depois."""

    remover_notificacoes(get_db(), exigir_conta().id, ultimo_id)
    return "", 204
