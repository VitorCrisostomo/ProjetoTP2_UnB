"""Comandos de linha de comando para administrar contas."""

import click
from flask.cli import with_appcontext

from app.conta.conta_model import (
    ADMINISTRADOR,
    ContaNaoEncontradaError,
    DadosInvalidosError,
    EmailJaCadastradoError,
)
from app.conta.conta_service import cadastrar_conta, definir_papel
from app.db import get_db


@click.command("definir-papel")
@click.argument("email")
@click.argument("papel")
@with_appcontext
def definir_papel_command(email: str, papel: str) -> None:
    """Define o papel (usuario ou administrador) de uma conta."""
    try:
        definir_papel(get_db(), email, papel)
    except (DadosInvalidosError, ContaNaoEncontradaError) as erro:
        raise click.ClickException(str(erro)) from erro

    click.echo("Papel atualizado.")


@click.command("criar-moderador")
@click.option("--nome", prompt="Nome", required=True)
@click.option("--email", prompt="E-mail", required=True)
@with_appcontext
def criar_moderador_command(nome: str, email: str) -> None:
    """Cria uma conta com o papel usado pelo backend para moderação."""
    senha = click.prompt("Senha", hide_input=True, confirmation_prompt=True)
    try:
        cadastrar_conta(
            get_db(), nome.strip(), email.strip(), senha, papel=ADMINISTRADOR
        )
    except (DadosInvalidosError, EmailJaCadastradoError) as erro:
        raise click.ClickException(str(erro)) from erro

    click.echo("Conta de moderação criada.")
