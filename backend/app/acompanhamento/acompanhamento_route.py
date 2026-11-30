"""Endpoints de acompanhamento de ocorrências."""

from dataclasses import asdict

from flask import Blueprint, Response, jsonify

from app.acompanhamento.acompanhamento_model import (
    AcompanhamentoDuplicadoError,
    AcompanhamentoNaoEncontradoError,
)
from app.acompanhamento.acompanhamento_service import (
    acompanhar_ocorrencia,
    deixar_de_acompanhar,
    obter_acompanhadas,
)
from app.auth import conta_autenticada, nao_autenticado
from app.db import get_db
from app.ocorrencia.ocorrencia_model import (
    OcorrenciaNaoEncontradaError,
    SemPermissaoOcorrenciaError,
)

acompanhamento_bp = Blueprint("acompanhamento", __name__)


@acompanhamento_bp.post("/ocorrencias/<int:ocorrencia_id>/acompanhamento")
def registrar_acompanhamento(ocorrencia_id: int) -> tuple[Response, int]:
    """Passa a acompanhar uma ocorrência registrada por outro usuário."""

    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    try:
        acompanhar_ocorrencia(get_db(), conta, ocorrencia_id)
    except OcorrenciaNaoEncontradaError as erro:
        return jsonify({"erro": str(erro)}), 404
    except SemPermissaoOcorrenciaError as erro:
        return jsonify({"erro": str(erro)}), 403
    except AcompanhamentoDuplicadoError as erro:
        return jsonify({"erro": str(erro)}), 409

    return jsonify({"mensagem": "Ocorrência acompanhada com sucesso."}), 201


@acompanhamento_bp.delete("/ocorrencias/<int:ocorrencia_id>/acompanhamento")
def cancelar_acompanhamento(ocorrencia_id: int) -> tuple[Response, int]:
    """Deixa de acompanhar uma ocorrência."""

    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    try:
        deixar_de_acompanhar(get_db(), conta, ocorrencia_id)
    except OcorrenciaNaoEncontradaError as erro:
        return jsonify({"erro": str(erro)}), 404
    except AcompanhamentoNaoEncontradoError as erro:
        return jsonify({"erro": str(erro)}), 404

    return jsonify({"mensagem": "Acompanhamento removido com sucesso."}), 200


@acompanhamento_bp.get("/acompanhamentos")
def consultar_acompanhamentos() -> tuple[Response, int]:
    """Lista as ocorrências acompanhadas pela conta autenticada."""

    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    ocorrencias = obter_acompanhadas(get_db(), conta)

    return jsonify([asdict(ocorrencia) for ocorrencia in ocorrencias]), 200
