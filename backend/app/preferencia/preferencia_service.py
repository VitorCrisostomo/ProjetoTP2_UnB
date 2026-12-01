"""Regras das preferências de notificação por região e tipo (HU10)."""

import sqlite3

from app.erros import DadosInvalidosError
from app.preferencia.preferencia_repository import (
    desabilitar_preferencia,
    habilitar_preferencia,
    listar_preferencias,
)


def preferencias_por_regiao(
    conexao: sqlite3.Connection, conta_id: int
) -> list[dict[str, object]]:
    """Agrupa as preferências como ``[{id, nome, tipos: [{id, nome, habilitado}]}]``."""

    grupos: dict[int, tuple[str, list[dict[str, object]]]] = {}
    for linha in listar_preferencias(conexao, conta_id):
        _, tipos = grupos.setdefault(linha["id"], (linha["nome"], []))
        if linha["tipo_id"] is not None:
            habilitado = bool(linha["habilitado"])
            tipos.append(
                {
                    "id": linha["tipo_id"],
                    "nome": linha["tipo"],
                    "habilitado": habilitado,
                }
            )
    return [
        {"id": regiao_id, "nome": nome, "tipos": tipos}
        for regiao_id, (nome, tipos) in grupos.items()
    ]


def alterar_preferencia(
    conexao: sqlite3.Connection,
    conta_id: int,
    regiao_id: int,
    tipo_id: int,
    habilitar: bool,
) -> None:
    """Habilita ou desabilita os avisos de um tipo em uma região."""

    if not habilitar:
        desabilitar_preferencia(conexao, conta_id, regiao_id, tipo_id)
    elif not habilitar_preferencia(conexao, conta_id, regiao_id, tipo_id):
        raise DadosInvalidosError("Tipo de ocorrência indisponível nesta região.")
