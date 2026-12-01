"""Endpoints de contas: cadastro, login, conta própria e administração."""

from flask import Blueprint, Response, jsonify, session

from app.conta.conta_repository import listar_contas
from app.conta.conta_service import (
    atualizar_conta,
    autenticar_conta,
    cadastrar_conta,
    definir_restricao,
    excluir_conta,
    excluir_outra_conta,
)
from app.db import get_db
from app.erros import NaoAutenticadoError
from app.requisicao import (
    corpo_json,
    exigir_administrador,
    exigir_confirmacao,
    exigir_conta,
)

conta_bp = Blueprint("conta", __name__)


@conta_bp.post("/contas")
def criar_conta() -> tuple[Response, int]:
    """Cadastra uma conta de usuário (HU02)."""

    dados = corpo_json()
    conta = cadastrar_conta(
        get_db(), dados.get("nome"), dados.get("email"), dados.get("senha")
    )
    return jsonify(conta.dados_publicos()), 201


@conta_bp.post("/login")
def login() -> Response:
    """Autentica e abre uma sessão de 15 minutos (HU01)."""

    dados = corpo_json()
    conta = autenticar_conta(get_db(), dados.get("email"), dados.get("senha"))
    if conta is None:
        raise NaoAutenticadoError("Credenciais inválidas.")
    session.clear()
    session.permanent = True
    session["conta_id"] = conta.id
    return jsonify(conta.dados_publicos())


@conta_bp.get("/conta")
def consultar_conta() -> Response:
    """Dados da conta autenticada."""

    return jsonify(exigir_conta().dados_publicos())


@conta_bp.put("/conta")
def editar_conta() -> Response:
    """Altera nome, e-mail e senha da conta autenticada (HU04)."""

    conta = exigir_conta()
    exigir_confirmacao()
    dados = corpo_json()
    atualizada = atualizar_conta(
        get_db(), conta, dados.get("nome"), dados.get("email"), dados.get("senha")
    )
    return jsonify(atualizada.dados_publicos())


@conta_bp.delete("/conta")
def excluir_propria_conta() -> tuple[str, int]:
    """Exclui a conta autenticada e encerra a sessão (HU03)."""

    conta = exigir_conta()
    exigir_confirmacao()
    excluir_conta(get_db(), conta.id)
    session.clear()
    return "", 204


@conta_bp.get("/contas")
def listar() -> Response:
    """Lista as contas para o administrador."""

    exigir_administrador()
    return jsonify([conta.dados_publicos() for conta in listar_contas(get_db())])


@conta_bp.delete("/contas/<int:conta_id>")
def excluir_conta_de_usuario(conta_id: int) -> tuple[str, int]:
    """Exclui a conta de outro usuário após confirmação."""

    admin = exigir_administrador()
    exigir_confirmacao()
    excluir_outra_conta(get_db(), admin, conta_id)
    return "", 204


@conta_bp.put("/contas/<int:conta_id>/restricao")
def alterar_restricao(conta_id: int) -> Response:
    """Aplica ou remove a restrição de uma conta (HU14)."""

    admin = exigir_administrador()
    conta = definir_restricao(get_db(), admin, conta_id, corpo_json().get("restrita"))
    return jsonify({"id": conta.id, "restrita": conta.restrita})
