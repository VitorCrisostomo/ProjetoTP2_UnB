"""Endpoints de gerenciamento das regiões permitidas."""

from flask import Blueprint, Response, jsonify, request

from app.auth import verificar_acesso
from app.conta.conta_model import ADMINISTRADOR, DadosInvalidosError
from app.db import get_db
from app.regiao.regiao_model import Regiao, RegiaoNaoEncontradaError
from app.regiao.regiao_service import (
    atualizar_regiao,
    criar_regiao,
    listar_regioes,
)

regiao_bp = Blueprint("regiao", __name__)


def _dados_regiao(regiao: Regiao) -> dict[str, object]:
    """Dados de uma região permitida como devolvidos pela API."""

    return {
        "id": regiao.id,
        "nome": regiao.nome,
        "lat_min": regiao.lat_min,
        "lat_max": regiao.lat_max,
        "lon_min": regiao.lon_min,
        "lon_max": regiao.lon_max,
    }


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

    return jsonify(_dados_regiao(regiao)), 201


@regiao_bp.get("/regioes")
def listar_regioes_permitidas() -> tuple[Response, int]:
    """Lista as regiões em que o registro de ocorrências é permitido."""

    regioes = listar_regioes(get_db())

    return jsonify([_dados_regiao(regiao) for regiao in regioes]), 200


@regiao_bp.put("/regioes/<int:regiao_id>")
def atualizar_regiao_permitida(regiao_id: int) -> tuple[Response, int]:
    """Modifica uma região em que o registro de ocorrências é permitido."""

    negado = verificar_acesso(ADMINISTRADOR)
    if negado is not None:
        return negado

    try:
        regiao = atualizar_regiao(get_db(), regiao_id, request.get_json(silent=True))
    except RegiaoNaoEncontradaError as erro:
        return jsonify({"erro": str(erro)}), 404
    except DadosInvalidosError as erro:
        return jsonify({"erro": str(erro)}), 400

    return jsonify(_dados_regiao(regiao)), 200


@regiao_bp.delete("/regioes/<int:regiao_id>")
def excluir_regiao_permitida(regiao_id: int) -> tuple[Response, int]:
    """Remove uma região habilitada após a confirmação do administrador."""
    negado = verificar_acesso(ADMINISTRADOR)
    if negado is not None:
        return negado
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or dados.get("confirmar") is not True:
        return jsonify({"erro": "Confirmação obrigatória."}), 400
    conexao = get_db()
    with conexao:
        removida = conexao.execute("DELETE FROM regioes WHERE id = ?", (regiao_id,))
    if not removida.rowcount:
        return jsonify({"erro": "Região inexistente."}), 404
    return Response(), 204
