"""Endpoints das preferências de notificação (HU10)."""

from flask import Blueprint, Response, jsonify, request

from app.auth import conta_autenticada, nao_autenticado
from app.conta.conta_model import DadosInvalidosError
from app.db import get_db
from app.preferencia.preferencia_model import (
    Preferencia,
    PreferenciaNaoEncontradaError,
)
from app.preferencia.preferencia_service import (
    cancelar_preferencia,
    definir_preferencia,
    obter_preferencia,
)

preferencia_bp = Blueprint("preferencia", __name__)


def _dados_preferencia(preferencia: Preferencia) -> dict[str, object]:
    """Dados de uma preferência como devolvidos pela API."""

    return {
        "tipos_ids": list(preferencia.tipos_ids),
        "regiao_id": preferencia.regiao_id,
    }


@preferencia_bp.put("/notificacoes/preferencias")
def salvar_preferencias() -> tuple[Response, int]:
    """Cadastra ou substitui as preferências de notificação da conta."""

    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    try:
        preferencia = definir_preferencia(
            get_db(),
            conta,
            request.get_json(silent=True),
        )
    except DadosInvalidosError as erro:
        return jsonify({"erro": str(erro)}), 400

    return jsonify(_dados_preferencia(preferencia)), 200


@preferencia_bp.get("/notificacoes/preferencias")
def consultar_preferencias() -> tuple[Response, int]:
    """Consulta as preferências de notificação da conta."""

    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    try:
        preferencia = obter_preferencia(get_db(), conta)
    except PreferenciaNaoEncontradaError as erro:
        return jsonify({"erro": str(erro)}), 404

    return jsonify(_dados_preferencia(preferencia)), 200


@preferencia_bp.delete("/notificacoes/preferencias")
def cancelar_preferencias() -> tuple[Response, int]:
    """Cancela as preferências de notificação da conta."""

    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    try:
        cancelar_preferencia(get_db(), conta)
    except PreferenciaNaoEncontradaError as erro:
        return jsonify({"erro": str(erro)}), 404

    return jsonify({"mensagem": "Preferências canceladas com sucesso."}), 200
