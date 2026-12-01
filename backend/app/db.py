"""Conexão SQLite por contexto e criação não destrutiva do esquema."""

import sqlite3
from datetime import UTC, datetime
from importlib.resources import files
from typing import cast

import click
from flask import Flask, current_app, g
from flask.cli import with_appcontext


def get_db() -> sqlite3.Connection:
    """Obtém a conexão do contexto atual, com chaves estrangeiras habilitadas."""

    if "db" not in g:
        conexao = sqlite3.connect(current_app.config["DATABASE"])
        conexao.row_factory = sqlite3.Row
        conexao.execute("PRAGMA foreign_keys = ON")
        g.db = conexao
    return cast(sqlite3.Connection, g.db)


def close_db(exception: BaseException | None = None) -> None:
    """Fecha a conexão ao encerrar o contexto da aplicação."""

    conexao = g.pop("db", None)
    if conexao is not None:
        conexao.close()


def init_db() -> None:
    """Cria as tabelas que ainda não existem, sem apagar registros."""

    get_db().executescript(files("app").joinpath("schema.sql").read_text("utf-8"))


def agora() -> str:
    """Data e hora atuais em UTC no formato ISO 8601 (segundos)."""

    return datetime.now(UTC).isoformat(timespec="seconds")


@click.command("init-db")
@with_appcontext
def init_db_command() -> None:
    """Inicializa o arquivo SQLite configurado para a aplicação."""

    init_db()
    click.echo("Banco SQLite inicializado.")


def init_app(app: Flask) -> None:
    """Registra o fechamento da conexão e o comando ``init-db``."""

    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
