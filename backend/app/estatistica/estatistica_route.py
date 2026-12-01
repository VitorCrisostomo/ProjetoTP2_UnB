"""Endpoints de estatísticas (HU11) e relatório administrativo (HU17)."""

from flask import Blueprint, Response, jsonify, request

from app.db import get_db
from app.estatistica.estatistica_service import (
    obter_estatisticas,
    obter_relatorio,
    registrar_atividade,
)
from app.requisicao import conta_autenticada, exigir_administrador

estatistica_bp = Blueprint("estatistica", __name__, url_prefix="/ocorrencias")


@estatistica_bp.get("/estatisticas")
def estatisticas() -> Response:
    """Estatísticas da região ``?regiao_id=``."""

    return jsonify(obter_estatisticas(get_db(), request.args.get("regiao_id")))


@estatistica_bp.get("/relatorio")
def relatorio() -> Response:
    """Relatório do período ``?inicio=AAAA-MM-DD&fim=AAAA-MM-DD``."""

    exigir_administrador()
    args = request.args
    return jsonify(obter_relatorio(get_db(), args.get("inicio"), args.get("fim")))


@estatistica_bp.after_app_request
def registrar_acesso(resposta: Response) -> Response:
    """Conta cada requisição autenticada bem-sucedida como um acesso."""

    if resposta.status_code < 300 and request.endpoint != "estatistica.relatorio":
        conta = conta_autenticada()
        if conta is not None:
            registrar_atividade(get_db(), conta.id, "acesso")
    return resposta
