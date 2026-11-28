"""Endpoints de registro e consulta de ocorrências."""

from flask import Blueprint, Response, jsonify, request

from app.auth import (
    acesso_negado,
    conta_autenticada,
    nao_autenticado,
)
from app.conta.conta_model import DadosInvalidosError
from app.db import get_db
from app.ocorrencia.ocorrencia_model import (
    LocalizacaoNaoPermitidaError,
    Ocorrencia,
    OcorrenciaNaoEncontradaError,
)
from app.ocorrencia.ocorrencia_repository import alterar_ocorrencia
from app.ocorrencia.ocorrencia_service import (
    obter_ocorrencia,
    registrar_ocorrencia,
    validar_descricao,
    validar_tipo_ativo,
)

ocorrencia_bp = Blueprint("ocorrencia", __name__)


def _dados_ocorrencia(
    ocorrencia: Ocorrencia,
) -> dict[str, object]:
    """Converte uma ocorrência nos dados devolvidos pela API."""

    return {
        "id": ocorrencia.id,
        "autor_id": ocorrencia.autor_id,
        "tipo_id": ocorrencia.tipo_id,
        "tipo": ocorrencia.tipo,
        "descricao": ocorrencia.descricao,
        "latitude": ocorrencia.latitude,
        "longitude": ocorrencia.longitude,
        "criada_em": ocorrencia.criada_em,
    }


@ocorrencia_bp.post("/ocorrencias")
def registrar_nova_ocorrencia() -> tuple[Response, int]:
    """Registra uma ocorrência para o usuário autenticado."""

    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    if conta.restrita:
        return jsonify({"erro": "Conta restrita."}), 403

    try:
        ocorrencia = registrar_ocorrencia(
            get_db(),
            conta,
            request.get_json(silent=True),
        )

    except DadosInvalidosError as erro:
        return jsonify({"erro": str(erro)}), 400

    except LocalizacaoNaoPermitidaError as erro:
        return jsonify({"erro": str(erro)}), 422

    return jsonify(_dados_ocorrencia(ocorrencia)), 201


@ocorrencia_bp.get("/ocorrencias/<int:ocorrencia_id>")
def consultar_ocorrencia(
    ocorrencia_id: int,
) -> tuple[Response, int]:
    """Devolve os dados detalhados de uma ocorrência."""

    try:
        ocorrencia = obter_ocorrencia(
            get_db(),
            ocorrencia_id,
        )

    except OcorrenciaNaoEncontradaError as erro:
        return jsonify({"erro": str(erro)}), 404

    return jsonify(_dados_ocorrencia(ocorrencia)), 200


@ocorrencia_bp.put("/ocorrencias/<int:ocorrencia_id>")
def atualizar_ocorrencia(
    ocorrencia_id: int,
) -> tuple[Response, int]:
    """Atualiza uma ocorrência pertencente ao usuário."""

    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    if conta.restrita:
        return jsonify({"erro": "Conta restrita."}), 403

    try:
        ocorrencia = obter_ocorrencia(
            get_db(),
            ocorrencia_id,
        )

    except OcorrenciaNaoEncontradaError as erro:
        return jsonify({"erro": str(erro)}), 404

    if ocorrencia.autor_id != conta.id:
        return acesso_negado()

    dados = request.get_json(silent=True)

    campos: dict[str, object] = dados if isinstance(dados, dict) else {}

    try:
        tipo_id = validar_tipo_ativo(
            get_db(),
            campos.get("tipo_id"),
        )

        descricao = validar_descricao(campos.get("descricao"))

    except DadosInvalidosError as erro:
        return jsonify({"erro": str(erro)}), 400

    ocorrencia = alterar_ocorrencia(
        get_db(),
        ocorrencia_id,
        tipo_id,
        descricao,
    )

    return jsonify(_dados_ocorrencia(ocorrencia)), 200
