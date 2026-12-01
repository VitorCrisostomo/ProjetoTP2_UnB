"""Endpoints das regiões permitidas (HU18)."""

from dataclasses import asdict

from flask import Blueprint, Response, jsonify

from app.db import get_db
from app.regiao.regiao_repository import listar_regioes
from app.regiao.regiao_service import atualizar_regiao, criar_regiao, excluir_regiao
from app.requisicao import corpo_json, exigir_administrador, exigir_confirmacao

regiao_bp = Blueprint("regiao", __name__)


@regiao_bp.get("/regioes")
def listar() -> Response:
    """Lista as regiões permitidas."""

    return jsonify([asdict(regiao) for regiao in listar_regioes(get_db())])


@regiao_bp.post("/regioes")
def cadastrar() -> tuple[Response, int]:
    """Cadastra uma região (administração)."""

    exigir_administrador()
    return jsonify(asdict(criar_regiao(get_db(), corpo_json()))), 201


@regiao_bp.put("/regioes/<int:regiao_id>")
def atualizar(regiao_id: int) -> Response:
    """Modifica uma região (administração)."""

    exigir_administrador()
    return jsonify(asdict(atualizar_regiao(get_db(), regiao_id, corpo_json())))


@regiao_bp.delete("/regioes/<int:regiao_id>")
def excluir(regiao_id: int) -> tuple[str, int]:
    """Remove uma região após confirmação (administração)."""

    exigir_administrador()
    exigir_confirmacao()
    excluir_regiao(get_db(), regiao_id)
    return "", 204
