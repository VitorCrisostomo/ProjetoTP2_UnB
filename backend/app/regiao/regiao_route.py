"""Endpoints de gerenciamento das regiões permitidas."""

from flask import Blueprint, Response, jsonify, request

from app.auth import verificar_acesso
from app.conta.conta_model import ADMINISTRADOR, DadosInvalidosError
from app.db import get_db
from app.regiao.regiao_service import criar_regiao, listar_regioes

regiao_bp = Blueprint("regiao", __name__)


@regiao_bp.post("/regioes")
def cadastrar_regiao() -> tuple[Response, int]:
    """Cadastra uma região em que o registro de ocorrências é permitido."""

    negado = verificar_acesso(ADMINISTRADOR)
    if negado is not None:
        return negado

    try:
        regiao = criar_regiao(get_db(), request.get_json(silent=True))
    except DadosInvalidosError as erro:
        return jsonify({"erro": str(erro)}), 400

    return jsonify(
        {
            "id": regiao.id,
            "nome": regiao.nome,
            "lat_min": regiao.lat_min,
            "lat_max": regiao.lat_max,
            "lon_min": regiao.lon_min,
            "lon_max": regiao.lon_max,
        }
    ), 201


@regiao_bp.get("/regioes")
def listar_regioes_permitidas() -> tuple[Response, int]:
    """Lista as regiões em que o registro de ocorrências é permitido."""

    regioes = listar_regioes(get_db())

    return jsonify(
        [
            {
                "id": regiao.id,
                "nome": regiao.nome,
                "lat_min": regiao.lat_min,
                "lat_max": regiao.lat_max,
                "lon_min": regiao.lon_min,
                "lon_max": regiao.lon_max,
            }
            for regiao in regioes
        ]
    ), 200
