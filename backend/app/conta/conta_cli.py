"""Comandos ``flask`` para administrar contas."""

import click
from flask.cli import with_appcontext

from app.conta.conta_model import ADMINISTRADOR
from app.conta.conta_service import cadastrar_conta, definir_papel
from app.db import get_db
from app.erros import ErroApi


@click.command("definir-papel")
@click.argument("email")
@click.argument("papel")
@with_appcontext
def definir_papel_command(email: str, papel: str) -> None:
    """Define o papel (usuario ou administrador) de uma conta."""

    try:
        definir_papel(get_db(), email, papel)
    except ErroApi as erro:
        raise click.ClickException(str(erro)) from erro
    click.echo("Papel atualizado.")


@click.command("criar-moderador")
@click.option("--nome", prompt="Nome", required=True)
@click.option("--email", prompt="E-mail", required=True)
@click.password_option("--senha", prompt="Senha")
@with_appcontext
def criar_moderador_command(nome: str, email: str, senha: str) -> None:
    """Cria uma conta de administrador, papel que também modera o sistema."""

    try:
        cadastrar_conta(get_db(), nome, email, senha, ADMINISTRADOR)
    except ErroApi as erro:
        raise click.ClickException(str(erro)) from erro
    click.echo("Conta de moderação criada.")
