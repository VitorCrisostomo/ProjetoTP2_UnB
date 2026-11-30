"""Endpoints de registro e consulta de ocorrências."""

from datetime import date

from flask import Blueprint, Response, jsonify, request

from app.auth import (
    acesso_negado,
    conta_autenticada,
    nao_autenticado,
)
from app.conta.conta_model import (
    ADMINISTRADOR,
    DadosInvalidosError,
)
from app.db import get_db
from app.ocorrencia.ocorrencia_model import (
    LocalizacaoNaoPermitidaError,
    Ocorrencia,
    OcorrenciaNaoEncontradaError,
    SemPermissaoOcorrenciaError,
    VotoDuplicadoError,
    VotoNaoEncontradoError,
)
from app.ocorrencia.ocorrencia_service import (
    editar_ocorrencia,
    excluir_ocorrencia,
    obter_estatisticas,
    obter_ocorrencia,
    obter_ocorrencias,
    obter_relatorio,
    registrar_acesso,
    registrar_ocorrencia,
    registrar_pesquisa,
    registrar_voto,
    retirar_voto,
)
from app.regiao.regiao_model import RegiaoNaoEncontradaError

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

    registrar_pesquisa(
        get_db(),
        conta_autenticada(),
    )

    return jsonify([_dados_ocorrencia(ocorrencia) for ocorrencia in ocorrencias]), 200


@ocorrencia_bp.get("/ocorrencias/estatisticas")
def consultar_estatisticas() -> tuple[Response, int]:
    """Apresenta estatísticas de ocorrências por região."""

    if "regiao_id" not in request.args:
        return jsonify({"erro": "Região obrigatória."}), 400

    regiao_id = request.args.get("regiao_id", type=int)

    if regiao_id is None:
        return jsonify({"erro": "Região inválida."}), 400

    try:
        estatisticas = obter_estatisticas(
            get_db(),
            regiao_id,
        )

    except RegiaoNaoEncontradaError as erro:
        return jsonify({"erro": str(erro)}), 404

    return jsonify(estatisticas), 200


@ocorrencia_bp.get("/ocorrencias/relatorio")
def consultar_relatorio() -> tuple[Response, int]:
    """Apresenta um relatório administrativo."""

    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    if conta.papel != ADMINISTRADOR:
        return acesso_negado()

    inicio = request.args.get("inicio")
    fim = request.args.get("fim")

    if not inicio or not fim:
        return jsonify({"erro": "Período obrigatório."}), 400

    try:
        data_inicio = date.fromisoformat(inicio)
        data_fim = date.fromisoformat(fim)

    except ValueError:
        return jsonify({"erro": "Data inválida."}), 400

    if data_inicio > data_fim:
        return jsonify({"erro": "Período inválido."}), 400

    relatorio = obter_relatorio(
        get_db(),
        data_inicio,
        data_fim,
    )

    return jsonify(relatorio), 200


@ocorrencia_bp.after_app_request
def registrar_utilizacao(resposta: Response) -> Response:
    """Registra utilizações autenticadas bem-sucedidas."""

    if (
        200 <= resposta.status_code < 300
        and request.endpoint != "ocorrencia.consultar_relatorio"
    ):
        conta = conta_autenticada()

        if conta is not None:
            registrar_acesso(
                get_db(),
                conta,
            )

    return resposta


@ocorrencia_bp.get("/ocorrencias/<int:ocorrencia_id>/votos")
def consultar_votos(ocorrencia_id: int) -> tuple[Response, int]:
    """Devolve os totais e o voto da conta autenticada, quando houver."""
    conexao = get_db()
    try:
        ocorrencia = obter_ocorrencia(conexao, ocorrencia_id)
    except OcorrenciaNaoEncontradaError as erro:
        return jsonify({"erro": str(erro)}), 404

    conta = conta_autenticada()
    conta_id = conta.id if conta else None
    votos = conexao.execute(
        """
        SELECT COUNT(*) FILTER (WHERE valor = 1) AS upvotes,
               COUNT(*) FILTER (WHERE valor = -1) AS downvotes,
               MAX(CASE WHEN conta_id = ? THEN valor END) AS meu_voto
        FROM votos WHERE ocorrencia_id = ?
        """,
        (conta_id, ocorrencia_id),
    ).fetchone()
    return jsonify(
        {
            **dict(votos),
            "pode_votar": conta is not None
            and not conta.restrita
            and ocorrencia.autor_id != conta_id,
        }
    ), 200


@ocorrencia_bp.post("/ocorrencias/<int:ocorrencia_id>/votos")
def votar_ocorrencia(
    ocorrencia_id: int,
) -> tuple[Response, int]:
    """Registra o voto de uma conta em uma ocorrência."""
    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    if conta.restrita:
        return jsonify({"erro": "Conta restrita."}), 403

    dados = request.get_json(silent=True)
    valor = dados.get("valor", 1) if isinstance(dados, dict) else 1
    if type(valor) is not int or valor not in (-1, 1):
        return jsonify({"erro": "Voto inválido."}), 400

    try:
        registrar_voto(get_db(), conta, ocorrencia_id, valor)
    except OcorrenciaNaoEncontradaError as erro:
        return jsonify({"erro": str(erro)}), 404
    except SemPermissaoOcorrenciaError as erro:
        return jsonify({"erro": str(erro)}), 403
    except VotoDuplicadoError as erro:
        return jsonify({"erro": str(erro)}), 409

    return jsonify({"mensagem": "Voto registrado com sucesso."}), 201


@ocorrencia_bp.delete("/ocorrencias/<int:ocorrencia_id>/votos")
def retirar_voto_ocorrencia(
    ocorrencia_id: int,
) -> tuple[Response, int]:
    """Remove o voto da conta autenticada."""
    conta = conta_autenticada()

    if conta is None:
        return nao_autenticado()

    try:
        retirar_voto(get_db(), conta, ocorrencia_id)
    except OcorrenciaNaoEncontradaError as erro:
        return jsonify({"erro": str(erro)}), 404
    except VotoNaoEncontradoError as erro:
        return jsonify({"erro": str(erro)}), 404

    return jsonify({"mensagem": "Voto removido com sucesso."}), 200
