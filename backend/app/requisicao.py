"""Leitura do corpo das requisições e controle de acesso compartilhados."""

from flask import g, request, session

from app.conta.conta_model import ADMINISTRADOR, Conta
from app.conta.conta_repository import buscar_conta_por_id
from app.db import get_db
from app.erros import DadosInvalidosError, NaoAutenticadoError, SemPermissaoError


def corpo_json() -> dict[str, object]:
    """Devolve o corpo JSON como dicionário (vazio se ausente ou inválido)."""

    dados = request.get_json(silent=True)
    return dados if isinstance(dados, dict) else {}


def exigir_confirmacao() -> None:
    """Exige ``{"confirmar": true}`` em operações destrutivas."""

    if corpo_json().get("confirmar") is not True:
        raise DadosInvalidosError("Confirmação obrigatória.")


def conta_autenticada() -> Conta | None:
    """Conta da sessão atual (consultada uma vez por requisição)."""

    if "conta" not in g:
        conta_id = session.get("conta_id")
        g.conta = None if conta_id is None else buscar_conta_por_id(get_db(), conta_id)
    conta: Conta | None = g.conta
    return conta


def exigir_conta() -> Conta:
    """Conta da sessão; responde 401 se não houver login."""

    conta = conta_autenticada()
    if conta is None:
        raise NaoAutenticadoError("Não autenticado.")
    return conta


def exigir_conta_ativa() -> Conta:
    """Conta da sessão sem restrição (HU14); responde 403 se restrita."""

    conta = exigir_conta()
    if conta.restrita:
        raise SemPermissaoError("Conta restrita.")
    return conta


def exigir_administrador() -> Conta:
    """Conta da sessão com papel de administrador; responde 403 caso contrário."""

    conta = exigir_conta()
    if conta.papel != ADMINISTRADOR:
        raise SemPermissaoError("Sem permissão.")
    return conta
