"""Endpoints de registro e consulta de ocorrências."""

from flask import Blueprint, Response, jsonify

from app.auth import conta_autenticada, nao_autenticado

ocorrencia_bp = Blueprint("ocorrencia", __name__)


@ocorrencia_bp.post("/ocorrencias")
def registrar_nova_ocorrencia() -> tuple[Response, int]:
    """Exige autenticação para registrar ocorrências."""

    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()
    if conta.restrita:
        return jsonify({"erro": "Conta restrita."}), 403

    return jsonify({"erro": "Registro ainda não implementado."}), 501
