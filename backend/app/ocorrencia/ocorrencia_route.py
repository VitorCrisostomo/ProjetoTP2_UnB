"""Endpoints de registro e consulta de ocorrências."""

from dataclasses import asdict

from flask import Blueprint, Response, jsonify, request

from app.db import get_db
from app.erros import DadosInvalidosError
from app.estatistica.estatistica_service import registrar_atividade
from app.ocorrencia.ocorrencia_repository import listar_ocorrencias
from app.ocorrencia.ocorrencia_service import (
    editar_ocorrencia,
    excluir_ocorrencia,
    obter_ocorrencia,
    obter_ocorrencia_gerenciavel,
    registrar_ocorrencia,
)
from app.requisicao import (
    conta_autenticada,
    corpo_json,
    exigir_confirmacao,
    exigir_conta,
    exigir_conta_ativa,
)

ocorrencia_bp = Blueprint("ocorrencia", __name__)


@ocorrencia_bp.get("/ocorrencias")
def listar() -> Response:
    """Lista as ocorrências, com filtro opcional ``?tipo_id=`` (HU07–HU09)."""

    try:
        tipos_ids = [int(valor) for valor in request.args.getlist("tipo_id")]
    except ValueError:
        raise DadosInvalidosError("Tipo inválido.") from None
    conta = conta_autenticada()
    registrar_atividade(get_db(), conta.id if conta else None, "pesquisa")
    return jsonify([asdict(item) for item in listar_ocorrencias(get_db(), tipos_ids)])


@ocorrencia_bp.post("/ocorrencias")
def registrar() -> tuple[Response, int]:
    """Registra uma ocorrência da conta autenticada (HU05)."""

    conta = exigir_conta_ativa()
    return jsonify(asdict(registrar_ocorrencia(get_db(), conta, corpo_json()))), 201


@ocorrencia_bp.get("/ocorrencias/<int:ocorrencia_id>")
def consultar(ocorrencia_id: int) -> Response:
    """Detalhes de uma ocorrência."""

    return jsonify(asdict(obter_ocorrencia(get_db(), ocorrencia_id)))


@ocorrencia_bp.put("/ocorrencias/<int:ocorrencia_id>")
def editar(ocorrencia_id: int) -> Response:
    """Edita uma ocorrência do próprio autor (HU06)."""

    conta = exigir_conta_ativa()
    return jsonify(
        asdict(editar_ocorrencia(get_db(), conta, ocorrencia_id, corpo_json()))
    )


@ocorrencia_bp.delete("/ocorrencias/<int:ocorrencia_id>")
def excluir(ocorrencia_id: int) -> Response:
    """Exclui uma ocorrência própria ou, para a moderação, de qualquer autor."""

    conexao = get_db()
    ocorrencia = obter_ocorrencia_gerenciavel(
        conexao, exigir_conta(), ocorrencia_id, moderar=True
    )
    exigir_confirmacao()
    excluir_ocorrencia(conexao, ocorrencia)
    return jsonify({"mensagem": "Ocorrência excluída com sucesso."})
