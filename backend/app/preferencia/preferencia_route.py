"""Endpoints das preferências de notificação (HU10)."""

from flask import Blueprint, Response, jsonify, request

from app.db import get_db
from app.preferencia.preferencia_service import (
    alterar_preferencia,
    preferencias_por_regiao,
)
from app.requisicao import exigir_conta

preferencia_bp = Blueprint(
    "preferencia", __name__, url_prefix="/notificacoes/preferencias/regioes"
)


@preferencia_bp.get("")
def listar() -> Response:
    """Tipos de cada região e as escolhas da conta autenticada."""

    return jsonify(preferencias_por_regiao(get_db(), exigir_conta().id))


@preferencia_bp.route("/<int:regiao_id>/tipos/<int:tipo_id>", methods=["PUT", "DELETE"])
def alterar(regiao_id: int, tipo_id: int) -> tuple[str, int]:
    """Habilita (PUT) ou desabilita (DELETE) os avisos de um tipo na região."""

    conta_id = exigir_conta().id
    habilitar = request.method == "PUT"
    alterar_preferencia(get_db(), conta_id, regiao_id, tipo_id, habilitar)
    return "", 204
