"""Endpoints de registro e consulta de ocorrências."""

from flask import Blueprint, Response, jsonify, request

from app.auth import conta_autenticada, nao_autenticado
from app.conta.conta_model import DadosInvalidosError
from app.db import get_db
from app.ocorrencia.ocorrencia_model import (
    LocalizacaoNaoPermitidaError,
)
from app.ocorrencia.ocorrencia_service import registrar_ocorrencia

ocorrencia_bp = Blueprint("ocorrencia", __name__)


@ocorrencia_bp.post("/ocorrencias")
def registrar_nova_ocorrencia() -> tuple[Response, int]:
    """Registra uma nova ocorrência para o usuário autenticado."""

    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    if conta.restrita:
        return jsonify({"erro": "Conta restrita."}), 403

    try:
        registrar_ocorrencia(
            get_db(),
            request.get_json(silent=True),
        )
    except DadosInvalidosError as erro:
        return jsonify({"erro": str(erro)}), 400

    except LocalizacaoNaoPermitidaError as erro:
        return jsonify({"erro": str(erro)}), 422

    return jsonify({"erro": "Registro ainda não implementado."}), 501
