"""Endpoints de votação em ocorrências (HU12)."""

from flask import Blueprint, Response, jsonify

from app.db import get_db
from app.requisicao import (
    conta_autenticada,
    corpo_json,
    exigir_conta,
    exigir_conta_ativa,
)
from app.voto.voto_service import consultar_votos, retirar_voto, votar

voto_bp = Blueprint("voto", __name__, url_prefix="/ocorrencias/<int:ocorrencia_id>")


@voto_bp.get("/votos")
def consultar(ocorrencia_id: int) -> Response:
    """Totais de votos e o voto da conta autenticada, se houver."""

    return jsonify(consultar_votos(get_db(), conta_autenticada(), ocorrencia_id))


@voto_bp.post("/votos")
def registrar(ocorrencia_id: int) -> tuple[Response, int]:
    """Registra um voto (+1 por padrão, ou ``{"valor": -1}``)."""

    conta = exigir_conta_ativa()
    votar(get_db(), conta, ocorrencia_id, corpo_json().get("valor", 1))
    return jsonify({"mensagem": "Voto registrado com sucesso."}), 201


@voto_bp.delete("/votos")
def retirar(ocorrencia_id: int) -> Response:
    """Retira o voto da conta autenticada."""

    retirar_voto(get_db(), exigir_conta(), ocorrencia_id)
    return jsonify({"mensagem": "Voto removido com sucesso."})
