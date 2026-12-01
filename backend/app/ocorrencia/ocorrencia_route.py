"""Endpoints de registro e consulta de ocorrências."""

from flask import Blueprint, Response, jsonify, request

from app.auth import (
    acesso_negado,
    conta_autenticada,
    nao_autenticado,
)
from app.db import get_db
from app.erros import DadosInvalidosError
from app.estatistica.estatistica_service import registrar_atividade
from app.ocorrencia.ocorrencia_model import (
    LocalizacaoNaoPermitidaError,
    Ocorrencia,
    OcorrenciaNaoEncontradaError,
    SemPermissaoOcorrenciaError,
)
from app.ocorrencia.ocorrencia_service import (
    editar_ocorrencia,
    excluir_ocorrencia,
    obter_ocorrencia,
    obter_ocorrencias,
    registrar_ocorrencia,
)

ocorrencia_bp = Blueprint("ocorrencia", __name__)


def _dados_ocorrencia(
    ocorrencia: Ocorrencia,
) -> dict[str, object]:
    """Converte uma ocorrência nos dados devolvidos pela API."""

    return {
        "id": ocorrencia.id,
        "autor_id": ocorrencia.autor_id,
        "autor_nome": ocorrencia.autor_nome,
        "tipo_id": ocorrencia.tipo_id,
        "tipo": ocorrencia.tipo,
        "descricao": ocorrencia.descricao,
        "latitude": ocorrencia.latitude,
        "longitude": ocorrencia.longitude,
        "criada_em": ocorrencia.criada_em,
        "total_votos": ocorrencia.total_votos,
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
        ocorrencia = editar_ocorrencia(
            get_db(),
            conta,
            ocorrencia_id,
            request.get_json(silent=True),
        )

    except OcorrenciaNaoEncontradaError as erro:
        return jsonify({"erro": str(erro)}), 404

    except SemPermissaoOcorrenciaError:
        return acesso_negado()

    except DadosInvalidosError as erro:
        return jsonify({"erro": str(erro)}), 400

    return jsonify(_dados_ocorrencia(ocorrencia)), 200


@ocorrencia_bp.delete("/ocorrencias/<int:ocorrencia_id>")
def excluir_ocorrencia_registrada(
    ocorrencia_id: int,
) -> tuple[Response, int]:
    """Exclui uma ocorrência mediante autorização e confirmação."""

    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    try:
        excluir_ocorrencia(
            get_db(),
            conta,
            ocorrencia_id,
            request.get_json(silent=True),
        )

    except OcorrenciaNaoEncontradaError as erro:
        return jsonify({"erro": str(erro)}), 404

    except SemPermissaoOcorrenciaError:
        return acesso_negado()

    except DadosInvalidosError as erro:
        return jsonify({"erro": str(erro)}), 400

    return jsonify({"mensagem": "Ocorrência excluída com sucesso."}), 200


@ocorrencia_bp.get("/ocorrencias")
def listar_ocorrencias() -> tuple[Response, int]:
    """Lista publicamente as ocorrências registradas."""

    try:
        tipos_ids = [int(valor) for valor in request.args.getlist("tipo_id")]
    except ValueError:
        return jsonify({"erro": "Tipo inválido."}), 400

    ocorrencias = obter_ocorrencias(
        get_db(),
        tipos_ids,
    )

    conta = conta_autenticada()
    registrar_atividade(get_db(), conta.id if conta else None, "pesquisa")

    return jsonify([_dados_ocorrencia(ocorrencia) for ocorrencia in ocorrencias]), 200
