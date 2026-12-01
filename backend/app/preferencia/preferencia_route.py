"""Endpoints das preferências de notificação (HU10)."""

from flask import Blueprint, Response, jsonify, request

from app.auth import conta_autenticada, nao_autenticado
from app.db import get_db
from app.preferencia.preferencia_repository import (
    alterar_escolha,
    listar_grupos_regionais,
)

preferencia_bp = Blueprint("preferencia", __name__)


@preferencia_bp.get("/notificacoes/preferencias/regioes")
def listar_preferencias_regionais() -> tuple[Response, int]:
    """Mostra os tipos de cada região e as escolhas da conta autenticada."""
    conta = conta_autenticada()
    if conta is None:
        return nao_autenticado()
    return jsonify(listar_grupos_regionais(get_db(), conta.id)), 200


@preferencia_bp.route(
    "/notificacoes/preferencias/regioes/<int:regiao_id>/tipos/<int:tipo_id>",
    methods=["PUT", "DELETE"],
)
def alterar_preferencia_regional(regiao_id: int, tipo_id: int) -> tuple[Response, int]:
    """Habilita ou desabilita os avisos de um único tipo na região."""
    conta = conta_autenticada()
    if conta is None:
        return nao_autenticado()
    if not alterar_escolha(
        get_db(), conta.id, regiao_id, tipo_id, request.method == "PUT"
    ):
        return jsonify({"erro": "Tipo de ocorrência indisponível nesta região."}), 400
    return Response(), 204
