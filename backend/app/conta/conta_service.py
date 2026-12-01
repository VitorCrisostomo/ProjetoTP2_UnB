"""Regras de negócio das contas (HU01–HU04 e HU14)."""

import re
import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash

from app.conta.conta_model import PAPEIS, USUARIO, Conta
from app.conta.conta_repository import (
    atualizar_campos,
    buscar_conta_por_email,
    buscar_conta_por_id,
    inserir_conta,
    remover_conta,
)
from app.erros import (
    ConflitoError,
    DadosInvalidosError,
    NaoEncontradoError,
    SemPermissaoError,
)


def _texto(*valores: object) -> list[str]:
    """Exige textos preenchidos e os devolve sem espaços nas pontas."""

    if not all(isinstance(valor, str) and valor.strip() for valor in valores):
        raise DadosInvalidosError("Campos obrigatórios.")
    return [str(valor).strip() for valor in valores]


def _validar_email(email: str) -> None:
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise DadosInvalidosError("E-mail inválido.")


def _hash_senha(senha: object) -> str:
    """Exige 8+ caracteres com letra e número e devolve o hash."""

    if (
        not isinstance(senha, str)
        or len(senha) < 8
        or not any(c.isdigit() for c in senha)
        or not any(c.isalpha() for c in senha)
    ):
        raise DadosInvalidosError("Senha inválida.")
    return generate_password_hash(senha)


def _email_livre(conexao: sqlite3.Connection, email: str, conta_id: int = 0) -> None:
    existente = buscar_conta_por_email(conexao, email)
    if existente is not None and existente.id != conta_id:
        raise ConflitoError("E-mail já cadastrado.")


def obter_conta(conexao: sqlite3.Connection, conta_id: int) -> Conta:
    """Devolve a conta ou responde 404."""

    conta = buscar_conta_por_id(conexao, conta_id)
    if conta is None:
        raise NaoEncontradoError("Conta inexistente.")
    return conta


def cadastrar_conta(
    conexao: sqlite3.Connection,
    nome: object,
    email: object,
    senha: object,
    papel: str = USUARIO,
) -> Conta:
    """Valida os dados e cadastra a conta guardando só o hash da senha."""

    nome, email, _ = _texto(nome, email, senha)
    _validar_email(email)
    conta = inserir_conta(conexao, nome, email, _hash_senha(senha), papel)
    if conta is None:
        raise ConflitoError("E-mail já cadastrado.")
    return conta


def autenticar_conta(
    conexao: sqlite3.Connection, email: object, senha: object
) -> Conta | None:
    """Devolve a conta se e-mail e senha conferirem."""

    email, _ = _texto(email, senha)
    conta = buscar_conta_por_email(conexao, email)
    if conta is None or not check_password_hash(conta.senha_hash, str(senha)):
        return None
    return conta


def atualizar_conta(
    conexao: sqlite3.Connection,
    conta: Conta,
    nome: object,
    email: object,
    senha: object,
) -> Conta:
    """Altera nome, e-mail e, se informada, a senha da própria conta."""

    nome, email = _texto(nome, email)
    _validar_email(email)
    senha_hash = conta.senha_hash if senha is None else _hash_senha(senha)
    _email_livre(conexao, email, conta.id)
    atualizar_campos(conexao, conta.id, nome=nome, email=email, senha_hash=senha_hash)
    return obter_conta(conexao, conta.id)


def excluir_conta(conexao: sqlite3.Connection, conta_id: int) -> None:
    """Exclui a conta informada, que precisa existir."""

    remover_conta(conexao, obter_conta(conexao, conta_id).id)


def _outra_conta(conexao: sqlite3.Connection, admin: Conta, conta_id: int) -> Conta:
    """Conta gerenciada pelo administrador, que não pode ser a dele."""

    if conta_id == admin.id:
        raise SemPermissaoError("Use Gerenciar conta para alterar sua conta.")
    return obter_conta(conexao, conta_id)


def excluir_outra_conta(
    conexao: sqlite3.Connection, admin: Conta, conta_id: int
) -> None:
    """Exclui a conta de outro usuário (administração)."""

    remover_conta(conexao, _outra_conta(conexao, admin, conta_id).id)


def definir_restricao(
    conexao: sqlite3.Connection, admin: Conta, conta_id: int, restrita: object
) -> Conta:
    """Aplica (True) ou remove (False) a restrição de outra conta (HU14)."""

    if not isinstance(restrita, bool):
        raise DadosInvalidosError("Dados inválidos.")
    conta = _outra_conta(conexao, admin, conta_id)
    if not restrita and not conta.restrita:
        raise ConflitoError("Conta não possui restrição.")
    atualizar_campos(conexao, conta_id, restrita=int(restrita))
    return obter_conta(conexao, conta_id)


def definir_papel(conexao: sqlite3.Connection, email: str, papel: str) -> None:
    """Define o papel da conta identificada pelo e-mail."""

    if papel not in PAPEIS:
        raise DadosInvalidosError("Papel inválido.")
    conta = buscar_conta_por_email(conexao, email)
    if conta is None:
        raise NaoEncontradoError("Conta não encontrada.")
    atualizar_campos(conexao, conta.id, papel=papel)
