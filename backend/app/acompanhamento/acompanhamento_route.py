"""Endpoints de acompanhamento de ocorrências (HU16)."""

from dataclasses import asdict

from flask import Blueprint, Response, jsonify

from app.acompanhamento.acompanhamento_service import acompanhar, deixar_de_acompanhar
from app.db import get_db
from app.ocorrencia.ocorrencia_repository import listar_ocorrencias
from app.requisicao import exigir_conta

acompanhamento_bp = Blueprint("acompanhamento", __name__)
_CAMINHO = "/ocorrencias/<int:ocorrencia_id>/acompanhamento"


@acompanhamento_bp.get("/acompanhamentos")
def listar() -> Response:
    """Ocorrências acompanhadas pela conta autenticada."""

    conta_id = exigir_conta().id
    ocorrencias = listar_ocorrencias(get_db(), acompanhadas_por=conta_id)
    return jsonify([asdict(ocorrencia) for ocorrencia in ocorrencias])


@acompanhamento_bp.post(_CAMINHO)
def registrar(ocorrencia_id: int) -> tuple[Response, int]:
    """Passa a acompanhar uma ocorrência de outro usuário."""

    acompanhar(get_db(), exigir_conta(), ocorrencia_id)
    return jsonify({"mensagem": "Ocorrência acompanhada com sucesso."}), 201


@acompanhamento_bp.delete(_CAMINHO)
def cancelar(ocorrencia_id: int) -> Response:
    """Deixa de acompanhar uma ocorrência."""

    deixar_de_acompanhar(get_db(), exigir_conta(), ocorrencia_id)
    return jsonify({"mensagem": "Acompanhamento removido com sucesso."})
