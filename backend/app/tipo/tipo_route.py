"""Endpoints dos tipos de ocorrência (HU15)."""

from dataclasses import asdict

from flask import Blueprint, Response, jsonify

from app.db import get_db
from app.requisicao import corpo_json, exigir_administrador
from app.tipo.tipo_repository import listar_tipos_ativos
from app.tipo.tipo_service import criar_tipo, desativar_tipo, renomear_tipo

tipo_bp = Blueprint("tipo", __name__)


@tipo_bp.get("/tipos")
def listar() -> Response:
    """Lista os tipos ativos."""

    return jsonify([asdict(tipo) for tipo in listar_tipos_ativos(get_db())])


@tipo_bp.post("/tipos")
def cadastrar() -> tuple[Response, int]:
    """Cadastra um tipo (administração)."""

    exigir_administrador()
    return jsonify(asdict(criar_tipo(get_db(), corpo_json().get("nome")))), 201


@tipo_bp.put("/tipos/<int:tipo_id>")
def renomear(tipo_id: int) -> Response:
    """Renomeia um tipo (administração)."""

    exigir_administrador()
    return jsonify(asdict(renomear_tipo(get_db(), tipo_id, corpo_json().get("nome"))))


@tipo_bp.post("/tipos/<int:tipo_id>/desativar")
def desativar(tipo_id: int) -> Response:
    """Desativa um tipo (administração)."""

    exigir_administrador()
    return jsonify(asdict(desativar_tipo(get_db(), tipo_id)))
