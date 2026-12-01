"""Regras de negócio dos tipos de ocorrência (HU15)."""

import sqlite3

from app.erros import ConflitoError, DadosInvalidosError, NaoEncontradoError
from app.tipo.tipo_model import TipoOcorrencia
from app.tipo.tipo_repository import alterar_tipo, buscar_tipo, inserir_tipo


def _nome(nome: object) -> str:
    if not isinstance(nome, str) or not nome.strip():
        raise DadosInvalidosError("Nome inválido.")
    return nome.strip()


def obter_tipo(conexao: sqlite3.Connection, tipo_id: int) -> TipoOcorrencia:
    """Devolve o tipo ou responde 404."""

    tipo = buscar_tipo(conexao, tipo_id)
    if tipo is None:
        raise NaoEncontradoError("Tipo inexistente.")
    return tipo


def obter_tipo_ativo(conexao: sqlite3.Connection, tipo_id: object) -> TipoOcorrencia:
    """Exige o identificador de um tipo existente e ativo."""

    tipo = None
    if isinstance(tipo_id, int) and not isinstance(tipo_id, bool):
        tipo = buscar_tipo(conexao, tipo_id)
    if tipo is None or not tipo.ativo:
        raise DadosInvalidosError("Tipo inválido.")
    return tipo


def criar_tipo(conexao: sqlite3.Connection, nome: object) -> TipoOcorrencia:
    """Cadastra um tipo com nome único."""

    tipo_id = inserir_tipo(conexao, _nome(nome))
    if tipo_id is None:
        raise ConflitoError("Tipo já existe.")
    return obter_tipo(conexao, tipo_id)


def renomear_tipo(
    conexao: sqlite3.Connection, tipo_id: int, nome: object
) -> TipoOcorrencia:
    """Altera o nome de um tipo existente, mantendo-o único."""

    obter_tipo(conexao, tipo_id)
    if not alterar_tipo(conexao, tipo_id, nome=_nome(nome)):
        raise ConflitoError("Tipo já existe.")
    return obter_tipo(conexao, tipo_id)


def desativar_tipo(conexao: sqlite3.Connection, tipo_id: int) -> TipoOcorrencia:
    """Desativa o tipo sem apagar as ocorrências que já o usam."""

    obter_tipo(conexao, tipo_id)
    alterar_tipo(conexao, tipo_id, ativo=0)
    return obter_tipo(conexao, tipo_id)
