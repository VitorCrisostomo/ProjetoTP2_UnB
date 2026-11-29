"""Endpoints das preferências de notificação (HU10)."""

from flask import Blueprint, Response

from app.auth import nao_autenticado

preferencia_bp = Blueprint("preferencia", __name__)


@preferencia_bp.put("/notificacoes/preferencias")
def salvar_preferencias() -> tuple[Response, int]:
    """Cadastra ou substitui as preferências de notificação da conta."""

    return nao_autenticado()
